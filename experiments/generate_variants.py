"""Generate standalone variant files and the freeze manifest."""

from __future__ import annotations

import argparse
import hashlib
import pprint
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import chess

from chess_student_app.agent_process import AgentProcess, AgentProcessError
from chess_student_app.controller import (
    GameConfig,
    LocalEndpoint,
    WorkerEndpoint,
    play_game,
    stable_id,
)
from chess_student_app.validation import static_checks
from public_agents import RandomAgent

from experiments.engine_core import DEFAULT_CONFIG
from experiments.variant_catalog import CATALOGUE, Entry, write_coverage


ENGINE_PATH = Path(__file__).with_name("engine_core.py")
DEFAULT_OUT = Path(__file__).with_name("variants")
SMOKE_CONFIG = GameConfig(max_plies=80)


def _strip_module_docstring(source: str) -> str:
    if source.startswith('"""'):
        parts = source.split('"""', 2)
        if len(parts) == 3:
            return parts[2].lstrip("\n")
    return source


def render_variant(
    engine_source: str, entry: Entry, alias: str | None = None
) -> str:
    engine_body = _strip_module_docstring(engine_source)
    merged = dict(DEFAULT_CONFIG)
    merged.update(entry.overrides)
    name = alias or entry.variant_name
    header = (
        f'"""Catalogue: {entry.entry_id} — {entry.title}. '
        "Generated file; hand edits belong in engine_core.py or variant_catalog.py."
        '"""\n\n'
        "from __future__ import annotations\n\n"
    )
    wrapper = (
        "\n\nfrom chess_tournament_api import ChessAgent, Observation\n\n\n"
        "class GeneratedAgent(ChessAgent):\n"
        f'    name = "{name}"\n'
        f"    CONFIG = {pprint.pformat(merged, width=100, sort_dicts=True)}\n\n"
        "    def __init__(self) -> None:\n"
        "        self._engine = Engine(self.CONFIG)\n\n"
        "    def initialize(self, *, color, opponent_id, time_control, seed) -> None:\n"
        "        self._engine.initialize(\n"
        "            color=color,\n"
        "            opponent_id=opponent_id,\n"
        "            time_control=time_control,\n"
        "            seed=seed,\n"
        "        )\n\n"
        "    def choose_move(self, observation: Observation) -> str:\n"
        "        return self._engine.choose_move(observation)\n\n"
        "    def on_game_end(self, result) -> None:\n"
        "        self._engine.on_game_end(result)\n"
    )
    return header + engine_body + wrapper


def generate_all(
    out_dir: Path, engine_source: str | None = None
) -> dict[str, Path]:
    source = engine_source
    if source is None:
        source = ENGINE_PATH.read_text(encoding="utf-8")
    out_dir.mkdir(parents=True, exist_ok=True)
    generated: dict[str, Path] = {}
    for entry_id, entry in CATALOGUE.items():
        if entry.status == "excluded":
            continue
        path = out_dir / f"{entry_id}.py"
        path.write_text(render_variant(source, entry), encoding="utf-8")
        generated[entry_id] = path
    return generated


def _candidate_faults(record: dict, alias: str) -> list[str]:
    faults: list[str] = []
    result = record["result"]
    if result.get("fault_agent_id") == alias:
        faults.append(str(result.get("termination_code", "fault")))
    for fault in record.get("initialization_faults", []):
        if fault.get("agent_id") == alias:
            faults.append(str(fault.get("category", "initialize_failure")))
    for fault in record.get("hook_faults", []):
        if fault.get("agent_id") == alias:
            faults.append(str(fault.get("category", "on_game_end_failure")))
    return faults


