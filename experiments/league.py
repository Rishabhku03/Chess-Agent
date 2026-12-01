"""Circle-method league scheduler with resume support and JSONL/PGN evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable

import chess

from chess_student_app.controller import GameConfig, stable_id

from experiments.analyze import (
    compute_standings,
    faults_in_record,
    faults_in_records,
    write_standings,
)
from experiments.run_pairing import play_pairing


LEAGUE_SEED = 20261123


def seed_for_round(round_index: int) -> int:
    return LEAGUE_SEED + round_index


def circle_rounds(names: list[str]) -> list[list[tuple[str, str]]]:
    names = list(names)
    if len(names) < 2:
        return []
    players: list[str | None] = list(names)
    if len(players) % 2:
        players.append(None)
    count = len(players)
    rounds: list[list[tuple[str, str]]] = []
    for _ in range(count - 1):
        pairings: list[tuple[str, str]] = []
        for index in range(count // 2):
            first = players[index]
            second = players[count - 1 - index]
            if first is not None and second is not None:
                pairings.append((first, second))
        rounds.append(pairings)
        players = [players[0]] + [players[-1]] + players[1:-1]
    return rounds


def expected_game_ids(
    rounds: list[list[tuple[str, str]]],
    seed_for_round_fn: Callable[[int], int],
    starting_fen: str,
) -> list[str]:
    ids: list[str] = []
    for round_index, pairings in enumerate(rounds):
        seed = seed_for_round_fn(round_index)
        for pairing_index, (first, second) in enumerate(pairings):
            match_id = stable_id("league", round_index, first, second, seed)
            for game_index in (1, 2):
                ids.append(stable_id(match_id, game_index, seed, starting_fen))
    return ids


def load_completed(path: Path) -> set[str]:
    if not path.exists():
        return set()
    lines = path.read_text(encoding="utf-8").splitlines()
    completed: set[str] = set()
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            completed.add(str(record["result"]["game_id"]))
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            if line_number == len(lines):
                break
            raise ValueError(f"malformed games.jsonl line {line_number}: {exc}") from exc
    return completed


def load_records(path: Path) -> list[dict]:
    if not path.exists():
        return []
    records: list[dict] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            if line_number == len(lines):
                break
            raise
    return records


@dataclass(frozen=True)
class Pairing:
    variant_a: str
    variant_b: str
    round_index: int
    pairing_index: int


def plan_round(
    round_index: int,
    round_pairings: list[tuple[str, str]],
    completed: set[str],
    eliminated: set[str],
    seed: int,
    starting_fen: str,
) -> list[Pairing]:
    planned: list[Pairing] = []
    for pairing_index, (first, second) in enumerate(round_pairings):
        if first in eliminated or second in eliminated:
            continue
        match_id = stable_id("league", round_index, first, second, seed)
        game_ids = {
            stable_id(match_id, game_index, seed, starting_fen)
            for game_index in (1, 2)
        }
        if game_ids <= completed:
            continue
        planned.append(Pairing(first, second, round_index, pairing_index))
    return planned


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _round_complete(
    round_index: int,
    round_pairings: list[tuple[str, str]],
    completed: set[str],
    eliminated: set[str],
) -> bool:
    seed = seed_for_round(round_index)
    for first, second in round_pairings:
        if first in eliminated or second in eliminated:
            continue
        match_id = stable_id("league", round_index, first, second, seed)
        for game_index in (1, 2):
            if stable_id(match_id, game_index, seed, chess.STARTING_FEN) not in completed:
                return False
    return True


def _parse_cutoff(cutoff: str | None) -> str | None:
    if not cutoff:
        return None
    datetime.strptime(cutoff, "%H:%M")
    return cutoff


def cutoff_deadline(
    cutoff: str, now: datetime | None = None
) -> datetime:
    """Return the next local occurrence of ``HH:MM``.

    An evening league start must not treat the next morning's 11:00 cutoff as
    already passed just because 11:00 is earlier on the clock.
    """

    hour, minute = (int(part) for part in cutoff.split(":"))
    now = now or datetime.now().astimezone()
    deadline = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if deadline <= now:
        deadline += timedelta(days=1)
    return deadline


def run_league(
    manifest_path: Path,
    results_dir: Path,
    *,
    workers: int = 8,
    max_rounds: int | None = None,
    cutoff: str | None = None,
    resume: bool = True,
    config: GameConfig | None = None,
) -> dict:
    results_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    names: list[str] = []
    paths: dict[str, Path] = {}
    excluded: list[str] = []
    for entry in manifest["entries"]:
        if not entry.get("included"):
            continue
        path = Path(entry["path"])
        expected_hash = entry.get("sha256")
        if not path.exists() or (expected_hash and _sha256(path) != expected_hash):
            excluded.append(entry["variant"])
            continue
        names.append(entry["variant"])
        paths[entry["variant"]] = path

    games_path = results_dir / "games.jsonl"
    faults_path = results_dir / "faults.jsonl"
    eliminated_path = results_dir / "eliminated.json"
    completed = load_completed(games_path) if resume else set()
    records = load_records(games_path) if resume else []
    if not resume:
        games_path.write_text("", encoding="utf-8")
        faults_path.write_text("", encoding="utf-8")
        eliminated_path.unlink(missing_ok=True)
    eliminated: set[str] = set(excluded)
    if resume and eliminated_path.exists():
        eliminated.update(json.loads(eliminated_path.read_text(encoding="utf-8")))
    for name, categories in faults_in_records(records).items():
        if categories:
            eliminated.add(name)

    rounds = circle_rounds(names)
    if max_rounds is not None:
        rounds = rounds[:max_rounds]
    cutoff_text = _parse_cutoff(cutoff)
    cutoff_at = cutoff_deadline(cutoff_text) if cutoff_text else None
    started_at = datetime.now().astimezone().isoformat(timespec="seconds")
    write_lock = threading.Lock()

    for round_index, round_pairings in enumerate(rounds):
        if cutoff_at is not None and datetime.now().astimezone() >= cutoff_at:
            break
        planned = plan_round(
            round_index,
            round_pairings,
            completed,
            eliminated,
            seed_for_round(round_index),
            chess.STARTING_FEN,
        )
        if not planned:
            continue
        seed = seed_for_round(round_index)
        with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
            futures = {
                executor.submit(
                    play_pairing,
                    paths[pairing.variant_a],
                    paths[pairing.variant_b],
                    seed=seed,
                    starting_fen=chess.STARTING_FEN,
                    round_index=round_index,
                    pairing_index=pairing.pairing_index,
                    config=config,
                    skip_game_ids=completed,
                    name_a=pairing.variant_a,
                    name_b=pairing.variant_b,
                ): pairing
                for pairing in planned
            }
            for future in as_completed(futures):
                pairing = futures[future]
                try:
                    pairing_records = future.result()
                except Exception as exc:  # noqa: BLE001 - one pairing must not stop the league
                    category = f"scheduler_exception:{type(exc).__name__}: {exc}"
                    for name in (pairing.variant_a, pairing.variant_b):
                        eliminated.add(name)
                        with write_lock, faults_path.open("a", encoding="utf-8") as stream:
                            stream.write(
                                json.dumps(
                                    {
                                        "variant": name,
                                        "round": round_index,
                                        "pairing": pairing.pairing_index,
                                        "category": category,
                                    },
                                    ensure_ascii=True,
                                )
                                + "\n"
                            )
                    continue
                for record in pairing_records:
                    result = record["result"]
                    game_id = str(result["game_id"])
                    if game_id in completed:
                        continue
                    pgn = result.pop("pgn", "")
                    if pgn:
                        pgn_dir = results_dir / "pgn"
                        pgn_dir.mkdir(parents=True, exist_ok=True)
                        (pgn_dir / f"{game_id}.pgn").write_text(pgn, encoding="utf-8")
                    with write_lock, games_path.open("a", encoding="utf-8") as stream:
                        stream.write(json.dumps(record, ensure_ascii=True) + "\n")
                    completed.add(game_id)
                    records.append(record)
                    for name, categories in faults_in_record(record).items():
                        if not categories:
                            continue
                        eliminated.add(name)
                        for category in categories:
                            with write_lock, faults_path.open(
                                "a", encoding="utf-8"
                            ) as stream:
                                stream.write(
                                    json.dumps(
                                        {
                                            "variant": name,
                                            "game": game_id,
                                            "round": round_index,
                                            "category": category,
                                        },
                                        ensure_ascii=True,
                                    )
                                    + "\n"
                                )
                eliminated_path.write_text(
                    json.dumps(sorted(eliminated), indent=2) + "\n", encoding="utf-8"
                )
                status = {
                    "started_at": started_at,
                    "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "rounds_completed": sum(
                        1
                        for index, pairings in enumerate(rounds)
                        if _round_complete(index, pairings, completed, eliminated)
                    ),
                    "games_completed": len(completed),
                    "included": len(names),
                    "eliminated": sorted(eliminated),
                    "cutoff": cutoff_text,
                    "workers": workers,
                    "current_round": round_index,
                }
                (results_dir / "league_status.json").write_text(
                    json.dumps(status, indent=2) + "\n", encoding="utf-8"
                )
        standings = compute_standings(records, eliminated)
        write_standings(results_dir / "standings.json", standings)

    standings = compute_standings(records, eliminated)
    write_standings(results_dir / "standings.json", standings)
    eliminated_path.write_text(
        json.dumps(sorted(eliminated), indent=2) + "\n", encoding="utf-8"
    )
    status = {
        "started_at": started_at,
        "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "rounds_completed": sum(
            1
            for index, pairings in enumerate(rounds)
            if _round_complete(index, pairings, completed, eliminated)
        ),
        "games_completed": len(completed),
        "included": len(names),
        "eliminated": sorted(eliminated),
        "cutoff": cutoff_text,
        "workers": workers,
    }
    (results_dir / "league_status.json").write_text(
        json.dumps(status, indent=2) + "\n", encoding="utf-8"
    )
    return status


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Chess agent league scheduler")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run = subparsers.add_parser("run")
    run.add_argument("--manifest", required=True)
    run.add_argument("--results", required=True)
    run.add_argument("--workers", type=int, default=8)
    run.add_argument("--max-rounds", type=int)
    run.add_argument("--cutoff")
    run.add_argument("--no-resume", action="store_true")
    status = subparsers.add_parser("status")
    status.add_argument("--results", required=True)
    args = parser.parse_args(argv)

    if args.command == "status":
        path = Path(args.results) / "league_status.json"
        print(path.read_text(encoding="utf-8") if path.exists() else "no league status")
        return 0

    status_payload = run_league(
        Path(args.manifest),
        Path(args.results),
        workers=args.workers,
        max_rounds=args.max_rounds,
        cutoff=args.cutoff,
        resume=not args.no_resume,
    )
    print(json.dumps(status_payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
