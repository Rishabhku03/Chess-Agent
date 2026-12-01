# Project efficiency improvements

Engineering improvements can help the chess agent complete more useful work within its resource limits, reduce forfeits, and make experiments easier to reproduce. They support the game-theoretic methods in [STRATEGIES.MD](STRATEGIES.MD). Official requirements and their sources are recorded in [CONSTRAINT.MD](../COMPETITION_CONTRACT.md).

These are recommendations. No agent changes or performance measurements were made during this review, and no speed or playing-strength improvement is established yet.

## Improvements and examples

| Improvement | How it works, with an example | Constraint or tradeoff |
|---|---|---|
| 1. Profile before optimizing | Measure where execution time goes. If evaluation takes most of the runtime, improving a rarely called setup function will have little effect. Profile locally, identify the expensive functions, then measure speed again with profiling disabled. | Standard-library tools are available. Profiling adds overhead, so its timings should not be treated as final benchmark results. |
| 2. Reduce temporary objects and string conversions | Keep moves as move objects during search and convert the selected move to UCI when returning it. Avoid repeatedly constructing strings, lists, and dictionaries inside frequently executed code. | Preserve deterministic ordering and tie-breaking where required. Changing move order can change search behavior even when the evaluation formula stays the same. |
| 3. Reuse board state during search | Apply a move, search its consequences, then undo it. This avoids reconstructing the board for every branch. Restore the board when search stops early or raises a timeout signal. | The supplied minimax example already uses this pattern. Every successful move application needs a matching undo, including during interruption. |
| 4. Remove duplicate calculations | Compute a position's terminal status once where possible and reuse the result. The teaching example repeats some game-ending checks between search and evaluation. | Preserve checkmate, stalemate, and draw semantics. Removing a repeated call must not remove information needed by another part of the search. |
| 5. Update simple calculations incrementally | If a capture removes a pawn, update the material total instead of recounting every piece. The evaluation formula can remain unchanged. Undo the calculation when undoing the move. | Promotions, en passant, castling-related positional terms, and interrupted search need careful handling. Compare incremental values with a full recalculation during development. |
| 6. Bound memory explicitly | Limit cache entries, retained search data, and opponent summaries. Measure the whole process because Python objects consume more memory than their stored numbers suggest. | Everything shares the 512 MiB limit. State must respect matchup boundaries, and fault-triggered restarts can clear it early. |
| 7. Return reliably before the deadline | Keep a legal fallback and stop computation early enough to serialize and deliver the response. Measure slow callbacks and worst cases as well as average move time. | A move decision has at most the smaller of five seconds and the remaining clock, including communication. A saved fallback cannot help if the callback never returns. Calibrate a safety margin from measurements. |
| 8. Keep diagnostics out of frequent code paths | Accumulate small counters locally instead of printing at every node. Disable detailed tracing in the submitted agent. For example, record a total node count instead of one log line per position. | Logging consumes time and memory, and the worker captures callback output. Diagnostic work also shares the callback budget. |
| 9. Preserve game history correctly | Maintain a synchronized board across callbacks when useful, check it against the supplied FEN, and recover safely if it differs. This can preserve repetition history that FEN alone lacks. | Handle fresh instances, custom starting positions, and per-game resets correctly. Do not reconstruct a custom game by replaying its moves from the standard initial position. Matchup summaries and per-game board history have different reset requirements. |
| 10. Build a focused regression suite | Check castling, en passant, underpromotion, repetition, both colors, low clocks, and interrupted search. For implementation-only changes, compare scores and selected moves at fixed search depth with controlled ordering and seeds. | Passing the supplied validator covers its tested cases. It does not establish correctness in every possible position. Investigate unexpected differences before accepting a speed improvement. |
| 11. Make experiments comparable | Compare versions on the same starting positions with colors reversed. Save source hashes, seeds, faults, timing, and results. Reserve some positions for final evaluation so repeated tuning does not fit every decision to the test set. | Matchup adaptation makes games within a series dependent. Preserve the intended memory lifecycle and account for that dependence when interpreting results. Random and Greedy practice results do not establish performance against hidden instructors or classmates. |
| 12. Use staged testing | Start with correctness checks, then short performance tests, then longer matches for promising versions. Change one implementation feature at a time so its effect can be identified. | This saves development time and makes results easier to explain. Keep the exact source used for each experiment and the exact final submitted file. |

