"""Standings and fault helpers shared by the league and reports."""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path


def game_score(record: dict, variant: str) -> float:
    result = record["result"]
    if result["white_id"] == variant:
        return float(result["white_score"])
    if result["black_id"] == variant:
        return float(result["black_score"])
    raise ValueError(f"{variant!r} is not present in game {result.get('game_id')!r}")


def _add_fault(target: dict[str, list[str]], name: str, category: str) -> None:
    target.setdefault(name, [])
    if category not in target[name]:
        target[name].append(category)


def faults_in_record(
    record: dict, name_map: dict[str, str] | None = None
) -> dict[str, list[str]]:
    name_map = name_map or {}
    result = record["result"]
    faults: dict[str, list[str]] = {}
    fault_id = result.get("fault_agent_id")
    termination = str(result.get("termination_code", "fault"))
    if termination == "double_forfeit" and not fault_id:
        _add_fault(faults, name_map.get(result["white_id"], result["white_id"]), termination)
        _add_fault(faults, name_map.get(result["black_id"], result["black_id"]), termination)
    elif fault_id:
        _add_fault(faults, name_map.get(fault_id, fault_id), termination)
    for item in record.get("initialization_faults", []):
        agent_id = item.get("agent_id")
        if agent_id:
            _add_fault(
                faults,
                name_map.get(agent_id, agent_id),
                str(item.get("category", "initialize_failure")),
            )
    for item in record.get("hook_faults", []):
        agent_id = item.get("agent_id")
        if agent_id:
            _add_fault(
                faults,
                name_map.get(agent_id, agent_id),
                str(item.get("category", "on_game_end_failure")),
            )
    return faults


def faults_in_records(records: list[dict]) -> dict[str, list[str]]:
    totals: dict[str, list[str]] = {}
    for record in records:
        for name, categories in faults_in_record(record).items():
            for category in categories:
                _add_fault(totals, name, category)
    return totals


def head_to_head(records: list[dict], a: str, b: str) -> float:
    games = 0
    points = 0.0
    for record in records:
        result = record["result"]
        participants = {result["white_id"], result["black_id"]}
        if participants != {a, b}:
            continue
        points += game_score(record, a)
        games += 1
    return points / games if games else 0.0


def mean_move_time(records: list[dict], variant: str) -> float:
    times = [
        float(item["elapsed_seconds"])
        for record in records
        for item in record.get("move_callbacks", [])
        if item.get("agent_id") == variant
    ]
    return sum(times) / len(times) if times else float("inf")


def seeded_tiebreak(names: list[str], seed: int = 20261123) -> dict[str, int]:
    return {
        name: int(hashlib.sha256(f"{seed}:{name}".encode("utf-8")).hexdigest()[:16], 16)
        for name in names
    }


