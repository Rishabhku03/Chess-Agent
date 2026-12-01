# Chess Agent: iterative deepening under a clock

A Python chess agent for ECE-GY 6263 Game Theory, Fall 2026. The selected policy, **KiKu**, uses iterative deepening and alpha-beta negamax to choose moves under a fixed computation budget. This repository includes the final agent, its earlier baseline, regression tests, a local testing app and experiment evidence.

## Agent design

- Establish an evaluated legal fallback before starting expensive search.
- Screen root moves for immediate mating replies within a bounded time slice.
- Search increasing depths with alpha-beta negamax, quiescence, transposition caching and move ordering; retain the last completed result when time runs out.
- Verify observed board history and include repetition context and the halfmove clock in cache keys; normalize cached mate distances.
- Evaluate material, fixed piece-square terms, pawn structure and king safety. The active configuration uses no learned opponent model or pretrained weights.

The depth ceiling is six, the normal internal move budget is at most 0.9 seconds, and the cache holds up to 30,000 entries. Search is approximate: it does not solve chess or establish a Nash equilibrium. The game-theoretic focus is bounded rationality and adversarial decision making under a deadline.

## Local results

The completed comparison used 43 local strategy variants and the same openings, colors and seeds for both versions. The original results were reused from an earlier run; only the improved agent was run for the final comparison.

| Version | Games | Wins | Draws | Losses | Points | Agent faults |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original baseline | 180 | 145 | 17 | 18 | 153.5 / 180 (85.28%) | 0 |
| Improved agent | 180 | 180 | 0 | 0 | 180 / 180 (100%) | 0 |

These are local experimental results, not official competition results or a class ranking. Opponents share a common engine, some configurations are duplicated, and some catalogue methods are approximations. The sample includes 18 opponents selected because they previously beat the baseline. Separate run timing and host load remain limitations. This evaluates the combined improvement package, not a single-feature ablation. See [evaluation details](evaluation/README.md) and [per-opponent scores](evaluation/results/scores.csv).

## Setup and use

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run from the repository root. The project pins CPython 3.12.13 and `chess==1.11.2`.

```sh
uv sync --frozen
uv run python -m chess_student_app.cli validate submission/agent001.py
uv run python -m chess_student_app.cli match --agent submission/agent001.py --opponent greedy --games 4
```

To open the supplied local test app:

```sh
uv run python -m chess_student_app
```

Select `submission/agent001.py` when adding the agent. The app runs locally; it does not upload anything to the course.

## Tests and archived-data audit

```sh
uv run python -m unittest discover -s tests -v
uv run python -m evaluation.restore_variants
uv run python -m unittest discover -s experiments/tests -t . -v
uv run python -m evaluation.audit
```

The focused suite contains nine regressions for the final policy. The original project suite contains 74 tests for the engine, catalogue, league and packaging. The audit checks the published source hashes, archived schedule, legal moves, terminal results, scores and PGNs. The 70 frozen opponent files and historical text logs are preserved in `evaluation/evidence.zip`. The restore command checks their hashes before writing local, Git-ignored copies for the experiment suite. The data audit reads directly from the archive; extraction is unnecessary for auditing or running the final agent.

## Repository layout

| Path | Purpose |
| --- | --- |
| `submission/agent001.py` | Exact selected single-file agent |
| `submission/Chess_agent_explaination.docx` | Eight-page implementation and game-theory explanation |
| `tests/` | Final-agent regressions and tactical fixtures |
| `evaluation/` | Baseline, matched records, combined PGN, scores, audit and evidence archive |
| `experiments/` | Original engine, catalogue, variant generator, league tools, tests and freeze manifest |
| `chess_tournament_api/`, `chess_student_app/`, `public_agents/` | Supplied course interface, local runner and practice opponents |
| `docs/research/` | Earlier design research and engineering recommendations; not current measured rankings |

All 360 games are consolidated in `evaluation/results/games.pgn`. Historical league summaries and the 70 frozen variants are preserved in `evaluation/evidence.zip`.

The generator produces the earlier catalogue variants. It does not regenerate the final improved agent. Keep `submission/agent001.py` unchanged when reproducing its results.

## Competition contract and source identity

The course contract is one NetID-named Python file, at most 1 MiB, using the supplied API, standard library and permitted chess package. Each agent has one vCPU, 512 MiB, a 30-second initial clock plus 0.3 seconds per accepted move, and at most five seconds or its remaining clock per decision. The submitted policy starts no threads/processes, loads no external data or pretrained models, and performs no network access. The local controller starts workers for testing; those development processes are separate from the agent.

Selected file: 52,224 bytes; SHA-256:

```text
8a1a4b859dcf8c357026d30b35540bb1bc317d19ae19fa24ecf4c60ac4184dda
```

The public filename uses a neutral identifier for privacy; the Python source bytes match the selected policy. Personal identifiers in archived records and the companion document have been replaced consistently, and Word author metadata was removed. This repository does not establish which file was uploaded to Gradescope. For a course submission, use the assigned NetID as the filename. The course agent upload accepts only the Python file; the Word explanation is supporting material and does not replace the required report or presentation.

See [sources and attribution](docs/ATTRIBUTION.md) for the course links, starter components and development assistance. Official competition results have not been added to this repository.
