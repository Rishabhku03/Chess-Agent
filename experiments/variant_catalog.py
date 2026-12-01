"""Catalogue mapping for all 79 strategy entries.

Part B entries are B1-B42 and Part C entries are C1-C37. The nine excluded
entries are fixed by the approved spec. Every other entry gets a generated
variant configuration; the coverage table states whether the mapping is a real
implementation or a labelled approximation.
"""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass
from pathlib import Path

from experiments.engine_core import DEFAULT_CONFIG


_PORTFOLIO = [
    {"max_depth": 2, "quiescence": True, "pvs": False},
    {"max_depth": 4, "quiescence": True, "pvs": True},
    {
        "max_depth": 5,
        "quiescence": True,
        "pvs": True,
        "aspiration": True,
        "lmr": True,
    },
]


PROFILES: dict[str, dict[str, object]] = {
    "core": {
        "max_depth": 3,
        "quiescence": False,
        "tt_size": 0,
        "ordering": "mvv_lva",
        "eval_mode": "material",
        "king_safety": False,
        "pawn_structure": False,
    },
    "search": {
        "max_depth": 4,
        "quiescence": True,
        "tt_size": 20000,
        "ordering": "full",
        "eval_mode": "phase",
    },
    "deep": {
        "max_depth": 6,
        "quiescence": True,
        "tt_size": 30000,
        "ordering": "full",
        "eval_mode": "phase",
    },
    "full": {
        "max_depth": 5,
        "quiescence": True,
        "tt_size": 30000,
        "ordering": "full",
        "eval_mode": "phase",
        "pvs": True,
        "aspiration": True,
        "lmr": True,
        "null_move": True,
        "futility": True,
        "see": True,
        "check_extension": True,
    },
    "bayes_zero": {
        "opponent_model": "bayes",
        "model_allowance": 0,
        "model_candidates": 3,
    },
    "bayes_10": {
        "opponent_model": "bayes",
        "model_allowance": 10,
        "model_candidates": 3,
    },
    "bayes_25": {
        "opponent_model": "bayes",
        "model_allowance": 25,
        "model_candidates": 4,
    },
    "regret": {
        "opponent_model": "regret",
        "model_allowance": 25,
        "model_candidates": 3,
    },
    "robust": {
        "opponent_model": "robust",
        "model_allowance": 25,
        "model_candidates": 3,
    },
    "probe": {
        "opponent_model": "probe",
        "model_allowance": 20,
        "model_candidates": 3,
    },
    "meta": {
        "meta_time": True,
        "stability_bonus": 0.2,
    },
    "short_time": {"time_budget": 0.35},
    "long_time": {"time_budget": 1.3},
    "draw_neg": {"draw_contempt": -20},
    "draw_pos": {"draw_contempt": 20},
    "endgame": {"endgame_progress": True},
    "exp3": {"portfolio": _PORTFOLIO, "selection_mode": "exp3"},
    "thompson": {"portfolio": _PORTFOLIO, "selection_mode": "thompson"},
    "fictitious": {"portfolio": _PORTFOLIO, "selection_mode": "fictitious"},
    "uniform_mix": {"portfolio": _PORTFOLIO, "selection_mode": "uniform"},
    "td": {"td_adapt": True, "td_rate": 0.03},
    "mtdf": {"mtdf": True},
    "mcts_approx": {
        "max_depth": 2,
        "seed_tiebreak": True,
        "tie_epsilon": 30,
    },
    "mcts_minimax_approx": {
        "max_depth": 4,
        "pvs": True,
        "tie_epsilon": 15,
    },
    "proof_approx": {
        "max_depth": 6,
        "check_extension": True,
    },
    "bstar_approx": {
        "aspiration": True,
        "tt_size": 50000,
    },
    "ubfm_approx": {
        "max_depth": 7,
        "tt_size": 50000,
    },
    "integrated": {
        "opponent_model": "bayes",
        "model_allowance": 10,
        "model_candidates": 3,
        "meta_time": True,
        "stability_bonus": 0.1,
        "draw_contempt": -10,
        "endgame_progress": True,
    },
    "no_q": {"quiescence": False},
    "no_tt": {"tt_size": 0},
    "no_order": {"ordering": "none"},
    "no_seed": {"seed_tiebreak": False},
    "seed_tie": {"seed_tiebreak": True, "tie_epsilon": 10},
    "eval_mat": {"eval_mode": "material"},
    "eval_pos": {"eval_mode": "positional"},
    "eval_phase": {"eval_mode": "phase"},
}


