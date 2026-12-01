# Chess strategy catalogue

This catalogue contains the methods suggested in the course documents, all 42 entries from the first research catalogue, and all 37 hybrid designs. It preserves the detailed explanations, examples, source citations, implementation cautions, and methodological notes from the earlier research.

Use [CONSTRAINT.MD](../COMPETITION_CONTRACT.md) for the complete rules, API, deadlines, and grading. The course documents are linked below; earlier working research drafts are retained locally and are not included in this repository.

The course list is nonexclusive. Several original suggestions also appear in the 42-entry catalogue; they are indexed separately for traceability, not counted as additional discoveries. Hybrid names describe proposed compositions. There are infinitely many parameter variations, so the catalogue covers meaningful families and provides composition rules rather than claiming every possible combination.

These are design recommendations, not measured playing-strength rankings. No agent implementation or strength experiment was performed during the research or this consolidation. Experimental, development-only, and information-conditional designs remain labeled accordingly.

## Contents

- [Part A: methods suggested by the course documents](#part-a-methods-suggested-by-the-course-documents)
- [Part B: 42 strategies and components](#part-b-42-strategies-and-components)
- [Part C: 37 hybrid designs](#part-c-37-hybrid-designs)
- [Part D: methodological notes](#part-d-methodological-notes)

## Part A: methods suggested by the course documents

The [Project Description, section 2](https://jiahe-zhang-t.github.io/chess-tournament/materials/project.pdf), names nine method families. The [Student Guide, section 9](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf), also explicitly suggests transposition tables and gives concrete evaluation features and experiments. Each course suggestion is explained here and retained in the detailed catalogue.

| Course method | How it works and example | Detailed entry in Part B |
|---|---|---|
| Minimax or negamax | Search possible continuations while assuming the opponent chooses the strongest reply. If A can leave you +3 or -2 and B can leave you +1 or 0, minimax prefers B because its worst case is better. Negamax expresses the same zero-sum reasoning with sign changes. | 1 |
| Alpha-beta pruning | Skip branches that cannot change the minimax choice. Once one move guarantees +1, another move allowing an opponent reply of 0 can be rejected without examining every remaining reply. | 19 |
| Positional evaluation | Estimate an unfinished position using material plus features such as mobility, king safety, pawn structure, center control, and piece-square terms. Two equally material positions can differ because one king is exposed or one knight has no useful squares. Compare material-only and richer evaluations. | 32-34; evaluation terms also support Core throughout Part C |
| Move ordering | Search likely good moves first so alpha-beta finds useful cutoffs early. A cached best move or favorable capture can disprove a branch before many quiet alternatives are explored. | 23 |
| Iterative deepening | Finish shallow searches before deeper ones and preserve the best completed answer. If depth four times out, return the completed depth-three move. | 20 |
| Quiescence search | Continue tactically unstable lines at the usual depth limit. A captured pawn is not a real gain if the capturing rook is lost immediately afterward. Search legal evasions when in check. | 21 |
| Seeded randomized policies | Break ties or mix credible policies using only supplied seeds. Two similarly valued sound plans can alternate reproducibly instead of always exposing one continuation. | 8 |
| Time management | Allocate computation from the remaining clock, increment, and decision cap. Use less time for forced moves and more for tactically sharp choices, always retaining a timely legal response. | 14, 36 |
| Bounded opponent modeling and matchup adaptation | Record compact evidence about the current anonymous opponent and adjust decisions within the same series. Repeated material-focused choices can increase belief in a greedy-type model. Reset the memory when the matchup ends. | 2-6, 18 |
| Transposition tables | Cache positions reached through different move orders, with depth, bound type, value, and best move. Respect memory limits and history-sensitive draw contexts. | 22 |

The Student Guide also recommends a guaranteed legal fallback and controlled comparisons: ordering on/off, fixed depth versus iterative deepening, material-only versus positional evaluation, quiescence on/off, deterministic versus seeded tie-breaking, and adaptation on/off. Report reliability as well as strength. These are experiment and implementation recommendations, not extra permitted-resource allowances.

## Part B: 42 strategies and components

The individual entries retain their original numbers within this part. The suggested main research direction is a fast minimax agent with confidence-limited Bayesian exploitation; metareasoning and restricted policy mixtures are alternatives worth testing.

### Terms needed to understand the strategies

A strategy is the rule the agent uses to choose moves throughout a game. A search algorithm is one way to calculate those choices. An evaluation function estimates how favorable an unfinished position is. A move ordering rule decides which candidate to investigate first. These components can belong to the same agent.

A chess position has perfect information: the board is visible to both players. Uncertainty about how an opponent chooses moves is still possible. A Bayesian opponent model represents that uncertainty; it does not imply hidden pieces or random chess rules.

For normal completed games, the two players' points sum to one. Subtracting 0.5 from each player's score gives a zero-sum representation. The rules' exceptional case where both agents fail initialization awards both zero; reliability therefore needs separate measurement.

In a finite perfect-information game, backward induction can produce a pure-strategy subgame-perfect equilibrium. Here the move cap makes the game finite. Full chess search remains intractable, so a depth-limited minimax calculation provides a heuristic approximation, not a solved chess equilibrium. Randomization can help against bounded opponents even though it is not necessary for the full game's equilibrium existence. [MIT lecture on backward induction](https://ocw.mit.edu/courses/14-12-economic-applications-of-game-theory-fall-2025/191_SJ-IBUD14IRB1WLfMiDRj7zV-OYv9_transcript.pdf).

The numerical positions and payoff tables below are teaching examples constructed for this report. They are not measured chess outcomes. A positive evaluation means favorable to our agent. A centipawn is one hundredth of a pawn in the evaluator's units. A score of +100 means roughly one pawn only if the implementation uses that convention; it is not a win probability. The root is the current position where the agent must choose. A leaf is a future position where search stops. One ply is one player's move. An ablation compares the same agent with one component removed or changed.

### Game theory strategies and decision rules

"Practical" means the method can be implemented within the stated resources, not that it is guaranteed to improve results. "Experimental" means its benefit is less certain or its implementation cost is substantial. Offline methods apply during development, with only permitted, compact logic deployed in the final file.

| # | Strategy | What it means and how it works, with a simple example | Fit for this project |
|---|---|---|---|
| 1 | Minimax / negamax; bounded backward induction | Assume the opponent chooses the reply that hurts you most. Work backward from evaluated future positions. If move A allows results +3 or -2, its worst reply gives -2. If B allows +1 or 0, its worst reply gives 0, so choose B. Negamax expresses the same zero-sum reasoning with one routine and sign changes. A finite search cannot see every future tactic. [Backward induction lecture](https://oyc.yale.edu/economics/econ-159/lecture-15). | Practical foundation, explicitly suggested. A valid game theory topic by itself when paired with a question about computation limits or exploitability. |
| 2 | Bayesian opponent-type modeling | Maintain probabilities for a few possible opponent behaviors. Start unsure whether the opponent is material-focused or tactically careful. A tempting capture is much more likely under the first type; observing it raises that type's probability. Repeated observations update the model. Use a few hand-defined types and cheap likelihoods rather than trying to identify the hidden agent. This applies Bayesian exploitation ideas to chess; the cited study concerns imperfect-information games. [Ganzfried and Sun](https://arxiv.org/abs/1603.03491). | Practical extension of suggested opponent modeling. Strong main research topic. Keep uncertainty because the same behavior may have several explanations. |
| 3 | Expectimax / expected utility against a modeled opponent | Replace the worst-reply assumption at modeled opponent nodes with a probability-weighted average. Suppose A gives +2 after a mistake and -1 after the correct defense. If the mistake probability is 80%, its modeled value is `0.8*2 + 0.2*(-1) = 1.4`. A guaranteed +0.5 would be less attractive under that model. The probabilities represent opponent choices, not chance events on the board. This is the report's direct application of [Bayesian opponent exploitation](https://arxiv.org/abs/1603.03491). | Practical at selected root replies. Dangerous if applied throughout the tree using an inaccurate model. |
| 4 | M* search / opponent-model search | Model how the opponent evaluates and searches, then predict its chosen reply. For example, your deeper search may see that an apparent free rook is poisoned, while a shallow material evaluator takes it. M* incorporates models recursively, including what the opponent believes about you. Its general pruning behavior differs from ordinary minimax; running many nested models can be expensive. [Carmel and Markovitch](https://csaws.cs.technion.ac.il/~shaulm/papers/pdf/Carmel-Markovitch-aaai1996.pdf). | Experimental beyond basic opponent modeling. One shallow model at selected nodes is more plausible than recursive models of models. |
| 5 | Quantal response / bounded-rational reply model | Assign greater probability to better moves without assuming the opponent always finds the best. A common choice is `P(reply) proportional to exp(lambda * opponent_value)`. With small `lambda`, mistakes are common; large `lambda` approaches best-response behavior. If two replies are almost equal, both retain substantial probability. A softmax reply predictor is not itself a quantal-response equilibrium; the equilibrium requires mutual consistency. [McKelvey and Palfrey](https://econweb.ucsd.edu/~jandreoni/Econ264/papers/McKelvey%20Palfrey%20GEB%201995.pdf). | Practical way to define model likelihoods. Avoid overconfident precision estimates from a handful of moves. |
| 6 | Robust best response / conservative exploitation | Balance taking advantage of a predicted weakness against what happens if the prediction is wrong. Search normally, keep moves whose estimated worst-case scores are close to the best, then let the opponent model choose within that set. If A scores +40 and B +35, B may be worth considering for its practical chances; a move scoring -300 should not enter merely because a model predicts a blunder. This is a heuristic adaptation, not the restricted Nash response algorithm. [Computing Robust Counter-Strategies](https://proceedings.neurips.cc/paper/2007/file/6e7b33fdea3adc80ebd648fffb665bb8-Paper.pdf). | Recommended combination. The score allowance limits estimated loss only; it does not prove safety or bound true exploitability. |
| 7 | Minimax regret over opponent scenarios | Ask how much you would regret a choice after learning which opponent type you faced. For each type, subtract your choice's payoff from the best available payoff against that type. Choose the smallest worst regret. A may be strongest against a greedy opponent while B is strongest against a careful one; a third move can be a good compromise. Unlike minimax payoff, the comparison uses a different best alternative in each scenario. [Halpern and Leung](https://www.cs.cornell.edu/info/people/halpern/papers/dmwer.pdf). | Practical for a tiny root or policy table. Useful alternative when precise type probabilities are untrustworthy. |
| 8 | Seeded mixed strategies | Randomly choose among a restricted set of credible moves or complete policies. If two opening plans perform similarly, using each sometimes can stop an adaptive opponent from relying on one continuation. Only randomize when the estimated strength cost is acceptable. A mixed strategy over complete game policies and independent random move choices are different constructions. [PSRO's use of policy mixtures](https://arxiv.org/abs/1711.00832). | Explicitly suggested in basic form. Derive all randomness from supplied seeds; randomization does not repair a bad move. |
| 9 | Restricted Nash strategy portfolio | Test several complete policies against a development opponent population. Treat their measured scores as a small matrix game and find a mixture that maximizes the worst expected score over represented opponents. If attack beats passive play, passive play beats tactical overextension, and tactical play beats attack, a mixture can avoid one consistent weakness. It is an equilibrium of the restricted estimated matrix, not of full chess. [Empirical game-theoretic analysis](https://arxiv.org/abs/2403.04018). | Strong game theory alternative. Build the matrix offline; deploy a small mixture inside one agent. Evidence quality matters more than matrix size. |
| 10 | Fictitious play / response to empirical frequencies | Keep counts of opponent policy categories, then respond to their smoothed frequency distribution. If a recurring choice has been aggressive three times and cautious once, start from an estimate near 75% aggressive, tempered by a prior. Chess positions differ, so count comparable situations rather than treating all captures as the same action. This is a small behavioral adaptation of the repeated-game idea. [Fudenberg and Levine](https://www.sciencedirect.com/science/article/pii/0165188994008194). | Cheap experimental baseline. Four-game evidence is sparse; convergence results do not establish rapid chess improvement. |
| 11 | EXP3 / adversarial bandit policy selection | Give each complete policy a weight. Randomly select one for a game, observe its result, and update its weight using the score and selection probability. Exploration prevents an initially unlucky policy from being abandoned forever. You observe only the played policy's result, which is why simply updating every policy would be unjustified. [Auer and colleagues](https://homepages.math.uic.edu/~lreyzin/papers/auer02.pdf). | Cheap but experimental. Four to eight games is a very short learning horizon; exploration can waste most of a series. Choose per game for a clean baseline. |
| 12 | Thompson sampling / posterior policy selection | Keep uncertain estimates of each policy's payoff, sample a plausible payoff for each, and play the policy with the highest sample. A less-tested policy sometimes wins the sample because its uncertainty is larger. Results gradually narrow those estimates. Draws must be handled with an appropriate bounded-reward or win/draw/loss model; they are not literal Bernoulli successes. [Russo and colleagues](https://arxiv.org/html/1707.02038). | Small experimental portfolio selector. Requires useful priors and comparable contexts; adapting opponents weaken a stationary-payoff assumption. |
| 13 | Risk-sensitive and series-aware utility | Choose according to what the result accomplishes. A draw and a risky line with 50% win and 50% loss both earn 0.5 expected points. If a known final-game draw clinches a series, the draw can be preferable; if only a win suffices, the risky line can be preferable. A small dynamic program can compare continuation outcomes. [Chess-match DP examples](https://www1.se.cuhk.edu.hk/~seem3470/Handouts/3-more-examples-DP-alg). | Strong topic, conditional implementation. The API lacks stage, scheduled series length, and rank/tie advantage. Use only established context; do not infer it from game index alone. |
| 14 | Rational metareasoning / value of computation | Treat another search step as a decision with a cost. Spend more time when two candidates are close and another iteration may change the choice. Stop earlier when the same move remains clearly best and the extra time is more useful later. For example, saving 0.2 seconds in a forced position may allow a necessary tactical check ten moves later. [Russell and Wefald](https://ijcai.org/proceedings/1989/53). | Recommended secondary topic. A cheap stability-based controller is plausible; an exact optimal computation controller is not established here. |
| 15 | Information-seeking play / exploration versus exploitation | Among similarly credible moves, sometimes prefer one that reveals how the opponent responds. A forcing exchange decision may distinguish a material-focused policy from a positional one and improve later predictions. The information has value only if it can change a future decision before memory resets. A probe on the final move has little future learning value. This is a proposed chess application of the information-gathering tradeoff in [Thompson sampling](https://arxiv.org/html/1707.02038). | Experimental. Probe only within a tactical score allowance. Do not sacrifice substantial game value for vague information. |
| 16 | Double oracle / PSRO and evolutionary population development | Start with a small population of your own policies, find its weaknesses, add a new counter-policy, and repeat. For example, a king-attack policy may expose a defensive version's weakness; a stronger defensive version then changes the best mixture. PSRO formalizes policy-population response learning. Evolutionary methods offer another way to vary and select parameters. [Lanctot and colleagues](https://proceedings.neurips.cc/paper_files/paper/2017/file/3323fe11e9595c09af38fe67567a9394-Paper.pdf). | Useful offline research; a full online training loop is unsuitable. Only authorized constants and logic belong in the final file. |
| 17 | Dominance and nontransitivity analysis | Compare whole payoff profiles. If A scores no worse than B against every tested opponent and better against some, B is empirically weakly dominated by A. A beats B, B beats C, and C beats A is a nontransitive cycle, so a single ranking hides strategic weaknesses. Remove a dominated portfolio member only after allowing for measurement uncertainty. [EGTA survey](https://arxiv.org/abs/2403.04018). | Excellent analysis for the report and offline policy selection. Empirical dominance does not establish dominance against untested opponents. |
| 18 | Practical difficulty / error-inducing play | Seek moves that make a bounded opponent's task difficult. Two moves may have similar worst-case values, but one leaves ten satisfactory defenses and the other leaves only one. The latter is attractive when your model predicts the opponent will miss that defense. Count or estimate plausible responses rather than treating visual complexity as strength. This is a proposed application of [opponent-model search](https://csaws.cs.technion.ac.il/~shaulm/papers/pdf/Carmel-Markovitch-aaai1996.pdf). | Practical as a small secondary preference. A trap that loses to an obvious reply remains a bad candidate. Its value depends on the opponent. |

### Search, evaluation, and reliability components

These components make a strategy computationally usable. Several already appear in the Student Guide; others extend its examples. They provide good ablations, but a transposition table or a faster evaluator needs an explicit game-theoretic research question to carry the project's analysis.

| # | Component | What it means and how it works, with a simple example | Fit and main caution |
|---|---|---|---|
| 19 | Alpha-beta pruning | Compute the same result as full minimax on the same finite search tree while skipping branches that cannot change the decision. If an earlier move guarantees +1 and a new move lets the opponent force 0, you need not inspect its other replies to reject it. Good move order reveals these cutoffs sooner. [Student Guide, section 9](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf). | Essential, explicitly suggested. Correct alpha-beta pruning is exact for its searched tree; selective heuristics below may change that tree. |
| 20 | Iterative deepening / anytime search | Finish depth one, then two, then three, saving the move from each completed iteration. If depth four times out, use the completed depth-three choice. Earlier iterations also supply a likely best move to search first. An interrupted partial root search should not casually replace a completed result, because different candidates may have received unequal effort. [Student Guide, section 9](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf). | Essential. Keep a legal fallback before beginning the first iteration and unwind every pushed move on interruption. |
| 21 | Quiescence search | At the normal depth limit, continue tactically unstable lines until their evaluation is more meaningful. A rook winning a pawn may look good until the opponent captures that rook one turn later. Search relevant captures and promotions; when in check, search legal evasions. Standing pat, meaning evaluating without a move, is invalid while in check. [Student Guide, section 9](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf); [Shannon's original paper](https://fermatslibrary.com/s/programming-a-computer-for-playing-chess). | Essential for tactical stability. Bound the work so a long capture sequence cannot consume the clock. |
| 22 | Transposition tables / position hashing | Cache a searched position because different move orders may reach it. A knight move followed by a pawn move can sometimes produce the same state as the reverse order. Store search depth, value or bound type, and best move. The same pieces are insufficient: side to move, castling, en passant, and draw context can affect the answer. [Student Guide, section 9](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf); [memory/search thesis](https://project.dke.maastrichtuniversity.nl/games/files/phd/Breuker_thesis.pdf). | High priority. Cap actual Python memory use and handle repetition-sensitive values carefully. A cache hit is not always an exact value. |
| 23 | Move ordering; killer and history heuristics | Inspect promising moves first. Begin with a cached best move, favorable captures, then quiet moves that previously caused cutoffs. A killer is a quiet move that worked at a similar search level; history scores aggregate past usefulness. Searching a good defense early can disprove an attack without exploring every alternative. [Schaeffer's study of search enhancements](https://webdocs.cs.ualberta.ca/~jonathan/publications/ai_publications/pami.pdf). | High priority, refining a suggested method. A complex sorting calculation can cost more than it saves in Python. |
| 24 | Principal variation search, NegaScout, and scout tests | Fully search the first promising move. For later moves, first ask the cheaper narrow question: "Can this beat the current best?" Re-search with a wider window if the answer may be yes. If the best score is +40, a narrow test can quickly reject many alternatives without calculating their exact values. [Reinefeld, Schaeffer, and Marsland](https://www.ijcai.org/Proceedings/85-2/Papers/073.pdf). | High-value advanced addition after alpha-beta and ordering work. Correct re-search is necessary; poor ordering can add work. |
| 25 | Aspiration windows | Start an iteration with a narrow score interval around the previous completed result. If the score was +30, initially search around that value. A result outside the interval is a bound, so widen and repeat. This tries to obtain more alpha-beta cutoffs while expecting limited score changes. [Plaat's discussion of aspiration and minimal-window search](https://people.csail.mit.edu/plaat/mtdf.html). | Practical experiment. Sudden tactical swings cause repeated searches; start with PVS before combining several narrow-window mechanisms. |
| 26 | MTD(f) | Repeatedly call a memory-backed zero-window search, tightening upper and lower score bounds until they meet. Begin with a guess from a prior iteration. It asks a sequence of yes/no score questions instead of one broad question. The transposition table prevents each question from starting over. [Plaat](https://people.csail.mit.edu/plaat/mtdf.html). | Experimental alternative to a PVS driver. Benefits depend on stable estimates, bound correctness, cache efficiency, and re-search overhead. |
| 27 | Late move reductions (LMR) | Search late, unpromising quiet moves less deeply at first, then restore depth if they appear important. After trying several forcing moves, a quiet rook shuffle might get a reduced search. If it unexpectedly beats the current best, investigate it properly. This is a selective assumption about which moves deserve effort. [Stockfish's own search implementation](https://raw.githubusercontent.com/official-stockfish/Stockfish/master/src/search.cpp). | Promising, but validate quiet tactical moves. Protect checks, promotions, good history moves, and other critical cases conservatively. |
| 28 | Verified null-move pruning | Temporarily let a player pass inside the search. If the position remains good despite giving the opponent an extra turn, the branch may not need full search. Verification tries to catch errors in that assumption. Zugzwang is the classic failure: a player would prefer to pass because every legal move hurts. [David-Tabibi and Netanyahu](https://arxiv.org/abs/0808.1125). | Advanced optional speedup. Disable in check and fragile endings, and never return the artificial pass as a legal chess move. |
| 29 | Futility pruning / razoring | Near the depth limit, skip or reduce unpromising branches based on a static score plus a margin. If a quiet move cannot plausibly improve a -400 estimate enough to challenge a +100 alternative, investigate less. The margin is a heuristic, so a hidden sacrifice can defeat the assumption. [Heinz](https://journals.sagepub.com/doi/10.3233/ICG-1998-21202). | Optional after a reliable baseline. The source explicitly describes forward pruning as theoretically unsound. Protect tactical and mate-sensitive cases. |
| 30 | Static exchange evaluation (SEE) | Estimate a sequence of captures on one square without expanding the full surrounding game. Taking a pawn with a queen may be losing if a rook can recapture. SEE helps order good captures ahead of bad ones and can filter some quiescence branches. It is local accounting; pins, king legality, intermediate checks, and moves elsewhere complicate the result. [Stockfish's SEE implementation](https://raw.githubusercontent.com/official-stockfish/Stockfish/master/src/position.cpp). | Useful if cheaply implemented. Do not equate a negative local exchange with a proven losing move. |
| 31 | Selective extensions, including check and singular extensions | Search deeper when the line is unusually forcing or one move seems uniquely necessary. If every defense except one loses immediately, give that defense extra depth rather than spreading effort evenly. Singular extensions test this uniqueness against the other alternatives. [Anantharaman, Campbell, and Hsu](https://www.sciencedirect.com/science/article/pii/0004370290900739). | A bounded check extension is manageable. Singular verification is more expensive; unbounded extensions can explode the tree. |
| 32 | Phase-aware / tapered positional evaluation | Blend different priorities as material disappears. A king usually wants shelter with queens present, but an active central king can be useful in a quiet endgame. Compute middlegame and endgame scores and interpolate using remaining material. Use authorized, self-designed terms for mobility, pawns, king safety, and piece placement. [CPW engine's phase interpolation](https://raw.githubusercontent.com/nescitus/cpw-engine/master/eval.cpp). | High priority as an extension of suggested evaluation. Avoid expensive terms at every leaf and copying unapproved tables or weights. |
| 33 | Incremental evaluation and reusable feature caches | Update only what a move changes instead of rescanning everything. When a knight moves, adjust its piece-square contribution and any captured material; undo on return. Cache pawn-structure features until the pawn state changes. This makes an existing strategy cheaper without changing its intended choices. [Sunfish's incremental score implementation](https://raw.githubusercontent.com/thomasahle/sunfish/master/sunfish.py). | Practical implementation technique. Promotions, castling, and en passant need correct updates. Do not deploy the external engine itself. |
| 34 | Endgame-specific rules and small exact subproblem search | Give simple endings an appropriate objective: coordinate king and rook to reduce the enemy king's space, avoid stalemate, and make progress toward mate. For a tiny subproblem, bounded exact search may replace a vague material score. Algorithmic rules differ from loading a large precomputed tablebase. [Breuker's mating-search discussion](https://project.dke.maastrichtuniversity.nl/games/files/phd/Breuker_thesis.pdf). | Useful for converting advantages. General seven-piece retrograde solving is infeasible here; every routine still needs a deadline and legal-move checks. |
| 35 | Draw-aware and history-aware utility | Evaluate actual draws at their result value. Repeating a position while losing may save half a point; repeating while winning may throw away a win. A FEN contains the half-move clock but not the full repetition history. Maintain observed state history or synchronize a board from an available starting observation, then account for searched continuations. [python-chess draw APIs](https://python-chess.readthedocs.io/en/latest/core.html#chess.Board.can_claim_draw). | Essential. Do not call a full history replay at every leaf. Starting positions can differ from normal chess, so do not blindly replay all moves from the standard initial board. |
| 36 | Deadline-aware time management and legal fallback | Choose a legal move immediately, then improve it while time remains. Allocate less to a single forced move and more to an unstable tactical choice. Leave time for returning the result and future turns. Iterative deepening makes this usable, while metareasoning supplies a research question about where computation helps. [Student Guide, sections 9-10](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf); [Public Rules](https://jiahe-zhang-t.github.io/chess-tournament/materials/rules.pdf). | Essential. A fallback still loses if the function returns after the deadline. The increment arrives only after an accepted legal move. |

### Alternative search and learning architectures

| # | Strategy | What it means and how it works, with a simple example | Fit and main caution |
|---|---|---|---|
| 37 | Monte Carlo tree search (MCTS), UCT, and flat rollouts | Estimate moves by repeatedly simulating continuations. UCT balances promising choices with less-visited ones. A move winning 7 of 10 rollouts may get more attention, while underexplored alternatives retain a bonus. In adversarial play, opponent nodes must reflect the opponent's objective. A rare correct defense can make a move losing even when random opponents usually lose to it. [Kocsis and Szepesvari](https://aima.eecs.berkeley.edu/~russell/classes/cs294/s11/readings/Kocsis%2BSzepesvari%3A2006.pdf). | Implementable, but a weak first choice for this budget without a strong evaluation or rollout policy. Chess shallow traps are a documented problem. |
| 38 | MCTS with implicit minimax backups / tactical hybrid | Keep simulation estimates and heuristic minimax values separately. Use the tactical estimate to guide a sampling tree so a move is not favored solely because random replies miss its refutation. For example, frequent rollout wins need not outweigh a discovered forced loss. [Lanctot and colleagues](https://arxiv.org/abs/1406.0486). [Chess shallow-trap study](https://www.cs.cornell.edu/~raghu/Raghuram_Ramanujan_files/icaps10.pdf). | More credible chess experiment than plain rollouts. The paper's demonstrated gains were in other games; compare equal wall-clock budgets. |
| 39 | Proof-number search and depth-first proof-number search | Search a binary question such as "Can I force checkmate?" Your node needs one successful attacking move; an opponent node requires every legal defense to fail. Proof and disproof numbers prioritize the least expensive-looking proof. A short complete mate proof can override a heuristic evaluation. [Allis, van der Meulen, and van den Herik](https://research.tilburguniversity.edu/en/publications/proof-number-search-2/); [mating applications](https://project.dke.maastrichtuniversity.nl/games/files/phd/Breuker_thesis.pdf). | Useful specialized experiment with strict limits. A timeout or failed checks-only attack is not proof that no mate exists. |
| 40 | Best-first uncertainty search: B* and conspiracy numbers | Expand the part of a tree most likely to settle which move is best. B* uses optimistic and pessimistic estimates; conspiracy methods ask how many leaf estimates must change to overturn a root conclusion. If one fragile leaf supports the apparent best move, checking it may be more useful than deepening many stable leaves. [Berliner](https://www.sciencedirect.com/science/article/pii/0004370279900031); [McAllester and Yuret](https://www2.denizyuret.com/bib/mcallester/McAllester2002/abc02.pdf). | Research alternative. Confidence estimates and tree storage add overhead. Estimated intervals are not certified chess bounds. |
| 41 | Unbounded best-first minimax (UBFM) / descent with completion | Repeatedly expand promising leaves and propagate minimax values without increasing one uniform depth everywhere. Completion records solved outcomes separately so a solved branch is not confused with an attractive heuristic value. Recent work proves completeness for specified completed variants with enough computation. [Cohen-Solal, March 2026](https://arxiv.org/html/2603.24572v1). | Current research alternative compatible in principle. Eventual completeness does not establish strength within 0.3 seconds or five seconds, and memory must be capped. |
| 42 | Temporal-difference learning / small self-play parameter adaptation | Adjust an evaluation estimate toward later evidence. If a position was predicted favorable but its successor consistently looks poor, reduce the weights responsible for that optimism. A tiny linear update can be computed with standard-library arithmetic. TD-Gammon established the broader self-play learning idea in backgammon; it does not establish rapid chess learning. [Tesauro](https://research.ibm.com/publications/practical-issues-in-temporal-difference-learning). | Experimental for a few parameters within a matchup. Learning chess from scratch in a few games is implausible. External model weights are prohibited; do not reinterpret them as permitted source constants. |

### Methods to exclude or qualify

| Method | Why it is unsuitable or restricted here |
|---|---|
| External Stockfish, Sunfish, Leela, or another engine; online move APIs | The final agent cannot call or wrap them. Published source can explain an algorithm, but it is not authorization to submit borrowed engine code. Implement and acknowledge authorized ideas. |
| AlphaZero, MuZero, NNUE, pretrained transformers, or an LLM move service | External weights/services are prohibited, and the full training/inference systems do not fit these deployment constraints. AlphaZero combines learned networks and extensive self-play, not merely MCTS. A tiny hand-written probability model is a different design. [DeepMind's account](https://deepmind.google/research/alphazero-and-muzero/). |
| Opening-book or tablebase files; compressed model payloads | Extra files and external data/model assets are prohibited. Do not assume embedding a downloaded book or trained model inside a source file makes it compliant. Ordinary self-designed evaluation constants and compact algorithms are different; authorization for borrowed material still matters. |
| Pondering, Lazy SMP, parallel search, background analysis | The callbacks-only and no-thread/no-process rules exclude these approaches, irrespective of their strength elsewhere. |
| Full-tree backward induction, full CFR, or solving full-chess Nash equilibrium | Finite chess has the relevant game-theoretic structure, but the full state space is beyond the budget. CFR is not forbidden by perfect information; it simply offers no practical full-chess advantage established here. Tiny matrix regret matching is a different, tractable problem. [Zinkevich and colleagues](https://proceedings.neurips.cc/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf). |
| Cooperation, bargaining, side payments, correlated recommendations, collusion | The competition supplies no authorized communication or payoff transfer mechanism. Chess remains adversarial; a credible-threat analysis can describe a forcing line, but cooperative-game methods do not supply an appropriate move-selection advantage. |
| Tournament-wide online learning or identity-targeted play | IDs and memory last only for the current matchup. No real identity, opponent name, later schedule, or class standings are supplied. |
| Guaranteed "safe exploitation" from a shallow evaluation | Published safety results require access to suitable equilibrium values or guarantees. A move within 20 centipawns of a depth-four best move can still contain a losing tactic. Call this a search-score allowance, not a proof of limited exploitability. [Ganzfried and Sandholm](https://www.cs.cmu.edu/~sandholm/safeExploitation.ec12.pdf). |

### Recommended design, step by step

The proposed research question is: **Does confidence-limited Bayesian opponent modeling improve short-series expected points over the same resource-bounded minimax agent without modeling?**

The design below is my synthesis of the constraints and cited principles. The papers do not validate this exact chess architecture.

1. Build the tactical baseline: legal fallback, negamax with alpha-beta, iterative deepening, quiescence, bounded transposition storage, cheap move ordering, phase-aware evaluation, draw handling, and deadlines. Add PVS only when the simpler search is correct and measured.
2. Define two or three cheap opponent hypotheses. Examples are a shallow material evaluator, a shallow positional evaluator, and a tactically cautious reply distribution. They are hypotheses about behavior, not claims about the actual instructor or student agents.
3. Update type probabilities from observed opponent moves. For probabilities `p(theta)` and a move likelihood `L(move | theta, position)`, set `p_new(theta)` proportional to `p(theta) * L`. Smooth likelihoods so one unexpected move cannot assign permanent zero probability. Temper updates because successive moves are correlated and the models are misspecified.
4. Use the shared tactical search to create root candidates. For each move `a`, estimate worst-case search value `S(a)`. Let `S_best` be the highest comparable completed value. Keep `C = {a: S(a) >= S_best - delta}`. Start with `delta = 0` or a very small tested allowance; widen only if held-out results justify it.
5. Predict short continuations only for a small candidate set. Let `E_theta(a)` be the estimated value under opponent type `theta`, with future consequences evaluated using the same search/evaluator where possible. Choose the move in `C` maximizing `sum_theta p(theta) * E_theta(a)`. If time, confidence, or score comparability is insufficient, retain the baseline move.
6. Keep learned state only within the current matchup. Preserve compact posterior information across games, reset per-game board and clock state, and respect worker restarts. At game end, update small summaries within 0.5 seconds.
7. Add optional seeded tie-breaking only among acceptable candidates. Add more aggressive selective pruning, mating proof search, or a portfolio only after separate evidence supports the added complexity.

A Bayesian update example: start with a 50/50 belief between Greedy-like and Careful-like hypotheses. Suppose an observed tempting capture has likelihood 0.6 under the first and 0.1 under the second. The updated Greedy-like probability is `(0.5*0.6)/(0.5*0.6 + 0.5*0.1)`, about 86%. This is what the assumed likelihoods imply. It does not demonstrate 86% real-world classification accuracy. A tempered update would deliberately become less confident.

A root-choice example: completed searches score A at +40, B at +35, and C at -150. With an allowance of 10, A and B qualify. Suppose B presents a plausible mistake opportunity to the modeled opponent while A does not. The model can choose B. C stays out even if an overconfident model predicts that the opponent will blunder. Both A and B can still be mis-evaluated by the search.

Do not reuse ordinary alpha-beta bounds as if they were exact expected values under a different opponent policy. A bound from a cutoff does not fully rank a runner-up move. Obtain adequate root scores or verification searches before applying the allowance. Separate cached values by evaluation/model regime when they have different meanings.

Likewise, preserving a chess score allowance is not the same as maximizing advancement probability. Keep expected points as the default objective because the API omits several inputs needed for exact playoff utility.

### Worked comparison: minimax, expectation, and regret

Suppose three moves have these illustrative payoffs against two opponent behaviors:

| Move | Greedy behavior | Careful behavior |
|---|---:|---:|
| A | 1.0 | 0.0 |
| B | 0.6 | 0.5 |
| C | 0.8 | 0.4 |

Minimax chooses B: the worst outcomes are 0.0, 0.5, and 0.4.

If a credible model gives Greedy behavior probability 80%, expected values are A: 0.80, B: 0.58, C: 0.72. Expected utility chooses A. If that model is wrong and the opponent is Careful, A does poorly.

For minimax regret, the best payoff against Greedy is 1.0; against Careful it is 0.5. A's regrets are 0.0 and 0.5. B's are 0.4 and 0.0. C's are 0.2 and 0.1. The maximum regrets are 0.5, 0.4, and 0.2, so regret chooses C. This decision needs no precise probability, but depends on the candidate menu and scenarios.

A conservative-exploitation rule using this exact table and a worst-case allowance of 0.1 would keep B and C, then might choose C for its expected return. These payoff units are not centipawns and must not be substituted for a numerical chess allowance.

### Resource choices worth testing

The following are initial engineering choices, not tournament settings or demonstrated optima:

| Choice | Starting approach | What the experiment should check |
|---|---|---|
| Opponent-model size | Two or three hypotheses. | Whether predictive improvement justifies the search time spent evaluating them. |
| Modeling location | Root and a small set of plausible replies. | Whether a deeper model improves results at equal total time. |
| Learning evidence | Cheap move features during callbacks; compact game-end summaries. | Calibration, model mismatch, and response to a changing opponent. |
| Exploitation allowance | Zero, then a few small values relative to the evaluator's units. | Whether extra expected points compensate for tactical failures. |
| Cache size | A fixed entry cap, measured with real Python objects. | Peak process memory, hit rate, and replacement cost. A nominal byte estimate from C++ will mislead. |
| Normal move budget | Allocate from remaining clock, a future-move reserve, and the increment. | Fault rate and strength on long games, not just mean move time. |
| Deadline reserve | Measure request/response and scheduling overhead, then leave headroom. | Worst-case latency; a fixed guessed margin is insufficient evidence. |
| Randomness | A stable ordering plus a generator initialized from supplied seed. | Seed replay and robustness across seeds. Clock-aware stopping can still change a completed search depth. |

For perspective, forty accepted moves supply at most `30 + 40*0.3 = 42` seconds in starting time plus increments. The average available decision time is therefore around one second, not five; some of those increments arrive only after later moves. Long games have less average starting-clock contribution. This is why additional models must remain cheap.

### Experiments needed before calling a strategy best

Keep every comparison under the same resource budget. Removing an opponent model should give its saved time back to the baseline search; otherwise the result does not measure the real computation tradeoff.

| Comparison | Question | Measurements |
|---|---|---|
| Working baseline versus Bayesian root choice | Does opponent prediction improve actual play? | Points, prediction quality, completed depth, clock losses, and callback faults. |
| Bayesian choice with allowance 0 versus larger allowances | Is exploiting more worth the strategic risk? | Points against strong and weak opponent families separately, tactical failures, and worst-opponent score. |
| Adaptation on versus frozen posterior | Does within-match learning help? | Four-game series totals and paired changes; repeat whole matchups with fresh state. |
| Root modeling versus no modeling at equal wall time | Does the model outperform simply searching more? | Results and time per move, not node count alone. |
| Fixed budget versus stability-based time allocation | Does bounded-rational computation control help? | Points, time remaining, expensive decisions that changed moves, and long-game failures. |
| Deterministic choice versus seeded credible-move mixing | Does unpredictability help against adapting opponents? | Series results across seeds, with the same opening/color pairs. |
| Single policy versus restricted portfolio | Is the mixture less exploitable by the tested population? | Full payoff matrix, minimum column payoff, nontransitive cycles, and uncertainty. |
| Optional LMR/null-move/proof search on versus off | Does added search complexity earn its cost? | Equal-time points, tactical misses, timeout tails, and memory. |

Use your own policy variants and the supplied practice agents for permitted local experiments. Separate positions and opponent variants used to choose parameters from those used to report final results. Include quiet positions, tactical sacrifices, in-check leaves, promotions and underpromotions, castling, en passant, repetition, long endings, and zugzwang. Test both colors and multiple seeds.

Random and Greedy are useful reliability checks; wins against them do not predict the hidden benchmark score. The shallow teaching agent is also deliberately weak. A more informative development population includes your own stronger search versions and varied evaluation/time policies.

Report points as `(wins + 0.5*draws)/games`. Show uncertainty for differences, keeping paired openings and whole adaptive matchups together when resampling or summarizing. Games within one learning series are not independent trials. Avoid an Elo claim from a handful of games or treating a win against a finite test suite as a proof of low exploitability.

For a restricted payoff matrix `A`, a mixture `x` has tested worst-case score `min_j sum_i x_i*A[i,j]`. That quantity is useful for comparing portfolios. It covers only tested opponents and estimated payoffs. A search for new counter-policies can expose weaknesses that the initial matrix missed.

### Implementation order

1. Keep or finish a valid tactical baseline and validate its exact submission file.
2. Add cheap evaluation improvements, ordering, and bounded caching where missing; preserve deadline behavior.
3. Add a tiny Bayesian model with allowance zero first. This can change ties while minimizing deliberate deviations from the baseline search score.
4. Test a small allowance and confidence rule against held-out opponents and openings. Keep them only if the total-time comparison supports them.
5. Freeze the strongest reliable version for submission. Keep broader portfolio, regret, and metareasoning experiments for analysis where time permits; later revisions do not alter the officially frozen agent.

The best-supported candidate for this project is therefore a **resource-bounded minimax agent with confidence-limited Bayesian exploitation**. If it cannot outperform the same baseline in controlled tests, the correct final strategy is the baseline, and the failed exploitation hypothesis is still a useful game-theoretic result.

## Part C: 37 hybrid designs

Hybrid numbers restart at 1 in this part. All components share the resources in [CONSTRAINT.MD](../COMPETITION_CONTRACT.md). Compatibility, costs, examples, and conditional requirements are retained for each design.

### Shared foundation and terminology

In the tables, **Core** means a single legal-move agent with negamax/alpha-beta, iterative deepening, quiescence, cheap ordering, bounded transposition storage, a handcrafted evaluation, history-aware draw handling, and a legal fallback with a hard deadline. It is a bundle, not an external chess engine.

The root is the current position. Root candidates are moves being considered now. A ply is one player's move. A centipawn is one hundredth of a pawn in an evaluator using that convention. A policy is a complete decision rule; a portfolio stores a few different policies inside the one submitted agent. An ablation compares otherwise similar agents with one feature removed.

Every design inherits Core's fallback and resource limits, including alternatives that replace its main search. "Practical" means a compact implementation is plausible. "Experimental" means extra complexity or uncertain value needs stronger evidence. "Development" means the expensive work belongs in local experiments; deployment contains only permitted compact logic. "Conditional" means the available information must support the decision.

Examples and numerical allowances are illustrative, not measured results or recommended parameter values. Source labels link to primary references at the end. Most examples are my proposed adaptations of those principles.

### Search and evaluation combinations

| # | Combination | How the components cooperate, with an example | Fit and limitation |
|---|---|---|---|
| 1 | Core: minimax + alpha-beta + iterative deepening + quiescence + cache + ordering | Minimax guards against strong replies; alpha-beta and ordering reduce work; caching reuses positions; quiescence resolves captures; iterative deepening preserves a completed answer. If a deeper iteration stops halfway through, return the previous completed move. This gives all later hybrids one consistent tactical foundation. [S1] | Practical foundation. Most components already appear in the guide. Correctness of the complete interaction matters more than feature count. |
| 2 | Core + PVS + aspiration windows | Search the leading move accurately, use narrow tests for alternatives, and initially expect the new iteration's score near the previous score. Re-search when a narrow test cannot settle the answer. If a surprise sacrifice changes +30 to -200, widen the aspiration window. [S2, S3] | Practical after Core works. Narrow searches return bounds; incorrect re-search handling can choose the wrong move. |
| 3 | Core + MTD(f) + transposition bounds | Replace the main search driver with repeated zero-window searches that tighten score bounds. Cached positions reduce repeated work. A previous score of +40 supplies the first guess; later questions establish whether the new value is above or below successive thresholds. [S3] | Experimental alternative to design 2. Use one root driver; stacking MTD(f) and PVS as independent complete solvers usually duplicates work. |
| 4 | Core + SEE + guarded futility/razoring | Local exchange estimates prioritize sound captures, while conservative frontier pruning reduces work on quiet moves unlikely to matter. A queen capture of a defended pawn is deprioritized; a quiet move far below the current score may receive less search. [S4] | Experimental speedup. Quiet sacrifices and intermediate checks can defeat local heuristics. Protect check evasions, promotions, and mate-sensitive positions. |
| 5 | Core + late move reductions + selective extensions | Give less initial depth to late quiet moves and more to forcing or uniquely necessary moves. A late rook shuffle gets a reduced search; a sole defensive move gets extra depth. Restore depth when the reduced result appears important. [S4] | Experimental. Extensions and reductions need explicit precedence so they do not accidentally cancel or grow the tree without limit. |
| 6 | Core + verified null-move pruning + endgame guards | A temporary pass tests whether a branch remains strong even with an extra opponent turn. Verification and material/endgame checks reduce false cutoffs. Avoid the test when moving itself is a disadvantage, as in zugzwang. [S5] | Experimental. Passing exists only inside the search and is never a submitted move. Verification reduces risk without making every cutoff correct. |
| 7 | Core + tapered evaluation + incremental updates + pawn cache | Blend middlegame and endgame priorities while updating inexpensive features as moves are made. A central king becomes more attractive after queens disappear, and an unchanged pawn structure reuses its cached score. [S6] | Practical. Every make/unmake operation must preserve the evaluator, including castling, en passant, and promotion. |
| 8 | Core + mate proof search + endgame-specific objectives | Use normal search for general play, then give a small reserved budget to proving a plausible mate or converting a simple ending. A complete mating proof beats a favorable heuristic score. If proof search times out, keep Core's move. [S7] | Experimental specialized addition. Every legal defense must be covered before claiming mate. A failed checks-only attempt does not disprove mate. |
| 9 | Core + draw history + progress-aware endgame play | Recognize repetitions and move-count draws, then prefer progress among similarly valued winning moves. When losing, a legal repetition may save half a point; when winning, an unnecessary loop may waste the advantage. [S1, S8] | Practical. Keep true terminal draw values separate from a heuristic preference for progress. A FEN alone cannot reconstruct all repetition history. |

### Opponent-aware combinations

| # | Combination | How the components cooperate, with an example | Fit and limitation |
|---|---|---|---|
| 10 | Core + Bayesian types + expected utility + search-score allowance | Update probabilities for a few opponent types. Core first identifies credible moves, then the model chooses among them. If A scores +40 and B +35, an allowance of 10 permits B when it presents a likely opponent mistake. A move scoring -250 stays outside the set. [S9, S10] | Recommended game theory extension. The allowance constrains an approximate search score, not true loss or exploitability. |
| 11 | Design 10 + quantal reply probabilities | Model opponents as more likely to choose good replies while allowing mistakes. Update beliefs about evaluator or search-strength types using those probabilities. A move that one type predicts often and another rarely changes the relative type probabilities substantially. A move both types predict equally supplies no evidence for choosing between them. [S11] | Practical with a small reply set. Softmax prediction is not a computed quantal-response equilibrium. Numerical precision is not evidence of model accuracy. |
| 12 | Core + shallow M* models + conservative root selection | Predict the reply a shallow opponent search would select, rather than only assigning broad behavioral labels. Your search sees a poisoned pawn, while the modeled shallow evaluator takes it. Share work across candidates and keep the normal-search allowance. [S12] | Experimental. General opponent-model search does not inherit all ordinary alpha-beta pruning rules. Avoid deep recursive models of models. |
| 13 | Core + opponent scenarios + minimax regret | Evaluate a small set of candidate moves against several plausible opponent behaviors. For each behavior, measure the gap from the best candidate; minimize the largest gap. A compromise move can avoid a large missed opportunity when either type is plausible. [S13] | Practical small-table alternative to expected utility. Candidate quality and scenario coverage determine whether the answer is meaningful. |
| 14 | Bayesian prediction + ambiguity-aware response + Core | Represent several plausible type-probability distributions instead of trusting one posterior exactly. For each credible move, compute its lowest expected score over that small set and choose the best. If the greedy-type probability might be 40% or 80%, a move that works only at 80% loses appeal. | Experimental proposal. This is a finite robust decision rule, not a claim to solve a full distributionally robust chess game. |
| 15 | Core + posterior sampling + candidate restriction | Sample one plausible opponent type from the posterior and choose its preferred move within Core's candidate set. Across games or decisions, uncertainty produces different responses without unrestricted random play. A poorly supported type occasionally gets considered but cannot authorize an excluded sacrifice. [S14] | Experimental alternative to averaging over types. This is model-based posterior sampling, not automatically an independent-arm Thompson bandit. |
| 16 | Core + Bayesian types + bounded information-seeking | Among credible moves, estimate whether a reply will distinguish opponent types and improve later decisions. A choice that reveals whether the opponent values material or initiative can help in later games. Reduce the information bonus as useful learning opportunities shrink. [S14] | Experimental proposal. Ordinary moves already reveal information; deliberate probing must justify its extra computation and any score sacrifice. |
| 17 | Core + opponent model + defensive-difficulty preference | Prefer a credible line where the opponent must find a difficult defense. If A leaves many good replies and B only one, B may create better practical chances against a shallow searcher. Estimate which replies that particular model is likely to miss. [S12] | Practical secondary preference. Counting defenses alone is insufficient: one forced, obvious reply can be easier than many obscure choices. |
| 18 | Core + clock-aware opponent model + guarded complication | Use observed opponent clock pressure as a noisy context feature. A low-clock opponent might use a shallower policy, making a difficult but sound line more attractive. First check that our own clock can support the required search. | Experimental proposal. Clock level does not prove search depth or cause predictable errors; the model must allow that it is wrong. Never confuse our own timeout risk with pressure on the opponent. |

### Computation and randomization combinations

| # | Combination | How the components cooperate, with an example | Fit and limitation |
|---|---|---|---|
| 19 | Iterative deepening + decision stability + adaptive time budget | Track whether the leading move and score remain stable across completed iterations. Spend extra time on close, unstable choices and return sooner on clear ones. Save clock in a forced recapture so later tactical decisions can receive more time. [S15] | Practical bounded-rationality topic. Stability can be misleading when an unseen tactic lies just beyond the current depth. Maintain a hard deadline. |
| 20 | Core + opponent modeling + mate search + computation selector | Choose which small computation to run next: deepen the main tree, refine a type prediction, or check a mating line. If the model cannot change the selected move, spend that time on tactical search. Execute tasks sequentially within one budget. [S15] | Experimental higher-order controller. A cheap rule is preferable to a costly exact value-of-computation calculation. No parallel workers. |
| 21 | Core + uncertainty-aware seeded tie-breaking | Randomize among candidates with sufficiently similar verified search scores. When the evaluation cannot reliably distinguish two sound plans, seeded variation can make a fixed continuation harder to exploit. Preserve deterministic ordering before drawing from the seeded generator. [S1] | Practical. Similar scores do not establish statistical equivalence or tactical safety. Do not randomly select from all legal moves. |

### Policy portfolio and development combinations

| # | Combination | How the components cooperate, with an example | Fit and limitation |
|---|---|---|---|
| 22 | Offline payoff matrix + restricted Nash mixture + seeded policy choice | Test a few complete policies against a development population, compute a maximin mixture for that estimated matrix, and sample a policy at game start. A blend can reduce a weakness that every pure policy exposes to some tested opponent. [S16] | Development plus cheap deployment. The equilibrium is restricted to the represented policies and estimated payoffs. It is not a full-chess equilibrium. |
| 23 | Restricted mixture + Bayesian opponent update + regularized policy choice | Begin with the tested mixture from design 22, then modestly shift its weights toward policies predicted to suit the current opponent. If evidence is weak, remain near the prior mixture. Policy selection happens at a defined point, such as game initialization. | Experimental proposal. A changed mixture can lose the original matrix protection; a small weight shift does not establish real-game safety. |
| 24 | Small complete-policy portfolio + EXP3 + game-end scores | Select one policy per game, observe its win/draw/loss score, and update adversarial-bandit weights. Keep few policies because every exploration game consumes part of a short matchup. Use the original score, not an unsupported reward for unplayed policies. [S17] | Experimental. Four or eight games provide little learning time; standard long-horizon regret bounds do not establish useful improvement here. |
| 25 | Portfolio + Thompson sampling + win/draw/loss outcomes | Keep uncertain outcome probabilities for each policy, sample them, and choose the highest sampled expected score. A little-tested policy sometimes gets selected because of uncertainty. A draw remains a distinct outcome in the model. [S14] | Experimental. Color, openings, and opponent adaptation make policies' payoffs context dependent. Reset matchup-specific learning when required. |
| 26 | Portfolio + smoothed fictitious play + best response | Estimate frequencies of comparable opponent behaviors and select a response to that distribution. If the opponent repeatedly favors aggressive exchanges in similar situations, gradually prefer the policy that handles those exchanges well. Smooth counts rather than reacting completely to one game. [S18] | Cheap experimental baseline. It is a behavioral adaptation of fictitious play; arbitrary chess situations are not repeated copies of one matrix game. |
| 27 | Policy payoff scenarios + minimax regret + uncertainty margins | Choose a complete policy with small worst regret over plausible opponents and plausible payoff estimates. If two policies have close noisy scores, avoid declaring one dominant from a small sample. Select using the table before the game rather than calculating a new chess tree for every policy. [S13] | Development or small runtime table. It depends on the available policy menu and uncertainty set; it does not inherit a full-game regret guarantee. |
| 28 | Own-policy population + double oracle/PSRO + dominance/cycle analysis | Test current policies, seek a counter-policy to their mixture, add it, then recompute the restricted game. Inspect nontransitive cycles and remove empirically dominated members only when the evidence supports removal. A new defensive version can expose an overfitted attack policy. [S16] | Development method. Use your own authorized variants. Full population training inside callbacks would take time away from actual moves. |

### Alternative architectures and larger combinations

| # | Combination | How the components cooperate, with an example | Fit and limitation |
|---|---|---|---|
| 29 | MCTS + heuristic evaluation + implicit minimax backups | Keep rollout estimates and heuristic minimax values separately and combine them to guide sampling. A move that wins many weak rollouts can still receive caution from an unfavorable tactical estimate. Replace Core's main tree while retaining legal fallback, draws, and timing. [S19] | Experimental published hybrid principle. Demonstrated gains in the cited paper concern other games, not this constrained chess agent. |
| 30 | MCTS + tactical verification + solved-outcome propagation | Use sampling for exploration, reserve a small tactical check for suspect branches, and propagate genuinely proven outcomes. A complete forced-mate proof overrides a merely optimistic sampled average. All defensive replies must be included for a proof. [S7, S20] | Experimental proposed architecture. Combining two trees adds memory and accounting costs. A shallow favorable estimate is not a solved outcome. |
| 31 | UBFM/descent + completion + handcrafted evaluation + memory cap | Grow selected promising lines instead of one uniform depth. Keep proven outcomes separate from heuristic estimates and cap retained nodes. A branch resolved as a draw should not keep winning attention because its static material score is high. [S21] | Experimental. Theoretical completeness assumes the specified search conditions and enough work. Arbitrary eviction or truncation can invalidate those premises. |
| 32 | B*/conspiracy search + evaluator uncertainty + time allocation | Prioritize expansion where uncertainty can overturn the root decision. If the apparent best move rests on one fragile leaf estimate, refine it before extending many stable alternatives. Stop when the deadline arrives or the choice is sufficiently settled by the chosen rule. [S15, S22] | Experimental architecture. Estimated intervals are not certified chess bounds. Keeping uncertainty data costs time and memory. |
| 33 | Core + tiny TD updates + shrinkage toward initial parameters | Adjust a few evaluation coefficients using observed continuation or outcome evidence, while limiting the size of changes. If a king-safety term consistently predicts poorly, make a small within-match correction. Retain the original parameters when evidence is insufficient. [S23] | Experimental. No external trained weights; no training from scratch. Reset learned matchup state, cap updates, and avoid changing scores underneath cached search results. |
| 34 | Core + small evaluation ensemble + disagreement-based verification | Evaluate only the shortlisted root candidates with a few cheap handcrafted evaluators. When they disagree sharply, spend a small verification budget or prefer the candidate with less downside across them. A material evaluator may like an exposed-king sacrifice that a king-safety evaluator questions. | Experimental proposal. Agreement does not prove correctness. Running several full searches per evaluator would multiply the cost; share the tree where semantically valid. |
| 35 | Context-dependent policy selection + phase evaluation + tactical override | Select emphasis from the observed position: general search in middlegames, conversion objectives in simple endings, and tactical verification in forcing lines. All policies share board history and hard deadlines. A rook ending can activate progress-aware terms without starting another process. | Practical compact proposal. Define switching and cache semantics clearly. Per-move switching is a context policy, not a conventional independent-arm bandit. |
| 36 | Opponent outcome model + draw-aware search + finite-series utility | Where the remaining series and tie conditions are established, evaluate continuation outcomes by advancement probability. A draw that definitely clinches a known final game can outrank a risky line with the same expected chess points. Use a small dynamic program over remaining games and score. [S24] | Conditional. The supplied API normally lacks essential stage/horizon/rank information. Do not deploy exact playoff optimization using guessed context. Expected points is the default. |
| 37 | Integrated design: efficient Core + Bayesian response + guarded exploitation + metareasoning | Use one tactical search, two or three opponent hypotheses, a small credible candidate set, and one budget controller. The model chooses only if its evidence and remaining time justify the deviation. Otherwise retain Core's move. Add seeded ties or a bounded mate verifier only after they pass separate comparisons. | Recommended integrated candidate. It combines designs 2, 7, 9, 10, 11, and 19 selectively. More components are optional; they do not each receive another full search budget. |

### How to form further combinations

Choose components by the question they answer. Additional policies can be built from the following grammar; their actual compatibility still needs checking.

| Decision | Compatible choices | Composition rule |
|---|---|---|
| Main search | Alpha-beta/PVS, MTD(f), MCTS hybrid, UBFM/completion, uncertainty search | Choose one primary driver. Another search should be a narrowly budgeted specialist, not a duplicate full solver. |
| Position valuation | Handcrafted phase-aware evaluation, incremental features, small root ensemble, small bounded online adjustment | Keep scales consistent. If parameters change, invalidate affected cached values or version them. |
| Opponent belief | None, smoothed frequencies, Bayesian types, shallow opponent-search models | Choose a small representation or explicitly defined hierarchy. Several likelihood models may be members of one Bayesian mixture. |
| Response objective | Worst-case search value, modeled expected value, robust expectation, minimax regret | Define one final rule or an ordered rule, such as a worst-case score filter followed by expected value. Do not take unrelated weighted sums without units and a reason. |
| Policy selection | Fixed policy, seeded fixed mixture, posterior response, EXP3, Thompson sampling, context selector | Choose a clear switching level. A prior mixture can feed a Bayesian selector, but competing selectors should not independently fight over the same decision. |
| Computation control | Iterative deepening, hard time cap, stability estimates, specialized-task budget | These generally compose. Every subtask consumes the same total allowance. |
| Reliability | Legal fallback, history/draw accounting, bounded caches, callback-state lifecycle | Mandatory across all architectures. |
| Development | Paired matches, ablations, payoff matrix, dominance/cycles, counter-policy search | Combine freely within authorized development. Only permitted final logic and constants go in the submitted file. |

For example, design 13 can use design 2's search and design 7's evaluator with design 19's time rule. That is another sensible hybrid even though it does not deserve a new algorithm name. Design 29 can use design 35's endgame switching. The grammar covers such cross-combinations without repeating every row for every evaluator and budget setting.

### Interactions that can make a legal combination incorrect or slower

1. Expected-value opponent nodes and minimax nodes have different semantics. Ordinary alpha-beta cutoffs cannot automatically prune an expectation. A bound on one reply is not an exact value for averaging over replies.
2. Principal-variation search often leaves inferior root moves with bounds. Before selecting a nearly best alternative, establish comparable scores through suitable searches. Otherwise the score allowance is ill-defined.
3. A transposition table must distinguish scores whose evaluation, opponent model, objective, or draw context differs. Store depth and bound type; do not reinterpret a lower bound as an exact value. Model-dependent expectation values need different handling from model-independent tactical values.
4. Evaluating the same position once is not the same as executing every policy's full search. Prefer shared board features, selective root analysis, and compact candidate sets. Measure whether shared work actually saves time in Python.
5. Opponent models need out-of-model probability and calibrated uncertainty. A concentrated posterior can be confidently wrong. Retain a tactical baseline and monitor predictive quality.
6. The search-score allowance does not establish safe exploitation in the formal game-theoretic sense. It permits only a bounded difference in the current approximate evaluations. [S10]
7. Switching policies after every move changes the future positions each policy would encounter. Standard bandit reward comparisons do not automatically apply to that changing trajectory. Use game-level policies for the clean EXP3/Thompson baselines. [S17]
8. Risk preferences should reflect the actual objective. Round-robin points and playoff advancement are different. The agent must not infer a final-game must-win situation from game index alone.
9. A partial proof is not a proof. Timeouts in mate search, MCTS verification, or UBFM leave unresolved branches. Return the best completed legal general-search choice.
10. A legal fallback must be returned in time. Keeping a move in a variable cannot prevent a forfeit after an overlong model update or cache cleanup.

### Recommended integrated design in more detail

Use one main search, not an ensemble of full engines. The following is a candidate for testing under the actual clock:

1. Obtain a legal fallback and calculate an absolute deadline from the remaining clock, move cap, future-turn reserve, and measured response overhead.
2. Update the small current-opponent model from newly observed moves using cached cheap evidence. Skip optional refinement when the deadline is tight.
3. Run the iterative tactical search, using a phase-aware evaluator and bounded caches. Save the best completed result. PVS and aspiration windows are optional improvements after alpha-beta correctness is established.
4. If time remains, verify scores for a small number of root alternatives that could plausibly pass the search-score allowance.
5. Let `S(a)` be the comparable tactical score of move `a`. Set `C = {a: S(a) >= max_b S(b) - delta}`. The allowance `delta` begins at zero and increases only if controlled experiments support it.
6. For moves in `C`, compute a cheap modeled expectation `E(a) = sum_theta p(theta) * E_theta(a)`. Select the highest only when model evidence and score comparisons are adequate. Otherwise keep the baseline.
7. If equivalent candidates remain, optionally use seeded tie-breaking. Return before the deadline. A mate verifier may override only with a completed valid proof and only if it fits the reserved budget.

Suppose comparable tactical scores are A = +40, B = +35, C = -120 and `delta = 10`. Only A and B qualify. The opponent model expects B to induce a mistake more often, so it favors B. If the model update is unreliable, or B has only an unverified bound, retain A. If the clock is almost exhausted, return the completed move without attempting more analysis. These branches describe intended behavior, not certified chess safety.

### Which combinations deserve implementation first?

| Goal | First candidate | Why | Comparison needed |
|---|---|---|---|
| Strong reliable agent quickly | 1, then 7 and 9; test 2 afterward | Improves the basic search and conversion while controlling implementation risk. | Equal-time points and fault rates against varied own policies. |
| Strong game theory contribution | 10 or 11 on the same baseline | Tests whether modeling a bounded opponent helps within a short matchup. | Adaptation on/off, allowance zero/positive, and modeled versus deeper unmodeled search. |
| More ambitious integrated agent | 37 | Allocates one shared budget between tactical decisions and a compact opponent model. | Add one component at a time; keep it only when it earns its cost. |
| Population and nontransitivity study | 22 and 28 | Studies mixtures, restricted equilibrium, dominance, and counter-policies directly. | Held-out payoff matrix and worst represented opponent performance. |
| Uncertain opponent probabilities | 13 or 14 | Compares regret or robust expectations without treating one posterior as exact. | Same candidates and equal computation, with model mismatch cases. |
| Bounded-rationality study | 19, then 20 if warranted | Tests which computation decisions improve practical outcomes under a clock. | Fixed-budget baseline, time spent, decision changes, and long-game reliability. |
| Alternative search research | 29, 30, or 31 as separate versions | Allows a focused architecture comparison. | Equal wall-clock budget, tactical traps, memory, and uncertainty about small result differences. |

There is no measured basis for claiming that design 37 beats design 1. The proposed order makes that hypothesis testable. If modeling costs more strength than it adds, retain the simpler search. A negative result is still useful evidence about bounded rationality and short-horizon adaptation.

### Coverage of the individual strategy catalogue

Part B contains 42 numbered entries. Every family has a place in the combinations above:

| Earlier entries | Where they appear |
|---|---|
| 1: minimax/negamax | Core and designs 1-28, 33-37 |
| 2-6: Bayesian types, expectation, M*, quantal response, conservative exploitation | Designs 10-12, 14-18, 23, 37 |
| 7: minimax regret | Designs 13 and 27 |
| 8: seeded mixtures | Designs 15, 21-25, 37 |
| 9-12: Nash portfolio, fictitious play, EXP3, Thompson sampling | Designs 22-28 |
| 13: series utility | Design 36, conditional on available context |
| 14-15: metareasoning and information-seeking | Designs 16, 19-20, 32, 37 |
| 16-17: population methods, dominance, nontransitivity | Designs 22 and 28 |
| 18: practical difficulty | Designs 17-18 |
| 19-23: alpha-beta, deepening, quiescence, transpositions, ordering | Core, including design 1 |
| 24-26: PVS, aspiration, MTD(f) | Designs 2-3 |
| 27-31: LMR, null move, futility, SEE, extensions | Designs 4-6 and 8 |
| 32-33: phase-aware and incremental evaluation | Design 7 |
| 34-36: endgames, draws, timing/fallback | Designs 8-9, 19-20, 35, 37 |
| 37-38: MCTS and implicit minimax | Designs 29-30 |
| 39-41: proof search, B*/conspiracy, UBFM | Designs 8, 30-32 |
| 42: TD adaptation | Design 33 |

### Primary sources and local references

These sources establish constituent methods. They do not validate all 37 proposed compositions or their performance in this tournament.

- S1: [Student Guide](https://jiahe-zhang-t.github.io/chess-tournament/materials/guide.pdf), especially sections 9-10, and [Public Competition Rules](https://jiahe-zhang-t.github.io/chess-tournament/materials/rules.pdf).
- S2: Reinefeld, Schaeffer, and Marsland, [Information Acquisition in Minimal Window Search](https://www.ijcai.org/Proceedings/85-2/Papers/073.pdf).
- S3: Plaat, [MTD(f)](https://people.csail.mit.edu/plaat/mtdf.html).
- S4: [Stockfish search source](https://raw.githubusercontent.com/official-stockfish/Stockfish/master/src/search.cpp), [SEE source](https://raw.githubusercontent.com/official-stockfish/Stockfish/master/src/position.cpp), and Heinz, [Extended Futility Pruning](https://journals.sagepub.com/doi/10.3233/ICG-1998-21202). Sources illustrate techniques; using an external engine remains prohibited.
- S5: David-Tabibi and Netanyahu, [Verified Null-Move Pruning](https://arxiv.org/abs/0808.1125).
- S6: [CPW evaluator](https://raw.githubusercontent.com/nescitus/cpw-engine/master/eval.cpp) and [Sunfish source](https://raw.githubusercontent.com/thomasahle/sunfish/master/sunfish.py), illustrating phase interpolation and incremental scoring.
- S7: Breuker, [Memory versus Search in Games](https://project.dke.maastrichtuniversity.nl/games/files/phd/Breuker_thesis.pdf), including mating proof search.
- S8: [python-chess core documentation](https://python-chess.readthedocs.io/en/latest/core.html).
- S9: Ganzfried and Sun, [Bayesian Opponent Exploitation in Imperfect-Information Games](https://arxiv.org/abs/1603.03491).
- S10: Johanson, Zinkevich, and Bowling, [Computing Robust Counter-Strategies](https://proceedings.neurips.cc/paper/2007/file/6e7b33fdea3adc80ebd648fffb665bb8-Paper.pdf); Ganzfried and Sandholm, [Safe Opponent Exploitation](https://www.cs.cmu.edu/~sandholm/safeExploitation.ec12.pdf).
- S11: McKelvey and Palfrey, [Quantal Response Equilibria for Normal Form Games](https://econweb.ucsd.edu/~jandreoni/Econ264/papers/McKelvey%20Palfrey%20GEB%201995.pdf).
- S12: Carmel and Markovitch, [Incorporating Opponent Models into Adversary Search](https://csaws.cs.technion.ac.il/~shaulm/papers/pdf/Carmel-Markovitch-aaai1996.pdf).
- S13: Halpern and Leung, [Minimizing Regret in Dynamic Decision Problems](https://www.cs.cornell.edu/info/people/halpern/papers/dmwer.pdf).
- S14: Russo and colleagues, [A Tutorial on Thompson Sampling](https://arxiv.org/html/1707.02038).
- S15: Russell and Wefald, [On Optimal Game-Tree Search using Rational Meta-Reasoning](https://ijcai.org/proceedings/1989/53).
- S16: Lanctot and colleagues, [A Unified Game-Theoretic Approach to Multiagent Reinforcement Learning](https://arxiv.org/abs/1711.00832); Wellman, Tuyls, and Greenwald, [Empirical Game-Theoretic Analysis: A Survey](https://arxiv.org/abs/2403.04018).
- S17: Auer and colleagues, [The Nonstochastic Multiarmed Bandit Problem](https://homepages.math.uic.edu/~lreyzin/papers/auer02.pdf); Arora, Dekel, and Tewari, [Online Bandit Learning against an Adaptive Adversary](https://arxiv.org/abs/1206.6400).
- S18: Fudenberg and Levine, [Consistency and Cautious Fictitious Play](https://www.sciencedirect.com/science/article/pii/0165188994008194).
- S19: Lanctot and colleagues, [Monte Carlo Tree Search with Heuristic Evaluations using Implicit Minimax Backups](https://arxiv.org/abs/1406.0486).
- S20: Ramanujan, Sabharwal, and Selman, [On Adversarial Search Spaces and Sampling-Based Planning](https://www.cs.cornell.edu/~raghu/Raghuram_Ramanujan_files/icaps10.pdf).
- S21: Cohen-Solal, [Completeness of Unbounded Best-First Minimax and Descent Minimax](https://arxiv.org/html/2603.24572v1), March 2026.
- S22: Berliner, [The B* Tree Search Algorithm: A Best-First Proof Procedure](https://www.sciencedirect.com/science/article/pii/0004370279900031); McAllester and Yuret, [Alpha-Beta-Conspiracy Search](https://www2.denizyuret.com/bib/mcallester/McAllester2002/abc02.pdf).
- S23: Tesauro, [Practical Issues in Temporal Difference Learning](https://research.ibm.com/publications/practical-issues-in-temporal-difference-learning).
- S24: Shiqian Ma, [Dynamic Programming Examples](https://www1.se.cuhk.edu.hk/~seem3470/Handouts/3-more-examples-DP-alg), chess match examples.

## Part D: methodological notes

The following notes preserve the detailed source caveats and short-series learning analysis from the first research. Proposed chess adaptations are distinguished from published guarantees.

### Bayesian opponent types

Ganzfried and Sun study posterior opponent models and best responses under Dirichlet and uniform priors. Their exact results concern specified classes of imperfect-information games. They do not establish that a small Bayesian classifier can identify a chess agent within a few games. [Bayesian Opponent Exploitation in Imperfect-Information Games](https://arxiv.org/abs/1603.03491).

A feasible adaptation is a fixed set of behavioral hypotheses, such as shallow material play, aggressive king attacks, or stronger tactical search. For each observed move, compare its likelihood under each hypothesis and update `p(type | history)`. Obtain likelihoods from cheap, explicitly defined features or a small shared search. Give each move nonzero likelihood to avoid eliminating a type after one unexpected action. Store only the posterior and sufficient statistics in allowed match memory.

Several moves from one game share a position trajectory and should not be treated as independent replications of a stable opponent. A low temperature or overconfident prior can manufacture certainty. Posterior uncertainty should keep exploitation small. The likelihood models and confidence rule are proposals requiring validation; the cited paper does not validate these chess features.

### Restricted Nash response and bounded exploitation

Johanson, Zinkevich, and Bowling compute counter-strategies by solving a modified game that balances exploitation of a suspected opponent tendency against worst-case performance. Their experiments use two-player Texas Hold'em. The author's publication page also warns that estimating a model from sparse observations can make the original frequentist approach ineffective. [Computing Robust Counter-Strategies](https://proceedings.neurips.cc/paper/2007/file/6e7b33fdea3adc80ebd648fffb665bb8-Paper.pdf), [author's discussion](https://www.johanson.ca/publications/poker/2007-nips-rnash/2007-nips-rnash.html).

An implementable approximation is to retain root moves whose completed tactical-search scores fall within a small threshold of the best score, then use opponent-weighted expected value to choose among them. Make the threshold depend on posterior confidence and match utility. Share the root search across models to avoid multiplying the whole tree.

This score threshold bounds degradation only in the agent's approximate evaluation. It does not bound true exploitability, preserve the chess game value, or implement the paper's restricted Nash response algorithm. A forced tactical refutation should override the behavioral model.

Ganzfried and Sandholm prove safe exploitation results for finitely repeated zero-sum games using equilibrium values and accounting for exploitable opponent behavior. Their safety definition guarantees the game value in expectation. [Safe Opponent Exploitation](https://www.cs.cmu.edu/~sandholm/safeExploitation.ec12.pdf). A shallow chess evaluation cannot certify that premise, so calling the approximation above "provably safe" would be incorrect.

### Empirical strategy portfolios

Lanctot and colleagues' PSRO framework estimates payoffs between policies, computes meta-strategies in a restricted empirical game, and generates approximate best responses. The paper's implementations involve reinforcement learning and experiments in gridworld and poker. [A Unified Game-Theoretic Approach to Multiagent Reinforcement Learning](https://arxiv.org/abs/1711.00832).

A small chess adaptation could define two to four complete policies with meaningful differences, estimate their color-balanced payoff matrix during permitted development, then embed a fixed mixture or small matrix. Distinct search extensions or draw preferences are more meaningful portfolio members than arbitrary random seeds. Deployment needs only a few numbers and a random draw at game start.

An equilibrium of that empirical matrix protects against represented policies under its estimated payoffs. It supplies no full-chess equilibrium claim, and excluded opponents may exploit it. Sampling error, opening selection, and asymmetric color effects can change the recommended mixture. Online PSRO, broad self-play, and best-response training are poor fits for a short callback. A precomputed matrix is useful only if the task's development rules permit those experiments and embedded constants.

### Bandits and EXP3

Auer and colleagues' EXP3 uses importance-weighted observed rewards to compete with the best fixed arm under adversarial reward sequences. For rewards in `[0, 1]`, a stated bound is at most `2.63 * sqrt(T * K * ln(K))` with the corresponding tuning. [The Nonstochastic Multiarmed Bandit Problem](https://homepages.math.uic.edu/~lreyzin/papers/auer02.pdf).

For three policies and eight games, that expression exceeds eight, the entire possible reward range. Thus the theorem gives no useful short-series assurance here. A game-level selector is computationally cheap, but exploration can consume much of a four-game series. Win/draw/loss reward fits the bounded-reward model; evaluation changes are proxy rewards and optimize a different objective.

Move-level policy switching changes subsequent chess states, so a policy's observed reward cannot simply stand in for the reward another policy would have earned from its own trajectory. Adaptive opponents also complicate the counterfactual comparison. Arora, Dekel, and Tewari distinguish standard regret from policy regret and show impossibility of sublinear policy regret against unrestricted adaptive adversaries. [Online Bandit Learning against an Adaptive Adversary](https://arxiv.org/abs/1206.6400).

Use EXP3 as an experimental game-level baseline, with a very small portfolio. Do not describe its asymptotic theorem as evidence that it learns the right policy in four to eight games.

### Thompson sampling

Agrawal and Goyal prove expected regret bounds for Thompson sampling in stochastic bandit models. Russo and colleagues explain posterior sampling and its dependence on the chosen model. [Analysis of Thompson Sampling for the Multi-armed Bandit Problem](https://proceedings.mlr.press/v23/agrawal12.html), [A Tutorial on Thompson Sampling](https://web.stanford.edu/~bvr/pubs/TS_Tutorial_FnT.pdf).

A small game-level portfolio can sample each policy's outcome model and select the policy with the highest sampled utility. A Dirichlet distribution over win/draw/loss outcomes preserves the draw category; treating a draw as half a Bernoulli success is a heuristic pseudo-update unless a suitable likelihood is justified. Alternatively, sample an opponent type from the Bayesian posterior, then select a response. That is posterior sampling over a specified type model, with different assumptions from the elementary independent-arm bandit analysis.

With four to eight games, the prior can dominate the result. Opponent adaptation, color changes, and policy-dependent state distributions undermine a stationary-arm interpretation. Thompson sampling is cheap enough to test, but the cited regret bounds do not ensure useful learning in this series length.

### Minimax regret across opponent scenarios

Halpern and Leung distinguish maximin payoff from minimax regret and analyze complications caused by changing the menu of available decisions in sequential problems. [Minimizing Regret in Dynamic Decision Problems](https://www.cs.cornell.edu/info/people/halpern/papers/dmwer.pdf).

For root candidates `a` and opponent scenarios `theta`, form an approximate payoff table `U[a, theta]`. A small decision rule is:

```text
regret[a, theta] = max_b U[b, theta] - U[a, theta]
choose a minimizing max_theta regret[a, theta]
```

This can avoid committing to a precise prior when several opponent types remain plausible. Its result depends on the candidate menu and scenario coverage. A poor scenario or inaccurate evaluation can dominate the maximum. Recompute consistently at each position and treat the table as a local approximation; it is not full-game minimax regret. The arithmetic is cheap, while generating credible payoff entries may consume substantial search time.

### Risk and finite-series utility

Shiqian Ma's course handout gives two-game and N-game chess-match examples using dynamic programming over match state and playing style. The examples assume known outcome probabilities for stylized risky and timid policies. They establish how a match objective can change the preferred policy, not how to infer chess outcome probabilities. [Dynamic Programming Examples, sections 6 and 7](https://www1.se.cuhk.edu.hk/~seem3470/Handouts/3-more-examples-DP-alg).

A tiny recurrence over remaining games and score difference can maximize advancement probability when those quantities and tie rules are known. With policy-specific probabilities `pW`, `pD`, and `pL`, choose the policy maximizing the probability-weighted continuation values. In a final game, a draw that clinches advancement can be more useful than a higher-variance line; a must-win state can reverse the preference.

The callback must supply, or allowed match history must establish, the required state. Do not infer league rank, future opponents, or unseen standings. Extra playoff pairs require the actual stopping and tie rules; an arbitrary fixed horizon is a different objective. Calibration of win/draw/loss probabilities is a major limitation. Centipawns alone are not a calibrated three-outcome model.

### CFR: theoretical applicability and practical limits

Zinkevich and colleagues show that minimizing counterfactual regret bounds overall regret, and that self-play can compute approximate Nash equilibria. Their algorithm maintains action regrets at information sets and demonstrates large poker abstractions. [Regret Minimization in Games with Incomplete Information](https://proceedings.neurips.cc/paper/2007/file/08d98638c6fcd194a4b1e6992063e944-Paper.pdf).

Perfect-information chess has singleton information sets when the full legal history is represented. CFR is therefore not excluded on information-structure grounds. Its repeated traversal, regret storage, and convergence burden offer no demonstrated advantage for full chess under this callback budget. Applying regret matching to a few root moves with heuristic leaf scores solves an approximate local problem and inherits no full-chess convergence guarantee. A tiny policy matrix can use regret matching during development, but that is much smaller than solving chess with CFR.

### MCTS with implicit minimax and tactical proof search

Lanctot and colleagues retain separate rollout estimates and heuristic minimax values, then combine them to guide MCTS simulations. They report gains in Kalah, Breakthrough, and Lines of Action. [Monte Carlo Tree Search with Heuristic Evaluations using Implicit Minimax Backups](https://arxiv.org/abs/1406.0486). These experiments do not show superiority in chess.

Ramanujan, Sabharwal, and Selman examine shallow traps in chess and show cases where UCT misvalues them while spending simulations on deeper continuations. [On Adversarial Search Spaces and Sampling-Based Planning](https://www.cs.cornell.edu/~raghu/Raghuram_Ramanujan_files/icaps10.pdf). A hybrid chess experiment should retain explicit tactical checks and compare equal wall-clock budgets. Random rollout depth or asymptotic consistency is insufficient evidence of tactical reliability.

Breuker's thesis includes the coauthored work on applying proof-number search to mating problems. The algorithm searches an AND/OR tree for a defined binary goal and tracks proof and disproof effort. [Memory versus Search in Games, chapter 3](https://project.dke.maastrichtuniversity.nl/games/files/phd/Breuker_thesis.pdf).

A tightly budgeted mating solver is a plausible specialized addition. It must account for every legal defense before claiming a proof. Restricting the attack side to checks can find a valid mate if a complete proof succeeds, but failure establishes only that this restricted attempt failed. Repetition, draw rules, and transpositions require careful handling; a plain position hash can lose relevant history. Cap nodes and memory, and return the completed general-search move when the solver times out.

### Computation as a decision

Russell and Wefald evaluate search steps by their expected effect on the eventual move decision, including computation cost. Their game-tree algorithm uses assumptions whose limits they discuss and reports experiments in Othello. [On Optimal Game-Tree Search using Rational Meta-Reasoning](https://www.ijcai.org/Proceedings/89-1/Papers/053.pdf). Hay and colleagues distinguish computation selection, where only the final action earns reward, from ordinary cumulative-reward bandits. [Selecting Computations: Theory and Applications](https://arxiv.org/abs/1408.2048).

A practical proposal is to allocate a small extra budget when top root candidates are close and unstable across completed iterations, and stop early when the decision is stable. An extension may compare the value of refining an opponent model, checking a possible mating line, or deepening the main search. This needs calibration and a hard deadline; computing an elaborate value-of-computation model can cost more than it saves. No cited result establishes an optimal allocation for this Python chess agent.

### Validation priorities

Keep the tactical baseline fixed while testing one addition at a time. Record illegal moves, callback failures, clock losses, completed search depth, and paired game results. Separate openings and opponent variants used for choosing parameters from those used for reporting results. Color-balanced short matches reduce one source of bias, but four or eight games still give weak evidence of small strength changes.

The first experiments should compare a fixed baseline with confidence-limited Bayesian root selection, then test match utility where observable. Portfolio mixtures, minimax regret, and tactical proof search deserve separate ablations. Full CFR, online PSRO, and unrestricted rollout search require stronger evidence before taking time from tactical search.
