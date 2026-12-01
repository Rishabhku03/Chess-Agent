# B20 versus all frozen variants

Generated: 2026-11-23T10:45:01-05:00

Two official-clock games per opponent: B20 as White, then B20 as Black.

- Opponents: 70
- Games: 140
- B20 game record: 68 wins, 0 losses, 72 draws
- B20 pairing record: 50 won, 20 drew, 0 lost
- Excluding the B20 self-match: 103.0/138 points (74.6%)

| ID | Strategy | B20 as White | B20 as Black | Points | Pairing |
| --- | --- | --- | --- | --- | --- |
| B1 | Minimax negamax bounded backward induction | Win | Win | 2.0 | Won |
| B2 | Bayesian opponent-type modeling | Draw | Win | 1.5 | Won |
| B3 | Expectimax expected utility | Draw | Win | 1.5 | Won |
| B4 | M-star opponent-model search | Draw | Draw | 1.0 | Drew |
| B5 | Quantal response bounded-rational reply | Draw | Draw | 1.0 | Drew |
| B6 | Robust best response conservative exploitation | Draw | Draw | 1.0 | Drew |
| B7 | Minimax regret over opponent scenarios | Win | Draw | 1.5 | Won |
| B8 | Seeded mixed strategies | Win | Win | 2.0 | Won |
| B10 | Fictitious play empirical frequencies | Draw | Win | 1.5 | Won |
| B11 | EXP3 adversarial bandit policy selection | Draw | Win | 1.5 | Won |
| B12 | Thompson sampling posterior policy selection | Win | Win | 2.0 | Won |
| B14 | Rational metareasoning value of computation | Draw | Draw | 1.0 | Drew |
| B15 | Information-seeking play | Win | Draw | 1.5 | Won |
| B18 | Practical difficulty error-inducing play | Draw | Win | 1.5 | Won |
| B19 | Alpha-beta pruning | Draw | Draw | 1.0 | Drew |
| B20 | Iterative deepening anytime search | Draw | Draw | 1.0 | Drew |
| B21 | Quiescence search | Draw | Win | 1.5 | Won |
| B22 | Transposition tables position hashing | Win | Win | 2.0 | Won |
| B23 | Move ordering killer and history heuristics | Draw | Win | 1.5 | Won |
| B24 | Principal variation search NegaScout | Draw | Win | 1.5 | Won |
| B25 | Aspiration windows | Win | Draw | 1.5 | Won |
| B26 | MTD(f) | Draw | Draw | 1.0 | Drew |
| B27 | Late move reductions | Win | Win | 2.0 | Won |
| B28 | Verified null-move pruning | Draw | Draw | 1.0 | Drew |
| B29 | Futility pruning razoring | Draw | Draw | 1.0 | Drew |
| B30 | Static exchange evaluation | Draw | Draw | 1.0 | Drew |
| B31 | Selective extensions | Draw | Draw | 1.0 | Drew |
| B32 | Phase-aware tapered evaluation | Win | Draw | 1.5 | Won |
| B33 | Incremental evaluation and reusable caches | Draw | Win | 1.5 | Won |
| B34 | Endgame-specific rules and exact subproblems | Win | Draw | 1.5 | Won |
| B35 | Draw-aware and history-aware utility | Win | Win | 2.0 | Won |
| B36 | Deadline-aware time management and legal fallback | Draw | Win | 1.5 | Won |
| B37 | Monte Carlo tree search UCT rollouts | Draw | Draw | 1.0 | Drew |
| B38 | MCTS with implicit minimax backups | Win | Draw | 1.5 | Won |
| B39 | Proof-number search | Draw | Win | 1.5 | Won |
| B40 | Best-first uncertainty search B-star | Draw | Draw | 1.0 | Drew |
| B41 | Unbounded best-first minimax UBFM | Draw | Win | 1.5 | Won |
| B42 | Temporal-difference small parameter adaptation | Draw | Win | 1.5 | Won |
| C1 | Core minimax alpha-beta deepening quiescence cache ordering | Win | Win | 2.0 | Won |
| C2 | Core plus PVS and aspiration windows | Draw | Win | 1.5 | Won |
| C3 | Core plus MTD(f) and transposition bounds | Draw | Draw | 1.0 | Drew |
| C4 | Core plus SEE and guarded futility | Draw | Draw | 1.0 | Drew |
| C5 | Core plus late move reductions and extensions | Win | Win | 2.0 | Won |
| C6 | Core plus verified null-move pruning and endgame guards | Win | Win | 2.0 | Won |
| C7 | Core plus tapered evaluation incremental updates and pawn cache | Win | Win | 2.0 | Won |
| C8 | Core plus mate proof search and endgame objectives | Draw | Win | 1.5 | Won |
| C9 | Core plus draw history and progress-aware endgames | Draw | Win | 1.5 | Won |
| C10 | Core plus Bayesian types expected utility and allowance | Draw | Win | 1.5 | Won |
| C11 | Design 10 plus quantal reply probabilities | Win | Win | 2.0 | Won |
| C12 | Core plus shallow M-star models | Win | Win | 2.0 | Won |
| C13 | Core plus opponent scenarios and minimax regret | Draw | Win | 1.5 | Won |
| C14 | Bayesian prediction with ambiguity-aware response | Draw | Win | 1.5 | Won |
| C15 | Core plus posterior sampling and candidate restriction | Draw | Draw | 1.0 | Drew |
| C16 | Core plus Bayesian types and bounded information seeking | Win | Draw | 1.5 | Won |
| C17 | Core plus opponent model and defensive-difficulty preference | Win | Draw | 1.5 | Won |
| C18 | Core plus clock-aware opponent model | Win | Win | 2.0 | Won |
| C19 | Iterative deepening with decision stability and adaptive time | Draw | Win | 1.5 | Won |
| C20 | Core plus opponent model mate search and computation selector | Win | Draw | 1.5 | Won |
| C21 | Core plus uncertainty-aware seeded tie-breaking | Draw | Draw | 1.0 | Drew |
| C24 | Small policy portfolio with EXP3 | Draw | Win | 1.5 | Won |
| C25 | Portfolio with Thompson sampling | Win | Win | 2.0 | Won |
| C26 | Portfolio with smoothed fictitious play | Draw | Draw | 1.0 | Drew |
| C29 | MCTS with heuristic evaluation and implicit minimax | Win | Win | 2.0 | Won |
| C30 | MCTS with tactical verification and solved outcomes | Win | Win | 2.0 | Won |
| C31 | UBFM descent with completion | Draw | Draw | 1.0 | Drew |
| C32 | B-star conspiracy search with evaluator uncertainty | Draw | Draw | 1.0 | Drew |
| C33 | Core plus tiny TD updates and shrinkage | Draw | Win | 1.5 | Won |
| C34 | Core plus small evaluation ensemble | Draw | Win | 1.5 | Won |
| C35 | Context-dependent policy selection with phase evaluation | Win | Win | 2.0 | Won |
| C37 | Integrated efficient Core with Bayesian response and metareasoning | Win | Win | 2.0 | Won |