def _merge(*profiles: str) -> dict[str, object]:
    result: dict[str, object] = copy.deepcopy(dict(DEFAULT_CONFIG))
    for profile in profiles:
        result.update(copy.deepcopy(PROFILES[profile]))
    return result


_RAW: list[tuple[str, str, tuple[str, ...], str, str]] = [
    ("B1", "Minimax negamax bounded backward induction", ("core",), "implemented", ""),
    ("B2", "Bayesian opponent-type modeling", ("full", "bayes_zero"), "implemented", ""),
    ("B3", "Expectimax expected utility", ("full", "bayes_10"), "implemented", "One-ply expected utility over three reply categories."),
    ("B4", "M-star opponent-model search", ("full", "bayes_10"), "approximate", "One-ply behavioral model; recursive models of models are not implemented."),
    ("B5", "Quantal response bounded-rational reply", ("full", "bayes_25"), "approximate", "Posterior-weighted reply categories; no softmax quantal-response equilibrium."),
    ("B6", "Robust best response conservative exploitation", ("full", "robust"), "implemented", ""),
    ("B7", "Minimax regret over opponent scenarios", ("full", "regret"), "implemented", ""),
    ("B8", "Seeded mixed strategies", ("full", "uniform_mix"), "implemented", ""),
    ("B9", "Restricted Nash strategy portfolio", (), "excluded", "Offline restricted Nash mixture; the spec excludes it."),
    ("B10", "Fictitious play empirical frequencies", ("full", "fictitious"), "implemented", ""),
    ("B11", "EXP3 adversarial bandit policy selection", ("full", "exp3"), "implemented", ""),
    ("B12", "Thompson sampling posterior policy selection", ("full", "thompson"), "implemented", ""),
    ("B13", "Risk-sensitive and series-aware utility", (), "excluded", "Needs unavailable stage, horizon, and rank context."),
    ("B14", "Rational metareasoning value of computation", ("full", "meta"), "implemented", "Stability-based time extension, not an exact value-of-computation controller."),
    ("B15", "Information-seeking play", ("full", "probe"), "implemented", "Bounded reply-spread bonus among credible candidates."),
    ("B16", "Double oracle PSRO evolutionary population", (), "excluded", "Offline population development; the spec excludes it."),
    ("B17", "Dominance and nontransitivity analysis", (), "excluded", "Offline analysis; the spec excludes it."),
    ("B18", "Practical difficulty error-inducing play", ("full", "robust"), "approximate", "Worst-case reply value is a proxy; defensive difficulty is not estimated."),
    ("B19", "Alpha-beta pruning", ("search",), "implemented", ""),
    ("B20", "Iterative deepening anytime search", ("deep",), "implemented", ""),
    ("B21", "Quiescence search", ("full",), "implemented", ""),
    ("B22", "Transposition tables position hashing", ("full",), "implemented", ""),
    ("B23", "Move ordering killer and history heuristics", ("full",), "implemented", ""),
    ("B24", "Principal variation search NegaScout", ("full",), "implemented", ""),
    ("B25", "Aspiration windows", ("full",), "implemented", ""),
    ("B26", "MTD(f)", ("full", "mtdf"), "implemented", "Bounded zero-window driver with a full-window fallback."),
    ("B27", "Late move reductions", ("full",), "implemented", ""),
    ("B28", "Verified null-move pruning", ("full",), "implemented", "Null move is guarded by depth, check, and non-pawn material; no separate verification search."),
    ("B29", "Futility pruning razoring", ("full",), "implemented", ""),
    ("B30", "Static exchange evaluation", ("full",), "approximate", "Capture ordering uses victim and attacker values, not a full exchange search."),
    ("B31", "Selective extensions", ("full",), "implemented", "Check extension with a two-extension cap."),
    ("B32", "Phase-aware tapered evaluation", ("full", "eval_phase"), "implemented", ""),
    ("B33", "Incremental evaluation and reusable caches", ("full", "eval_phase"), "approximate", "Evaluation is recomputed from the board; no incremental deltas."),
    ("B34", "Endgame-specific rules and exact subproblems", ("full", "endgame"), "approximate", "Endgame progress term; no exact subproblem solver."),
    ("B35", "Draw-aware and history-aware utility", ("full", "draw_neg"), "implemented", ""),
    ("B36", "Deadline-aware time management and legal fallback", ("full", "short_time"), "implemented", ""),
    ("B37", "Monte Carlo tree search UCT rollouts", ("full", "mcts_approx"), "approximate", "No tree sampling or rollouts; shallow seeded tie-breaking only."),
    ("B38", "MCTS with implicit minimax backups", ("full", "mcts_minimax_approx"), "approximate", "No sampling tree; minimax search with seeded tie-breaking."),
    ("B39", "Proof-number search", ("full", "proof_approx"), "approximate", "No proof-number structure; check extensions only."),
    ("B40", "Best-first uncertainty search B-star", ("full", "bstar_approx"), "approximate", "Aspiration and transposition storage, not B* or conspiracy numbers."),
    ("B41", "Unbounded best-first minimax UBFM", ("full", "ubfm_approx"), "approximate", "Deeper iterative search, not UBFM completion semantics."),
    ("B42", "Temporal-difference small parameter adaptation", ("full", "td"), "implemented", "One bounded matchup-local weight, not full TD learning."),
    ("C1", "Core minimax alpha-beta deepening quiescence cache ordering", ("full",), "implemented", ""),
    ("C2", "Core plus PVS and aspiration windows", ("full",), "implemented", ""),
    ("C3", "Core plus MTD(f) and transposition bounds", ("full", "mtdf"), "implemented", "Bounded MTD(f) driver."),
    ("C4", "Core plus SEE and guarded futility", ("full",), "approximate", "SEE is a capture-ordering approximation."),
    ("C5", "Core plus late move reductions and extensions", ("full",), "implemented", ""),
    ("C6", "Core plus verified null-move pruning and endgame guards", ("full",), "implemented", "Guarded null move; no separate verification search."),
    ("C7", "Core plus tapered evaluation incremental updates and pawn cache", ("full", "eval_phase"), "approximate", "Tapered evaluation only; no incremental updates or pawn cache."),
    ("C8", "Core plus mate proof search and endgame objectives", ("full", "endgame"), "approximate", "Endgame progress term; no dedicated mate-proof search."),
    ("C9", "Core plus draw history and progress-aware endgames", ("full", "draw_pos"), "implemented", ""),
    ("C10", "Core plus Bayesian types expected utility and allowance", ("full", "bayes_10"), "implemented", ""),
    ("C11", "Design 10 plus quantal reply probabilities", ("full", "bayes_25"), "approximate", "Posterior-weighted categories, not quantal-response probabilities."),
    ("C12", "Core plus shallow M-star models", ("full", "probe"), "approximate", "One-ply behavioral model; no shallow opponent search."),
    ("C13", "Core plus opponent scenarios and minimax regret", ("full", "regret"), "implemented", ""),
    ("C14", "Bayesian prediction with ambiguity-aware response", ("full", "robust"), "approximate", "Finite worst-case rule, not distributionally robust optimization."),
    ("C15", "Core plus posterior sampling and candidate restriction", ("full", "bayes_zero"), "implemented", ""),
    ("C16", "Core plus Bayesian types and bounded information seeking", ("full", "probe"), "implemented", "Bounded reply-spread bonus."),
    ("C17", "Core plus opponent model and defensive-difficulty preference", ("full", "robust"), "approximate", "Worst-case reply value is a proxy for defensive difficulty."),
    ("C18", "Core plus clock-aware opponent model", ("full", "meta"), "approximate", "Timing controller only; no clock-based opponent model."),
    ("C19", "Iterative deepening with decision stability and adaptive time", ("full", "meta"), "implemented", ""),
    ("C20", "Core plus opponent model mate search and computation selector", ("full", "integrated"), "approximate", "Fixed ordered rule, not a value-of-computation selector."),
    ("C21", "Core plus uncertainty-aware seeded tie-breaking", ("full", "uniform_mix"), "implemented", ""),
    ("C22", "Offline payoff matrix and restricted Nash mixture", (), "excluded", "Offline mixture; the spec excludes it."),
    ("C23", "Restricted mixture plus Bayesian update", (), "excluded", "Offline mixture; the spec excludes it."),
    ("C24", "Small policy portfolio with EXP3", ("full", "exp3"), "implemented", ""),
    ("C25", "Portfolio with Thompson sampling", ("full", "thompson"), "implemented", ""),
    ("C26", "Portfolio with smoothed fictitious play", ("full", "fictitious"), "implemented", ""),
    ("C27", "Policy payoff scenarios and minimax regret", (), "excluded", "Offline policy payoff table; the spec excludes it."),
    ("C28", "Own-policy population and PSRO", (), "excluded", "Offline population method; the spec excludes it."),
    ("C29", "MCTS with heuristic evaluation and implicit minimax", ("full", "mcts_approx"), "approximate", "No sampling tree; minimax with seeded tie-breaking."),
    ("C30", "MCTS with tactical verification and solved outcomes", ("full", "proof_approx"), "approximate", "No sampling tree; check extensions only."),
    ("C31", "UBFM descent with completion", ("full", "ubfm_approx"), "approximate", "Deeper iterative search, not UBFM completion semantics."),
    ("C32", "B-star conspiracy search with evaluator uncertainty", ("full", "bstar_approx"), "approximate", "Aspiration and transposition storage, not B* uncertainty intervals."),
    ("C33", "Core plus tiny TD updates and shrinkage", ("full", "td"), "implemented", "One bounded matchup-local weight."),
    ("C34", "Core plus small evaluation ensemble", ("full", "eval_phase"), "approximate", "One evaluation function; no ensemble disagreement check."),
    ("C35", "Context-dependent policy selection with phase evaluation", ("full", "integrated"), "approximate", "Fixed phase/feature switching; no per-move policy selector."),
    ("C36", "Opponent outcome model with finite-series utility", (), "excluded", "Needs unavailable series context."),
    ("C37", "Integrated efficient Core with Bayesian response and metareasoning", ("full", "integrated"), "implemented", ""),
]


