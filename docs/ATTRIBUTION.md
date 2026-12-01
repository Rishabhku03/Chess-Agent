# Sources and attribution

The chess policy and experiment extensions were developed for ECE-GY 6263 Game Theory, Fall 2026. OpenAI Codex assisted with implementation, diagnostics, experiments and documentation. The fixed evaluation tables were retained from the project's preexisting engine; their source comment describes them as hand-designed. That comment alone does not independently establish their original provenance.

The `chess_tournament_api/`, `chess_student_app/`, `public_agents/`, launchers and pinned dependency configuration are course-supplied Starter v1.1 components, retained to make local testing possible. They are separate from the student agent. No new license is asserted over course materials or third-party dependencies.

Course sources:

- [Competition site](https://jiahe-zhang-t.github.io/chess-tournament/index.html)
- [Student Guide](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf)
- [Public rules](https://jiahe-zhang-t.github.io/chess-tournament/materials/rules.pdf)
- [Project description](https://jiahe-zhang-t.github.io/chess-tournament/materials/project.pdf)

The course clarification permits designed evaluation functions, piece-square tables and search/time tuning, while prohibiting offline-trained evaluation or move-selection weights, including weights embedded in source. The final policy has no active TD or portfolio learning and loads no model, book or external engine. Matchup state belongs to a fresh agent instance per opponent series.