def compute_standings(
    records: list[dict],
    eliminated: set[str] | None = None,
    seed: int = 20261123,
) -> list[dict[str, object]]:
    eliminated = eliminated or set()
    filtered = [
        record
        for record in records
        if record["result"]["white_id"] not in eliminated
        and record["result"]["black_id"] not in eliminated
    ]
    if not filtered:
        return []

    stats: dict[str, dict[str, float]] = {}
    for record in filtered:
        result = record["result"]
        for name, score in (
            (result["white_id"], float(result["white_score"])),
            (result["black_id"], float(result["black_score"])),
        ):
            row = stats.setdefault(
                name,
                {"games": 0.0, "wins": 0.0, "draws": 0.0, "losses": 0.0, "points": 0.0},
            )
            row["games"] += 1.0
            row["points"] += score
            if score > 0.5:
                row["wins"] += 1.0
            elif score < 0.5:
                row["losses"] += 1.0
            else:
                row["draws"] += 1.0

    faults = faults_in_records(filtered)
    times = {name: mean_move_time(filtered, name) for name in stats}
    tiebreak = seeded_tiebreak(list(stats), seed)
    for name, row in stats.items():
        row["faults"] = float(len(faults.get(name, [])))
        row["mean_move_time"] = times[name]

    h2h_points: dict[tuple[str, str], float] = {}
    h2h_games: dict[tuple[str, str], int] = {}
    for record in filtered:
        result = record["result"]
        white = result["white_id"]
        black = result["black_id"]
        white_score = float(result["white_score"])
        black_score = float(result["black_score"])
        h2h_points[(white, black)] = h2h_points.get((white, black), 0.0) + white_score
        h2h_games[(white, black)] = h2h_games.get((white, black), 0) + 1
        h2h_points[(black, white)] = h2h_points.get((black, white), 0.0) + black_score
        h2h_games[(black, white)] = h2h_games.get((black, white), 0) + 1

    def h2h_percentage(a: str, b: str) -> float:
        games = h2h_games.get((a, b), 0)
        return h2h_points.get((a, b), 0.0) / games if games else 0.0

    names = list(stats)

    def compare(a: str, b: str) -> int:
        pa = stats[a]["points"] / stats[a]["games"]
        pb = stats[b]["points"] / stats[b]["games"]
        if pa != pb:
            return -1 if pa > pb else 1
        ha = h2h_percentage(a, b)
        hb = h2h_percentage(b, a)
        if ha != hb:
            return -1 if ha > hb else 1
        fa = stats[a]["faults"]
        fb = stats[b]["faults"]
        if fa != fb:
            return -1 if fa < fb else 1
        ma = stats[a]["mean_move_time"]
        mb = stats[b]["mean_move_time"]
        if ma != mb:
            return -1 if ma < mb else 1
        ta = tiebreak[a]
        tb = tiebreak[b]
        if ta != tb:
            return -1 if ta < tb else 1
        return (a > b) - (a < b)

    ordered = sorted(names, key=functools.cmp_to_key(compare))
    standings: list[dict[str, object]] = []
    for rank, name in enumerate(ordered, start=1):
        row = stats[name]
        standings.append(
            {
                "rank": rank,
                "variant": name,
                "games": int(row["games"]),
                "wins": int(row["wins"]),
                "draws": int(row["draws"]),
                "losses": int(row["losses"]),
                "points": row["points"],
                "points_percentage": row["points"] / row["games"],
                "faults": int(row["faults"]),
                "mean_move_time": row["mean_move_time"],
            }
        )
    return standings


def write_standings(
    path: Path, standings: list[dict], *, seed: int = 20261123
) -> None:
    import json
    from datetime import datetime

    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "seed": seed,
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "standings": standings,
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Reports, packaging, and release gates
# ---------------------------------------------------------------------------
def _load_jsonl(path: Path) -> list[dict]:
    import json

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


