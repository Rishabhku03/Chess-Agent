# Evaluation evidence

The November 23, 2026 comparison uses 180 earlier original-agent records and 180 improved-agent games against 43 local strategy variants. The original baseline was reused at the student's request. The schedule selects 18 opponents that previously beat the original and 25 disjoint seeded additions (13 Part C hybrids, 12 Part B entries; selection seed 20261123).

The original earned 153.5/180 points (145 wins, 17 draws, 18 losses). The improved policy won all 180 games. Neither agent incurred a fault. B1 and C1 have eight games per version; each of the other 41 opponents has four. These are local substitutes, with shared engine code and sometimes identical configurations, not the hidden instructor agents or actual classmates.

`results/baseline.jsonl` contains the reused baseline; `retained.jsonl` contains the complete eight-game candidate B1 series; `lane-0.jsonl` and `lane-1.jsonl` contain the remaining 172 candidate games. An interrupted C1 series was discarded and replayed in full. There are 360 distinct game records and matching games in the single `results/games.pgn` file. `manifest.json` records frozen sources, positions, schedule, colors and seeds. Paths in published JSON and text evidence are normalized for portability; source hashes and game data are preserved. Logs describe historical checks, not newly rerun matches.

The original Windows evaluation used two physical CPU cores, one logical CPU per lane, with both workers sharing the lane core, and 512 MiB worker-tree commit limits. Its host-specific orchestration and process snapshots are not included. The public course runner can run new matches; `python -m evaluation.audit` rechecks the archived data without replaying agent computations or starting a tournament.

Limitations: baseline and candidate were measured in separate runs; wall-clock stopping depends on host load. The Windows harness approximates the resource budget but not the complete official sandbox. The selected population includes known failures, correlated variants and approximate catalogue methods. The package comparison does not isolate each improvement's contribution. No official rank, grade, equilibrium or general dominance claim follows from these scores.

Earlier strategy-league summaries are preserved inside `evidence.zip`; the readable historical report remains at `experiments/REPORT.md`. They concern the original agent and a different schedule. Their full league game logs are retained locally, not included here. `earlier_baseline_scores.csv` summarizes the independent 292-game baseline run. The Word explanation contains historical local paths; use this repository's layout for the published artifacts.

The catalogue freeze uses portable variant paths. Its original local spec path is retained as `historical_spec`; `spec` now points to the published competition-contract summary. The full historical league implementation spec remains local.

## Evidence archive and restoring opponents

`evidence.zip` holds the 70 exact frozen opponent files, four historical league-summary JSON files and three historical text logs. It replaces generated-file clutter without discarding evidence. The final raw records, score tables, JSON validation evidence and combined PGN remain directly readable in `results/`.

The archive audit verifies all 70 frozen hashes without extraction. Before running historical league tools or the original project tests, restore the opponents from the repository root:

```sh
uv run python -m evaluation.restore_variants
```

The restore helper writes only the 70 manifest-listed opponent files, checks their hashes before writing and refuses to overwrite different existing content. Restored variants and new local experiment results are ignored by Git. The final agent and its focused tests do not need these generated files. Starter teaching examples and duplicate setup instructions were omitted; the main README covers setup and links to course materials.

## Privacy of the public copy

The public agent filename and its identifiers in archived records use a neutral placeholder. Word author metadata was removed. These changes affect labels and document metadata, not the agent source bytes, moves, scores, seeds or opaque game IDs. Historical logs are anonymized copies. The original course submission and full local evidence are preserved separately.
