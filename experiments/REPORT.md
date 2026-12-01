# Chess Agent Strategy League Report

Generated: 2026-11-22T22:28:48-05:00

## Method

One canonical engine (`experiments/engine_core.py`) generated the standalone variants in `experiments/variants/`. League games used the official clock configuration: `GameConfig(initial_time=30.0, increment=0.3, choose_move_cap=5.0, initialize_cap=1.0, on_game_end_cap=0.5, max_plies=500)`.

## Freeze and coverage

- Catalogue entries: 79
- Included in the freeze: 70
- Implementation counts: 44 implemented, 26 approximate, 9 excluded
- Excluded: B9, B13, B16, B17, C22, C23, C27, C28, C36
- League rounds completed: 10
- Games completed: 700

## Standings

| Rank | Variant | Games | Points % | Faults | Mean move s |
| --- | --- | --- | --- | --- | --- |
| 1 | B1 Minimax negamax bounded backward indu | 20 | 100.0% | 0 | 0.6828 |
| 2 | B20 Iterative deepening anytime search | 20 | 85.0% | 0 | 0.8015 |
| 3 | B19 Alpha-beta pruning | 20 | 77.5% | 0 | 0.7834 |
| 4 | B6 Robust best response conservative exp | 20 | 70.0% | 0 | 0.5221 |
| 5 | B26 MTD f | 20 | 67.5% | 0 | 0.6106 |
| 6 | B27 Late move reductions | 20 | 62.5% | 0 | 0.5482 |
| 7 | C21 Core plus uncertainty-aware seeded t | 20 | 60.0% | 0 | 0.5081 |
| 8 | B28 Verified null-move pruning | 20 | 60.0% | 0 | 0.5348 |
| 9 | B24 Principal variation search NegaScout | 20 | 60.0% | 0 | 0.5737 |
| 10 | B18 Practical difficulty error-inducing | 20 | 57.5% | 0 | 0.6080 |
| 11 | B7 Minimax regret over opponent scenario | 20 | 55.0% | 0 | 0.5944 |
| 12 | B42 Temporal-difference small parameter | 20 | 55.0% | 0 | 0.6199 |
| 13 | C16 Core plus Bayesian types and bounded | 20 | 55.0% | 0 | 0.6541 |
| 14 | C20 Core plus opponent model mate search | 20 | 52.5% | 0 | 0.5227 |
| 15 | B39 Proof-number search | 20 | 52.5% | 0 | 0.5378 |
| 16 | B22 Transposition tables position hashin | 20 | 52.5% | 0 | 0.5651 |
| 17 | B41 Unbounded best-first minimax UBFM | 20 | 52.5% | 0 | 0.5425 |
| 18 | B2 Bayesian opponent-type modeling | 20 | 52.5% | 0 | 0.5888 |
| 19 | C4 Core plus SEE and guarded futility | 20 | 52.5% | 0 | 0.7333 |
| 20 | B31 Selective extensions | 20 | 52.5% | 0 | 0.5747 |

## Fault log

No agent faults were recorded.

## Selection

- Winner: B20 Iterative deepening anytime search via head_to_head (8 games)

## Limitations

- Self-play is a proxy for the hidden instructor and classmate field, not a prediction of official rank.
- The league used a 10-round cutoff; strength of schedule is not adjusted, so the ranking is a cutoff result, not a full round robin.
- Clock-aware stopping can make same-seed games differ; seeded replay is checked by the validator with its own tolerance.
- The local runner does not enforce or measure the 512 MiB limit; caches and matchup memory are bounded by design.
- Approximate catalogue mappings are labelled in `COVERAGE.md`; they are not claims that the full method was implemented.