## Findings in the starter code

The reviewed workspace contains [a template](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf) and [a shallow minimax teaching example](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf). There is no finished project agent in those files to profile yet.

The teaching example already applies and undoes moves during recursive search. It also converts moves to UCI strings when sorting them and repeats some game-ending checks between search and evaluation. These are candidates for measurement when building the project agent. Their presence alone does not establish that they are the main bottleneck.

Changing string-based sorting can change the order in which moves are searched. First separate the cost of representing a move from the choice of search order, then check whether the revised implementation preserves the intended behavior.

## Recommended order

1. Establish a correct baseline with reliable deadline handling and legal responses.
2. Measure runtime and memory on representative positions using the pinned Python 3.12.13 and `chess==1.11.2` environment.
3. Remove repeated work and unnecessary allocations, starting with the measured bottlenecks.
4. Verify that implementation changes preserve results at fixed depth under controlled conditions. Test special moves and interruption paths.
5. Run matches at the official clock settings to check whether the saved computation improves actual results without introducing faults.

For example, if an implementation change reduces processing time per node by 20%, the same computation budget could process approximately 25% more nodes: `1 / 0.8 = 1.25`. This is an illustration, not a measured result for this agent. It does not guarantee another full search depth or more wins.

## What to measure

| Measurement | What it helps establish |
|---|---|
| Time for a fixed search workload | Whether the implementation performs equivalent work faster. Control positions, depth, ordering, and seeds. |
| Nodes processed and evaluation calls | Whether a timing change comes from faster execution or a different amount of search work. Node definitions must stay consistent. |
| Callback duration, including slow cases | Whether the agent can return before the deadline with room for communication. Use the supplied worker path for end-to-end measurements. |
| Peak process memory and allocation growth | Whether caches and retained state stay within the resource limit over long games and complete matchups. |
| Faults, illegal responses, and interrupted-search recovery | Whether an optimization damages reliability. |
| Paired match points at official time controls | Whether the implementation improvement helps playing performance under the actual budget. Report uncertainty and the tested opponent population. |
| Source hash, configuration, positions, and seeds | Whether a result can be traced to an exact version and reproduced. |

Use profiling to locate expensive code and unprofiled runs to compare execution speed. Python's documentation distinguishes [profiling](https://docs.python.org/3.12/library/profile.html) from [timing benchmarks](https://docs.python.org/3.12/library/timeit.html). For local memory diagnosis, [`tracemalloc`](https://docs.python.org/3.12/library/tracemalloc.html) tracks Python allocations; it does not replace measuring total process memory. The permitted chess library documents [board updates, undo operations, and repetition handling](https://python-chess.readthedocs.io/en/v1.11.2/core.html).

## Compliance and project value

All improvements must fit the same single-file submission, approved dependencies, callback limits, and memory lifecycle. The agent remains limited to one vCPU and 512 MiB, with no GPU, network access, additional processes, threads, or background thinking. Profiling tools and experiment records used during local development must not become extra runtime dependencies or prohibited data files in the submission. Keep the supplied API unchanged.

Tournament performance contributes 10% of the project grade. Correctness, methodology, analysis, and reporting contribute the remaining 90%. Keep a record of which engineering changes helped, failed, or introduced errors, and use controlled comparisons to explain the results. Engineering efficiency supports the selected game-theoretic strategy; the project's game-theoretic question and analysis still need to be developed and evaluated.
