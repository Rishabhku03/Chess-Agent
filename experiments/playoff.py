"""Top-eight playoff series and the final submission selection."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import chess

from experiments.analyze import game_score
from experiments.positions import PLAYOFF_POSITIONS
from experiments.run_pairing import play_pairing


SERIES_LENGTHS: dict[str, int] = {
    "quarterfinal": 4,
    "semifinal": 6,
    "final": 8,
}

Runner = Callable[..., list[dict]]


def series_tasks(
    a: str,
    b: str,
    games: int,
    positions: tuple[dict[str, str], ...],
    seed: int,
) -> list[dict[str, object]]:
    if games % 2:
        raise ValueError("series games must be even")
    tasks: list[dict[str, object]] = []
    for index in range(games // 2):
        position = positions[index]
        tasks.append(
            {
                "position": position["name"],
                "fen": position["fen"],
                "white": a,
                "black": b,
                "seed": seed + index,
            }
        )
        tasks.append(
            {
                "position": position["name"],
                "fen": position["fen"],
                "white": b,
                "black": a,
                "seed": seed + index,
            }
        )
    return tasks


def resolve_series(
    a: str,
    b: str,
    *,
    regular_score: tuple[float, float],
    extra_score: tuple[float, float] | None,
    higher_rank: str,
) -> dict[str, object]:
    a_points, b_points = regular_score
    used_extra = False
    if a_points == b_points and extra_score is not None:
        used_extra = True
        a_points += extra_score[0]
        b_points += extra_score[1]
    if a_points > b_points:
        winner = a
    elif b_points > a_points:
        winner = b
    else:
        winner = higher_rank
    games = int(sum(regular_score)) + (2 if used_extra else 0)
    return {
        "a": a,
        "b": b,
        "winner": winner,
        "used_extra_pair": used_extra,
        "games": games,
        "score": [a_points, b_points],
        "higher_rank": higher_rank,
    }


def _write_records(records: list[dict], results_dir: Path, output: Path) -> None:
    results_dir.mkdir(parents=True, exist_ok=True)
    pgn_dir = results_dir / "pgn"
    pgn_dir.mkdir(parents=True, exist_ok=True)
    with output.open("a", encoding="utf-8") as stream:
        for record in records:
            pgn = record["result"].pop("pgn", "")
            if pgn:
                (pgn_dir / f"{record['result']['game_id']}.pgn").write_text(
                    pgn, encoding="utf-8"
                )
            stream.write(json.dumps(record, ensure_ascii=True) + "\n")


def _series_score(records: list[dict], a: str, b: str) -> tuple[float, float]:
    a_points = 0.0
    b_points = 0.0
    for record in records:
        a_points += game_score(record, a)
        b_points += game_score(record, b)
    return a_points, b_points


def run_series(
    a: str,
    b: str,
    games: int,
    *,
    results_dir: Path,
    paths: dict[str, Path],
    positions: tuple[dict[str, str], ...] = PLAYOFF_POSITIONS,
    seed: int = 20261123,
    higher_rank: str,
    runner: Runner | None = None,
    series_index: int = 0,
) -> dict[str, object]:
    runner = runner or play_pairing
    results_dir.mkdir(parents=True, exist_ok=True)
    output = results_dir / "playoff_games.jsonl"
    regular_records: list[dict] = []
    for index in range(games // 2):
        position = positions[index]
        records = runner(
            paths[a],
            paths[b],
            seed=seed + index,
            starting_fen=position["fen"],
            round_index=series_index,
            pairing_index=index,
            name_a=a,
            name_b=b,
        )
        _write_records(records, results_dir, output)
        regular_records.extend(records)
    regular_score = _series_score(regular_records, a, b)
    extra_score: tuple[float, float] | None = None
    if regular_score[0] == regular_score[1]:
        extra_position = positions[games // 2]
        extra_records = runner(
            paths[a],
            paths[b],
            seed=seed + 1000,
            starting_fen=extra_position["fen"],
            round_index=series_index,
            pairing_index=games // 2,
            name_a=a,
            name_b=b,
        )
        _write_records(extra_records, results_dir, output)
        extra_score = _series_score(extra_records, a, b)
    result = resolve_series(
        a,
        b,
        regular_score=regular_score,
        extra_score=extra_score,
        higher_rank=higher_rank,
    )
    result["seed"] = seed
    result["records"] = len(regular_records) + (
        2 if extra_score is not None else 0
    )
    return result


def run_playoff(
    standings: list[dict],
    *,
    results_dir: Path,
    paths: dict[str, Path],
    seed: int = 20261123,
    runner: Runner | None = None,
) -> dict[str, object]:
    if len(standings) < 8:
        raise ValueError("the playoff requires eight ranked variants")
    ranked = [row["variant"] for row in standings[:8]]

    def play_pair(seed_offset: int) -> list[dict]:
        result = run_series(
            ranked[seed_offset],
            ranked[7 - seed_offset],
            SERIES_LENGTHS["quarterfinal"],
            results_dir=results_dir,
            paths=paths,
            seed=seed + seed_offset * 10,
            higher_rank=ranked[seed_offset],
            runner=runner,
            series_index=seed_offset,
        )
        return result

    quarterfinals = [play_pair(index) for index in range(4)]
    quarter_winners = [series["winner"] for series in quarterfinals]

    semifinals: list[dict] = []
    semifinal_pairs = ((0, 3), (1, 2))
    for index, (first, second) in enumerate(semifinal_pairs):
        a = quarter_winners[first]
        b = quarter_winners[second]
        higher = a if ranked.index(a) < ranked.index(b) else b
        semifinals.append(
            run_series(
                a,
                b,
                SERIES_LENGTHS["semifinal"],
                results_dir=results_dir,
                paths=paths,
                seed=seed + 100 + index * 10,
                higher_rank=higher,
                runner=runner,
                series_index=10 + index,
            )
        )
    semifinal_winners = [series["winner"] for series in semifinals]

    final_a, final_b = semifinal_winners
    higher = (
        final_a
        if ranked.index(final_a) < ranked.index(final_b)
        else final_b
    )
    final = run_series(
        final_a,
        final_b,
        SERIES_LENGTHS["final"],
        results_dir=results_dir,
        paths=paths,
        seed=seed + 200,
        higher_rank=higher,
        runner=runner,
        series_index=20,
    )
    payload = {
        "seed": seed,
        "quarterfinals": quarterfinals,
        "semifinals": semifinals,
        "final": final,
        "champion": final["winner"],
        "games": sum(
            int(series["games"])
            for series in quarterfinals + semifinals + [final]
        ),
    }
    (results_dir / "playoff.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )
    return payload


def select_submission(
    league_leader: str,
    playoff_champion: str,
    *,
    results_dir: Path,
    paths: dict[str, Path] | None = None,
    head_to_head_games: int = 8,
    seed: int = 20261123,
    runner: Runner | None = None,
) -> dict[str, object]:
    results_dir.mkdir(parents=True, exist_ok=True)
    output = results_dir / "selection.json"
    if league_leader == playoff_champion:
        payload = {
            "winner": league_leader,
            "method": "league_leader",
            "games": 0,
            "score": None,
            "seed": seed,
            "tie_fallback": False,
        }
        output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        return payload
    if paths is None:
        raise ValueError("paths are required for a head-to-head selection")
    runner = runner or play_pairing
    records: list[dict] = []
    for index in range(head_to_head_games // 2):
        position = PLAYOFF_POSITIONS[index]
        records.extend(
            runner(
                paths[league_leader],
                paths[playoff_champion],
                seed=seed + 300 + index,
                starting_fen=position["fen"],
                round_index=30,
                pairing_index=index,
                name_a=league_leader,
                name_b=playoff_champion,
            )
        )
    _write_records(records, results_dir, results_dir / "selection_games.jsonl")
    score = _series_score(records, league_leader, playoff_champion)
    if score[0] > score[1]:
        winner = league_leader
        tie = False
    elif score[1] > score[0]:
        winner = playoff_champion
        tie = False
    else:
        winner = league_leader
        tie = True
    payload = {
        "winner": winner,
        "method": "head_to_head",
        "games": head_to_head_games,
        "score": list(score),
        "seed": seed,
        "tie_fallback": tie,
    }
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Run the chess agent playoff")
    parser.add_argument("--standings", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--results", required=True)
    parser.add_argument("--seed", type=int, default=20261123)
    args = parser.parse_args(argv)

    results = Path(args.results)
    standings_payload = json.loads(Path(args.standings).read_text(encoding="utf-8"))
    standings = standings_payload.get("standings", standings_payload)
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    paths = {
        entry["variant"]: Path(entry["path"])
        for entry in manifest["entries"]
        if entry.get("included") and entry.get("path")
    }
    playoff = run_playoff(
        standings, results_dir=results, paths=paths, seed=args.seed
    )
    leader = standings[0]["variant"]
    selection = select_submission(
        leader,
        playoff["champion"],
        results_dir=results,
        paths=paths,
        seed=args.seed,
    )
    print(
        json.dumps(
            {
                "champion": playoff["champion"],
                "league_leader": leader,
                "selected": selection["winner"],
                "method": selection["method"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