def _sha256(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_experiment_report(
    results_dir: Path,
    manifest_path: Path,
    coverage_path: Path,
    report_path: Path,
) -> None:
    import json
    from datetime import datetime

    from experiments.variant_catalog import coverage_rows

    records = _load_jsonl(results_dir / "games.jsonl")
    eliminated_path = results_dir / "eliminated.json"
    eliminated = set()
    if eliminated_path.exists():
        eliminated = set(json.loads(eliminated_path.read_text(encoding="utf-8")))
    standings = compute_standings(records, eliminated)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    counts = {"implemented": 0, "approximate": 0, "excluded": 0}
    for row in coverage_rows():
        counts[row["status"]] += 1
    included = sum(1 for entry in manifest["entries"] if entry.get("included"))
    excluded_entries = [
        entry["entry_id"]
        for entry in manifest["entries"]
        if entry.get("freeze_status") == "excluded"
    ]
    faults: list[dict] = []
    faults_path = results_dir / "faults.jsonl"
    if faults_path.exists():
        for line in faults_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                faults.append(json.loads(line))
    status_path = results_dir / "league_status.json"
    status = json.loads(status_path.read_text(encoding="utf-8")) if status_path.exists() else {}
    selection_path = results_dir / "selection.json"
    selection = (
        json.loads(selection_path.read_text(encoding="utf-8"))
        if selection_path.exists()
        else None
    )

    lines = [
        "# Chess Agent Strategy League Report",
        "",
        f"Generated: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        "",
        "## Method",
        "",
        "One canonical engine (`experiments/engine_core.py`) generated the standalone "
        "variants in `experiments/variants/`. League games used the official clock "
        "configuration: `GameConfig(initial_time=30.0, increment=0.3, "
        "choose_move_cap=5.0, initialize_cap=1.0, on_game_end_cap=0.5, max_plies=500)`.",
        "",
        "## Freeze and coverage",
        "",
        f"- Catalogue entries: {len(manifest['entries'])}",
        f"- Included in the freeze: {included}",
        f"- Implementation counts: {counts['implemented']} implemented, "
        f"{counts['approximate']} approximate, {counts['excluded']} excluded",
        f"- Excluded: {', '.join(excluded_entries)}",
        f"- League rounds completed: {status.get('rounds_completed', 0)}",
        f"- Games completed: {len(records)}",
        "",
        "## Standings",
        "",
        "| Rank | Variant | Games | Points % | Faults | Mean move s |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in standings[:20]:
        lines.append(
            f"| {row['rank']} | {row['variant']} | {row['games']} | "
            f"{100 * row['points_percentage']:.1f}% | {row['faults']} | "
            f"{row['mean_move_time']:.4f} |"
        )
    lines.extend(["", "## Fault log", ""])
    if faults:
        for fault in faults:
            lines.append(
                f"- {fault.get('variant')} game={fault.get('game')} "
                f"round={fault.get('round')} category={fault.get('category')}"
            )
    else:
        lines.append("No agent faults were recorded.")
    lines.extend(["", "## Selection", ""])
    if selection:
        lines.append(
            f"- Winner: {selection.get('winner')} via {selection.get('method')} "
            f"({selection.get('games', 0)} games)"
        )
    else:
        lines.append("Selection has not been recorded yet.")
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "- Self-play is a proxy for the hidden instructor and classmate field, "
            "not a prediction of official rank.",
            "- The league used a 10-round cutoff; strength of schedule is not "
            "adjusted, so the ranking is a cutoff result, not a full round robin.",
            "- Clock-aware stopping can make same-seed games differ; seeded replay "
            "is checked by the validator with its own tolerance.",
            "- The local runner does not enforce or measure the 512 MiB limit; "
            "caches and matchup memory are bounded by design.",
            "- Approximate catalogue mappings are labelled in `COVERAGE.md`; they "
            "are not claims that the full method was implemented.",
            "",
        ]
    )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")


def package_winner(
    winner_path: Path, target_path: Path, alias: str = "KiKu"
) -> dict[str, object]:
    import re

    from chess_student_app.validation import static_checks

    from experiments.engine_core import DEFAULT_CONFIG
    from experiments.generate_variants import ENGINE_PATH, render_variant
    from experiments.variant_catalog import CATALOGUE

    source = winner_path.read_text(encoding="utf-8")
    match = re.search(r'"""Catalogue: (B\d+|C\d+)', source)
    if match is None:
        raise ValueError(f"could not identify the catalogue entry in {winner_path}")
    entry = CATALOGUE[match.group(1)]
    engine_source = ENGINE_PATH.read_text(encoding="utf-8")
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(render_variant(engine_source, entry, alias=alias), encoding="utf-8")
    checks = static_checks(target_path)
    if not all(check["passed"] for check in checks):
        raise ValueError(f"packaged file failed static checks: {checks}")
    return {
        "path": str(target_path),
        "bytes": target_path.stat().st_size,
        "sha256": _sha256(target_path),
        "checks": checks,
    }


