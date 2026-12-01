"""Evaluate the selected B20 variant against every frozen variant.

Each opponent is played twice under the official GameConfig: B20 as White,
then B20 as Black. Pairings run in parallel; every game and PGN is retained.
"""

from __future__ import annotations

import argparse
import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import chess

from chess_student_app.controller import GameConfig, stable_id

from experiments.league import load_completed
from experiments.run_pairing import play_pairing


B20_ID = "B20"
BASE_SEED = 20261123


def _load_manifest(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [
        entry
        for entry in payload["entries"]
        if entry.get("included") and entry.get("path")
    ]


def _expected_ids(b20_name: str, opponent_name: str, seed: int) -> set[str]:
    match_id = stable_id("league", 0, b20_name, opponent_name, seed)
    return {
        stable_id(match_id, game_index, seed, chess.STARTING_FEN)
        for game_index in (1, 2)
    }


def _add_record(record: dict, results_dir: Path) -> None:
    result = record["result"]
    game_id = str(result["game_id"])
    pgn = result.pop("pgn", "")
    if pgn:
        pgn_dir = results_dir / "pgn"
        pgn_dir.mkdir(parents=True, exist_ok=True)
        (pgn_dir / f"{game_id}.pgn").write_text(pgn, encoding="utf-8")
    with (results_dir / "games.jsonl").open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=True) + "\n")


def summarize(
    entries: list[dict],
    b20_name: str,
    records: list[dict],
    failures: dict[str, str] | None = None,
) -> dict:
    failures = failures or {}
    by_pairing: dict[int, list[dict]] = {}
    for record in records:
        by_pairing.setdefault(int(record.get("pairing_index", -1)), []).append(record)

    rows: list[dict] = []
    game_wins = game_losses = game_draws = 0
    pair_wins = pair_draws = pair_losses = 0
    for index, entry in enumerate(entries):
        opponent_name = entry["variant"]
        games = sorted(by_pairing.get(index, []), key=lambda r: int(r["game_index"]))
        result_by_game = {int(record["game_index"]): record for record in games}
        white_result = black_result = "missing"
        points = 0.0
        for game_index, label in ((1, "white"), (2, "black")):
            record = result_by_game.get(game_index)
            if record is None:
                continue
            result = record["result"]
            if game_index == 1:
                b20_score = float(result["white_score"])
                opp_score = float(result["black_score"])
            else:
                b20_score = float(result["black_score"])
                opp_score = float(result["white_score"])
            points += b20_score
            if b20_score > opp_score:
                outcome = "Win"
                game_wins += 1
            elif b20_score < opp_score:
                outcome = "Loss"
                game_losses += 1
            else:
                outcome = "Draw"
                game_draws += 1
            if label == "white":
                white_result = outcome
            else:
                black_result = outcome
        if points > 1.0:
            pairing_outcome = "Won"
            pair_wins += 1
        elif points < 1.0:
            pairing_outcome = "Lost"
            pair_losses += 1
        else:
            pairing_outcome = "Drew"
            pair_draws += 1
        rows.append(
            {
                "entry_id": entry["entry_id"],
                "strategy": entry["title"],
                "variant": opponent_name,
                "b20_white": white_result,
                "b20_black": black_result,
                "b20_points": points,
                "pairing": pairing_outcome,
                "fault": failures.get(entry["entry_id"]),
            }
        )

    non_self = [row for row in rows if row["entry_id"] != B20_ID]
    non_self_games = len(non_self) * 2
    non_self_points = sum(row["b20_points"] for row in non_self)
    return {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "b20": b20_name,
        "opponents": len(rows),
        "games": len(rows) * 2,
        "game_wins": game_wins,
        "game_losses": game_losses,
        "game_draws": game_draws,
        "game_points": game_wins + 0.5 * game_draws,
        "pair_wins": pair_wins,
        "pair_losses": pair_losses,
        "pair_draws": pair_draws,
        "non_self_opponents": len(non_self),
        "non_self_games": non_self_games,
        "non_self_game_points": non_self_points,
        "non_self_win_rate": non_self_points / non_self_games if non_self_games else 0.0,
        "failures": failures,
        "rows": rows,
    }