def smoke_variant(path: Path) -> dict[str, object]:
    checks = static_checks(path)
    development_passed = all(
        check["passed"] for check in checks if check["name"] != "filename"
    )
    if not development_passed:
        return {
            "path": str(path),
            "alias": None,
            "static_passed": False,
            "game_completed": False,
            "fault": "static checks failed: "
            + ", ".join(
                check["name"]
                for check in checks
                if not check["passed"] and check["name"] != "filename"
            ),
        }

    try:
        process = AgentProcess(path, startup_timeout=5.0)
    except AgentProcessError as exc:
        return {
            "path": str(path),
            "alias": None,
            "static_passed": True,
            "game_completed": False,
            "fault": f"{exc.category}: {exc}",
        }
    alias = process.alias
    process.close()

    candidate = None
    opponent = None
    try:
        candidate = WorkerEndpoint(str(path), startup_timeout=5.0)
        opponent = LocalEndpoint(RandomAgent())
        record = play_game(
            candidate,
            opponent,
            white_id=alias,
            black_id="Random",
            white_opponent_id="opponent-b",
            black_opponent_id="opponent-a",
            match_id=stable_id("smoke", path.name),
            match_game_index=1,
            seed=20261123,
            config=SMOKE_CONFIG,
            starting_fen=chess.STARTING_FEN,
        )
        faults = _candidate_faults(record, alias)
        return {
            "path": str(path),
            "alias": alias,
            "static_passed": True,
            "game_completed": not faults,
            "fault": "; ".join(faults) if faults else None,
        }
    except (AgentProcessError, OSError, ValueError) as exc:
        return {
            "path": str(path),
            "alias": alias,
            "static_passed": True,
            "game_completed": False,
            "fault": f"{type(exc).__name__}: {exc}",
        }
    finally:
        if candidate is not None:
            candidate.close()
        if opponent is not None:
            opponent.close()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_freeze_manifest(
    path: Path,
    entries: dict[str, Entry],
    generated: dict[str, Path],
    smoke: dict[str, dict],
    frozen_at: str,
) -> dict[str, object]:
    manifest_entries: list[dict[str, object]] = []
    included = 0
    for entry_id, entry in entries.items():
        generated_path = generated.get(entry_id)
        smoke_result = smoke.get(entry_id)
        if entry.status == "excluded":
            freeze_status = "excluded"
            is_included = False
        elif (
            generated_path is not None
            and generated_path.exists()
            and smoke_result is not None
            and smoke_result.get("static_passed")
            and smoke_result.get("game_completed")
            and smoke_result.get("fault") is None
        ):
            freeze_status = "included"
            is_included = True
            included += 1
        else:
            freeze_status = "not_implemented"
            is_included = False
        manifest_entries.append(
            {
                "entry_id": entry_id,
                "title": entry.title,
                "catalogue_status": entry.status,
                "variant": entry.variant_name,
                "path": str(generated_path) if generated_path else None,
                "sha256": _sha256(generated_path) if generated_path and generated_path.exists() else None,
                "included": is_included,
                "freeze_status": freeze_status,
                "note": entry.note,
            }
        )
    payload = {
        "frozen_at": frozen_at,
        "spec": ".scratch/chess-agent-league/spec.md",
        "total_entries": len(manifest_entries),
        "included": included,
        "entries": manifest_entries,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    import json

    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate chess league variants")
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--coverage", default=str(Path(__file__).with_name("COVERAGE.md")))
    parser.add_argument("--manifest", default=str(Path(__file__).with_name("freeze.json")))
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)

    out_dir = Path(args.out)
    generated = generate_all(out_dir)
    write_coverage(Path(args.coverage))
    smoke: dict[str, dict] = {}
    if args.smoke:
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
            results = list(
                executor.map(smoke_variant, [generated[key] for key in generated])
            )
        smoke = {
            entry_id: result
            for entry_id, result in zip(generated.keys(), results)
        }
        for entry_id, result in smoke.items():
            if not result["game_completed"]:
                print(f"SMOKE FAIL {entry_id}: {result['fault']}", file=sys.stderr)
    frozen_at = datetime.now().astimezone().isoformat(timespec="seconds")
    manifest = write_freeze_manifest(
        Path(args.manifest), CATALOGUE, generated, smoke, frozen_at
    )
    print(
        f"generated={len(generated)} included={manifest['included']} "
        f"manifest={args.manifest}"
    )
    return 0 if manifest["included"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