def release_gate(random_summary: dict, greedy_summary: dict) -> list[str]:
    failures: list[str] = []
    for label, summary in (("random", random_summary), ("greedy", greedy_summary)):
        if int(summary.get("games_played", 0)) != 20:
            failures.append(
                f"{label}: expected 20 games, got {summary.get('games_played')}"
            )
        if int(summary.get("faults", 0)) != 0:
            failures.append(f"{label}: {summary.get('faults')} agent fault(s)")
    return failures


def release_summary(
    target_path: Path,
    random_summary: Path,
    greedy_summary: Path,
    out_path: Path,
) -> dict[str, object]:
    import json
    from datetime import datetime

    from chess_student_app.validation import format_validation, validate_agent

    random_payload = json.loads(random_summary.read_text(encoding="utf-8"))
    greedy_payload = json.loads(greedy_summary.read_text(encoding="utf-8"))
    failures = release_gate(random_payload, greedy_payload)
    validation = validate_agent(target_path)
    payload = {
        "target": str(target_path),
        "bytes": target_path.stat().st_size,
        "sha256": _sha256(target_path),
        "validation": {
            "submission_ready": validation["submission_ready"],
            "status": validation["status"],
            "formatted": format_validation(validation),
        },
        "random": {
            key: random_payload.get(key)
            for key in ("games_played", "wins", "draws", "losses", "faults")
        },
        "greedy": {
            key: greedy_payload.get(key)
            for key in ("games_played", "wins", "draws", "losses", "faults")
        },
        "gate_failures": failures,
        "submission_ready": validation["submission_ready"] and not failures,
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Analyze league evidence")
    subparsers = parser.add_subparsers(dest="command", required=True)
    standings_parser = subparsers.add_parser("standings")
    standings_parser.add_argument("--results", required=True)
    standings_parser.add_argument("--manifest", required=True)
    standings_parser.add_argument("--seed", type=int, default=20261123)
    package_parser = subparsers.add_parser("package")
    package_parser.add_argument("--selection", required=True)
    package_parser.add_argument("--manifest", required=True)
    package_parser.add_argument("--target", required=True)
    package_parser.add_argument("--archive", required=True)
    release_parser = subparsers.add_parser("release")
    release_parser.add_argument("--target", required=True)
    release_parser.add_argument("--random-summary", required=True)
    release_parser.add_argument("--greedy-summary", required=True)
    release_parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    if args.command == "standings":
        results = Path(args.results)
        records = _load_jsonl(results / "games.jsonl")
        eliminated_path = results / "eliminated.json"
        eliminated = (
            set(json.loads(eliminated_path.read_text(encoding="utf-8")))
            if eliminated_path.exists()
            else set()
        )
        standings = compute_standings(records, eliminated, seed=args.seed)
        write_standings(results / "standings.json", standings, seed=args.seed)
        write_experiment_report(
            results,
            Path(args.manifest),
            Path("experiments/COVERAGE.md"),
            results / "report.md",
        )
        write_experiment_report(
            results,
            Path(args.manifest),
            Path("experiments/COVERAGE.md"),
            Path("experiments/REPORT.md"),
        )
        print(f"standings={len(standings)} report={results / 'report.md'}")
        return 0

    if args.command == "package":
        selection = json.loads(Path(args.selection).read_text(encoding="utf-8"))
        manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
        winner = selection.get("winner")
        path = None
        for entry in manifest["entries"]:
            if entry.get("variant") == winner and entry.get("path"):
                path = Path(entry["path"])
                break
        if path is None:
            raise SystemExit(f"winner {winner!r} is not in the freeze manifest")
        result = package_winner(path, Path(args.target))
        archive = Path(args.archive)
        archive.parent.mkdir(parents=True, exist_ok=True)
        archive.write_bytes(Path(args.target).read_bytes())
        result["archive"] = str(archive)
        result["archive_sha256"] = _sha256(archive)
        print(json.dumps(result, indent=2))
        return 0

    result = release_summary(
        Path(args.target),
        Path(args.random_summary),
        Path(args.greedy_summary),
        Path(args.out),
    )
    print(json.dumps(result, indent=2))
    return 0 if result["submission_ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