def write_summary(summary: dict, results_dir: Path) -> None:
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# B20 versus all frozen variants",
        "",
        f"Generated: {summary['generated_at']}",
        "",
        "Two official-clock games per opponent: B20 as White, then B20 as Black.",
        "",
        f"- Opponents: {summary['opponents']}",
        f"- Games: {summary['games']}",
        f"- B20 game record: {summary['game_wins']} wins, "
        f"{summary['game_losses']} losses, {summary['game_draws']} draws",
        f"- B20 pairing record: {summary['pair_wins']} won, "
        f"{summary['pair_draws']} drew, {summary['pair_losses']} lost",
        f"- Excluding the B20 self-match: "
        f"{summary['non_self_game_points']:.1f}/{summary['non_self_games']} points "
        f"({100 * summary['non_self_win_rate']:.1f}%)",
        "",
        "| ID | Strategy | B20 as White | B20 as Black | Points | Pairing |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in summary["rows"]:
        lines.append(
            f"| {row['entry_id']} | {row['strategy']} | {row['b20_white']} | "
            f"{row['b20_black']} | {row['b20_points']:.1f} | {row['pairing']} |"
        )
    if summary["failures"]:
        lines.extend(["", "## Failures", ""])
        for entry_id, message in summary["failures"].items():
            lines.append(f"- {entry_id}: {message}")
    (results_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate B20 against all variants")
    parser.add_argument("--manifest", default="experiments/freeze.json")
    parser.add_argument("--out", default="experiments/results/b20_vs_all")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args(argv)

    entries = _load_manifest(Path(args.manifest))
    b20_entry = next(entry for entry in entries if entry["entry_id"] == B20_ID)
    b20_name = b20_entry["variant"]
    b20_path = Path(b20_entry["path"])
    if args.limit:
        entries = entries[: args.limit]
    results_dir = Path(args.out)
    results_dir.mkdir(parents=True, exist_ok=True)
    games_path = results_dir / "games.jsonl"
    completed = load_completed(games_path)
    failures: dict[str, str] = {}
    lock = threading.Lock()

    tasks = []
    for index, entry in enumerate(entries):
        seed = BASE_SEED + index
        expected = _expected_ids(b20_name, entry["variant"], seed)
        if expected <= completed:
            continue
        tasks.append((index, entry, seed))

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
        futures = {
            executor.submit(
                play_pairing,
                b20_path,
                Path(entry["path"]),
                seed=seed,
                starting_fen=chess.STARTING_FEN,
                round_index=0,
                pairing_index=index,
                config=GameConfig(),
                skip_game_ids=completed,
                name_a=b20_name,
                name_b=entry["variant"],
            ): (index, entry)
            for index, entry, seed in tasks
        }
        for future in as_completed(futures):
            index, entry = futures[future]
            try:
                records = future.result()
            except Exception as exc:  # noqa: BLE001 - report and continue
                with lock:
                    failures[entry["entry_id"]] = f"{type(exc).__name__}: {exc}"
                continue
            with lock:
                for record in records:
                    game_id = str(record["result"]["game_id"])
                    if game_id in completed:
                        continue
                    _add_record(record, results_dir)
                    completed.add(game_id)
            print(
                f"completed {entry['entry_id']} "
                f"{len(completed)}/{len(entries) * 2} games",
                flush=True,
            )

    records = [
        json.loads(line)
        for line in games_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    summary = summarize(entries, b20_name, records, failures)
    write_summary(summary, results_dir)
    print(json.dumps({key: summary[key] for key in (
        "opponents", "games", "game_wins", "game_losses", "game_draws",
        "pair_wins", "pair_draws", "pair_losses", "non_self_game_points",
        "non_self_games", "non_self_win_rate",
    )}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