_ALIAS_PATTERN = re.compile(r"[^A-Za-z0-9 ._-]")


def _alias(entry_id: str, title: str) -> str:
    cleaned = _ALIAS_PATTERN.sub(" ", f"{entry_id} {title}")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:40].rstrip()


@dataclass(frozen=True)
class Entry:
    entry_id: str
    title: str
    status: str
    variant_name: str
    overrides: dict[str, object]
    note: str

    @property
    def included(self) -> bool:
        return self.status != "excluded"


CATALOGUE: dict[str, Entry] = {}
for _entry_id, _title, _profiles, _status, _note in _RAW:
    _overrides: dict[str, object] = {}
    if _profiles:
        _overrides = _merge(*_profiles)
    CATALOGUE[_entry_id] = Entry(
        entry_id=_entry_id,
        title=_title,
        status=_status,
        variant_name=_alias(_entry_id, _title),
        overrides=_overrides,
        note=_note,
    )

EXCLUDED: dict[str, str] = {
    entry_id: entry.note
    for entry_id, entry in CATALOGUE.items()
    if entry.status == "excluded"
}


def coverage_rows() -> list[dict[str, object]]:
    return [
        {
            "id": entry.entry_id,
            "title": entry.title,
            "status": entry.status,
            "variant": entry.variant_name if entry.status != "excluded" else "",
            "note": entry.note,
        }
        for entry in CATALOGUE.values()
    ]


def write_coverage(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Catalogue coverage",
        "",
        "All 79 entries from `STRATEGIES.MD`: B1-B42 and C1-C37. "
        "`implemented` means the enabled behavior has a real code path and test. "
        "`approximate` means the entry is represented by a bounded approximation, "
        "not a full implementation. The nine excluded entries are fixed by the "
        "approved spec.",
        "",
        "| ID | Title | Status | Variant | Reason / approximation |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in coverage_rows():
        lines.append(
            "| {id} | {title} | {status} | {variant} | {note} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
