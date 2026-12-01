# Competition contract

This summary covers the supplied course contract used to develop the final agent. The [official competition materials](https://jiahe-zhang-t.github.io/chess-tournament/index.html) remain authoritative.

- Submit one NetID-named Python file, no larger than 1 MiB, with one no-argument subclass of the supplied ChessAgent and a valid public nickname.
- Use CPython 3.12.13, the supplied API, Python's standard library and `chess==1.11.2`. Return a legal UCI move as a plain string.
- Resource limits are one vCPU and 512 MiB. Each side starts with 30 seconds and receives 0.3 seconds after a legal move. A decision must finish within five seconds or the remaining clock, whichever is smaller. Initialization is limited to one second; the end-game callback to half a second.
- The agent runs only during callbacks. No network, GPU, external chess engine, additional runtime data file, background thread or child process is allowed.
- Designed evaluation functions and piece-square tables, search/time parameter tuning and learning during a matchup are allowed. Offline-trained evaluation or move-selection weights, including weights fitted to Stockfish evaluations or other data, are prohibited even if embedded in Python source. Pretrained models belong only in separately permitted project/exhibition work.
- State may persist within a matchup. A fresh instance is required before a different opponent series or later-stage rematch. Search state in the final policy resets each game; TD and portfolio learning are disabled.
- Standard endings apply; the controller automatically claims threefold and fifty-move draws and caps games at 500 half-moves. Wins, draws and losses earn 1, 0.5 and 0 points. Agent faults can forfeit games.

Official evaluation uses four hidden instructor agents (two Standard, two Advanced) and other valid student submissions. The repository's generated local variants are substitutes for development, and local scores do not establish an official rank. The final report and presentation are separate course deliverables.

See [sources and attribution](ATTRIBUTION.md) for links to the guide, rules and project description. The no-model-weights clarification above was supplied by the student during the final compliance review.
