# Catalogue coverage

All 79 entries from `STRATEGIES.MD`: B1-B42 and C1-C37. `implemented` means the enabled behavior has a real code path and test. `approximate` means the entry is represented by a bounded approximation, not a full implementation. The nine excluded entries are fixed by the approved spec.

| ID | Title | Status | Variant | Reason / approximation |
| --- | --- | --- | --- | --- |
| B1 | Minimax negamax bounded backward induction | implemented | B1 Minimax negamax bounded backward indu |  |
| B2 | Bayesian opponent-type modeling | implemented | B2 Bayesian opponent-type modeling |  |
| B3 | Expectimax expected utility | implemented | B3 Expectimax expected utility | One-ply expected utility over three reply categories. |
| B4 | M-star opponent-model search | approximate | B4 M-star opponent-model search | One-ply behavioral model; recursive models of models are not implemented. |
| B5 | Quantal response bounded-rational reply | approximate | B5 Quantal response bounded-rational rep | Posterior-weighted reply categories; no softmax quantal-response equilibrium. |
| B6 | Robust best response conservative exploitation | implemented | B6 Robust best response conservative exp |  |
| B7 | Minimax regret over opponent scenarios | implemented | B7 Minimax regret over opponent scenario |  |
| B8 | Seeded mixed strategies | implemented | B8 Seeded mixed strategies |  |
| B9 | Restricted Nash strategy portfolio | excluded |  | Offline restricted Nash mixture; the spec excludes it. |
| B10 | Fictitious play empirical frequencies | implemented | B10 Fictitious play empirical frequencie |  |
| B11 | EXP3 adversarial bandit policy selection | implemented | B11 EXP3 adversarial bandit policy selec |  |
| B12 | Thompson sampling posterior policy selection | implemented | B12 Thompson sampling posterior policy s |  |
| B13 | Risk-sensitive and series-aware utility | excluded |  | Needs unavailable stage, horizon, and rank context. |
| B14 | Rational metareasoning value of computation | implemented | B14 Rational metareasoning value of comp | Stability-based time extension, not an exact value-of-computation controller. |
| B15 | Information-seeking play | implemented | B15 Information-seeking play | Bounded reply-spread bonus among credible candidates. |
| B16 | Double oracle PSRO evolutionary population | excluded |  | Offline population development; the spec excludes it. |
| B17 | Dominance and nontransitivity analysis | excluded |  | Offline analysis; the spec excludes it. |
| B18 | Practical difficulty error-inducing play | approximate | B18 Practical difficulty error-inducing | Worst-case reply value is a proxy; defensive difficulty is not estimated. |
| B19 | Alpha-beta pruning | implemented | B19 Alpha-beta pruning |  |
| B20 | Iterative deepening anytime search | implemented | B20 Iterative deepening anytime search |  |
| B21 | Quiescence search | implemented | B21 Quiescence search |  |
| B22 | Transposition tables position hashing | implemented | B22 Transposition tables position hashin |  |
| B23 | Move ordering killer and history heuristics | implemented | B23 Move ordering killer and history heu |  |
| B24 | Principal variation search NegaScout | implemented | B24 Principal variation search NegaScout |  |
| B25 | Aspiration windows | implemented | B25 Aspiration windows |  |
| B26 | MTD(f) | implemented | B26 MTD f | Bounded zero-window driver with a full-window fallback. |
| B27 | Late move reductions | implemented | B27 Late move reductions |  |
| B28 | Verified null-move pruning | implemented | B28 Verified null-move pruning | Null move is guarded by depth, check, and non-pawn material; no separate verification search. |
| B29 | Futility pruning razoring | implemented | B29 Futility pruning razoring |  |
| B30 | Static exchange evaluation | approximate | B30 Static exchange evaluation | Capture ordering uses victim and attacker values, not a full exchange search. |
| B31 | Selective extensions | implemented | B31 Selective extensions | Check extension with a two-extension cap. |
| B32 | Phase-aware tapered evaluation | implemented | B32 Phase-aware tapered evaluation |  |
| B33 | Incremental evaluation and reusable caches | approximate | B33 Incremental evaluation and reusable | Evaluation is recomputed from the board; no incremental deltas. |
| B34 | Endgame-specific rules and exact subproblems | approximate | B34 Endgame-specific rules and exact sub | Endgame progress term; no exact subproblem solver. |
| B35 | Draw-aware and history-aware utility | implemented | B35 Draw-aware and history-aware utility |  |
| B36 | Deadline-aware time management and legal fallback | implemented | B36 Deadline-aware time management and l |  |
| B37 | Monte Carlo tree search UCT rollouts | approximate | B37 Monte Carlo tree search UCT rollouts | No tree sampling or rollouts; shallow seeded tie-breaking only. |
| B38 | MCTS with implicit minimax backups | approximate | B38 MCTS with implicit minimax backups | No sampling tree; minimax search with seeded tie-breaking. |
| B39 | Proof-number search | approximate | B39 Proof-number search | No proof-number structure; check extensions only. |
| B40 | Best-first uncertainty search B-star | approximate | B40 Best-first uncertainty search B-star | Aspiration and transposition storage, not B* or conspiracy numbers. |
| B41 | Unbounded best-first minimax UBFM | approximate | B41 Unbounded best-first minimax UBFM | Deeper iterative search, not UBFM completion semantics. |
| B42 | Temporal-difference small parameter adaptation | implemented | B42 Temporal-difference small parameter | One bounded matchup-local weight, not full TD learning. |
| C1 | Core minimax alpha-beta deepening quiescence cache ordering | implemented | C1 Core minimax alpha-beta deepening qui |  |
| C2 | Core plus PVS and aspiration windows | implemented | C2 Core plus PVS and aspiration windows |  |
| C3 | Core plus MTD(f) and transposition bounds | implemented | C3 Core plus MTD f and transposition bou | Bounded MTD(f) driver. |
| C4 | Core plus SEE and guarded futility | approximate | C4 Core plus SEE and guarded futility | SEE is a capture-ordering approximation. |
| C5 | Core plus late move reductions and extensions | implemented | C5 Core plus late move reductions and ex |  |
| C6 | Core plus verified null-move pruning and endgame guards | implemented | C6 Core plus verified null-move pruning | Guarded null move; no separate verification search. |
| C7 | Core plus tapered evaluation incremental updates and pawn cache | approximate | C7 Core plus tapered evaluation incremen | Tapered evaluation only; no incremental updates or pawn cache. |
| C8 | Core plus mate proof search and endgame objectives | approximate | C8 Core plus mate proof search and endga | Endgame progress term; no dedicated mate-proof search. |
| C9 | Core plus draw history and progress-aware endgames | implemented | C9 Core plus draw history and progress-a |  |
| C10 | Core plus Bayesian types expected utility and allowance | implemented | C10 Core plus Bayesian types expected ut |  |
| C11 | Design 10 plus quantal reply probabilities | approximate | C11 Design 10 plus quantal reply probabi | Posterior-weighted categories, not quantal-response probabilities. |
| C12 | Core plus shallow M-star models | approximate | C12 Core plus shallow M-star models | One-ply behavioral model; no shallow opponent search. |
| C13 | Core plus opponent scenarios and minimax regret | implemented | C13 Core plus opponent scenarios and min |  |
| C14 | Bayesian prediction with ambiguity-aware response | approximate | C14 Bayesian prediction with ambiguity-a | Finite worst-case rule, not distributionally robust optimization. |
| C15 | Core plus posterior sampling and candidate restriction | implemented | C15 Core plus posterior sampling and can |  |
| C16 | Core plus Bayesian types and bounded information seeking | implemented | C16 Core plus Bayesian types and bounded | Bounded reply-spread bonus. |
| C17 | Core plus opponent model and defensive-difficulty preference | approximate | C17 Core plus opponent model and defensi | Worst-case reply value is a proxy for defensive difficulty. |
| C18 | Core plus clock-aware opponent model | approximate | C18 Core plus clock-aware opponent model | Timing controller only; no clock-based opponent model. |
| C19 | Iterative deepening with decision stability and adaptive time | implemented | C19 Iterative deepening with decision st |  |
| C20 | Core plus opponent model mate search and computation selector | approximate | C20 Core plus opponent model mate search | Fixed ordered rule, not a value-of-computation selector. |
| C21 | Core plus uncertainty-aware seeded tie-breaking | implemented | C21 Core plus uncertainty-aware seeded t |  |
| C22 | Offline payoff matrix and restricted Nash mixture | excluded |  | Offline mixture; the spec excludes it. |
| C23 | Restricted mixture plus Bayesian update | excluded |  | Offline mixture; the spec excludes it. |
| C24 | Small policy portfolio with EXP3 | implemented | C24 Small policy portfolio with EXP3 |  |
| C25 | Portfolio with Thompson sampling | implemented | C25 Portfolio with Thompson sampling |  |
| C26 | Portfolio with smoothed fictitious play | implemented | C26 Portfolio with smoothed fictitious p |  |
| C27 | Policy payoff scenarios and minimax regret | excluded |  | Offline policy payoff table; the spec excludes it. |
| C28 | Own-policy population and PSRO | excluded |  | Offline population method; the spec excludes it. |
| C29 | MCTS with heuristic evaluation and implicit minimax | approximate | C29 MCTS with heuristic evaluation and i | No sampling tree; minimax with seeded tie-breaking. |
| C30 | MCTS with tactical verification and solved outcomes | approximate | C30 MCTS with tactical verification and | No sampling tree; check extensions only. |
| C31 | UBFM descent with completion | approximate | C31 UBFM descent with completion | Deeper iterative search, not UBFM completion semantics. |
| C32 | B-star conspiracy search with evaluator uncertainty | approximate | C32 B-star conspiracy search with evalua | Aspiration and transposition storage, not B* uncertainty intervals. |
| C33 | Core plus tiny TD updates and shrinkage | implemented | C33 Core plus tiny TD updates and shrink | One bounded matchup-local weight. |
| C34 | Core plus small evaluation ensemble | approximate | C34 Core plus small evaluation ensemble | One evaluation function; no ensemble disagreement check. |
| C35 | Context-dependent policy selection with phase evaluation | approximate | C35 Context-dependent policy selection w | Fixed phase/feature switching; no per-move policy selector. |
| C36 | Opponent outcome model with finite-series utility | excluded |  | Needs unavailable series context. |
| C37 | Integrated efficient Core with Bayesian response and metareasoning | implemented | C37 Integrated efficient Core with Bayes |  |
