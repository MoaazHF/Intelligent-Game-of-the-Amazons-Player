# An Intelligent Game of the Amazons Player

AI310 / CS361 Artificial Intelligence, Fall 2026-2027, Project 7

| Member | Part |
|---|---|
| Moaaz | Game engine (`game_state.py`) |
| Alaa | Tests, random player, terminal play (`tests/`, `play.py`) |
| Hazem | Search: Minimax, Alpha-Beta, iterative deepening (`search.py`) |
| Marwan | Evaluation function (`evaluate.py`) |
| Mohammed | Move ordering and experiments (`ordering.py`, `experiments.py`) |
| Abdelrahman | Graphical interface and report assembly (`gui.py`) |

Repository: https://github.com/MoaazHF/Intelligent-Game-of-the-Amazons-Player

---

## 1. Project idea and problem definition

The Game of the Amazons is a two-player board game on a 10×10 board. Each player has four amazons. A turn has two parts: one amazon moves like a chess queen (any distance in one of eight directions, without passing over a piece or an arrow), then it shoots an arrow, also like a queen, from the square where it landed. The arrow stays on its square for the rest of the game and blocks it. White moves first. A player who has no legal move on their turn loses. There are no draws.

Every turn removes one square from play, so a game lasts at most 92 turns. The difficulty is the number of moves: the start position has 2,176 legal moves, against 20 in chess. A plain Minimax search cannot look far ahead with that many moves per turn.

The aim of the project is a program that plays Amazons against a human or against itself. The problem is to choose, within a time limit, the move that leaves the player best off when the opponent also plays well. The program solves it with Minimax or Alpha-Beta search and two heuristics based on territory and mobility.

## 2. Main functionalities

| Function | Where |
|---|---|
| Human, AI or random player on each side | `gui.py` (player menus), `play.py` |
| Minimax or Alpha-Beta, and H1 or H2, chosen separately for each side | `gui.py` (algorithm and heuristic menus) |
| Three difficulty levels, adjustable time limit and search depth | `levels_config.py`, `gui.py`, `play.py --time` |
| Legal-move highlighting | `board_view.py`: dots for destinations, crosses for arrow squares |
| Check of typed settings: a value that is not a number in range is replaced by the default, with a message | `gui.py` |
| New game, End game, game-over detection and result banner | `gui.py`, `GameState.is_over()` |
| Move list: move (`d1-d7/g7`), algorithm, heuristic, depth, nodes and time | `gui.py` |
| "AI thinking" window that draws the search tree | `think_view.py` |
| Experiments with data and charts | `experiments.py`, `results/` |

![Main window during an AI vs AI game](screenshots/gui-game.png)

| Choosing a destination | Choosing the arrow square |
|---|---|
| ![Dots mark the squares the amazon can reach](screenshots/gui-move-amazon.png) | ![Crosses mark the squares the arrow can reach](screenshots/gui-shoot-arrow.png) |

The interface stays responsive while the AI thinks: the search runs in a worker thread on a copy of the game state, and the main window picks up the result from a queue.

## 3. Similar applications

| Application | Platform | AI method | Notes |
|---|---|---|---|
| playstrategy.org | Web site | None (play between people) | Used to learn the rules and to check our move generation by hand |
| Little Golem | Web site, turn-based | None (play between people) | Games last days; each player moves when convenient |
| Invader (R. Lorentz) | Desktop program | Alpha-Beta with selective search, later Monte-Carlo tree search | Subject of papers 3 and 6 below |
| Amazong (J. Lieberum) | Desktop program | Alpha-Beta with a detailed territory evaluation | Its evaluation is described in paper 4 |
| Arrow (M. Müller) | Desktop program | Alpha-Beta search | Research program from the University of Alberta |
| This project | Python, desktop (tkinter) and terminal | Minimax and Alpha-Beta with two territory heuristics | Full-width search; teaching scale, not tournament strength |

The strong programs differ from ours mainly in search width: they examine only a selected part of the moves at each node (papers 2 and 3), or replace full search by Monte-Carlo playouts (papers 5 and 6). Our search is full-width, which keeps it exact but limits its depth (section 6.11).

## 4. Literature review

**[1] Knuth and Moore (1975), An Analysis of Alpha-Beta Pruning.** The paper gives a formal definition of the alpha-beta procedure in its negamax form and proves that it returns the same value as full Minimax. Its main result is the cost in the best case: with perfect move ordering, a tree of branching factor b and depth d needs about b^⌈d/2⌉ + b^⌊d/2⌋ − 1 leaf evaluations instead of b^d. Alpha-Beta can therefore search about twice as deep as Minimax in the same time, but only when good moves are searched first. This is the reason for our move-ordering module, and experiment 2 measures the effect.

**[2] Hensgens (2001), A Knowledge-Based Approach of the Game of Amazons.** This MSc thesis describes the program ANKY. It analyses the complexity of Amazons and tests known search techniques under its very large branching factor. The history heuristic, killer moves and principal variation search did not help, because the program has to use a narrow selective search. What worked was a selective search combined with sorting moves by the evaluation function, together with a new "relative territory" evaluator that builds on Kotani's territory function. ANKY took part in the Computer Olympiad in 2000 and 2001 and solved Amazons on the 4×4 and 5×5 boards. For our project the thesis confirms territory as the main evaluation feature and shows why move ordering matters.

**[3] Avetisyan and Lorentz (2002), Selective Search in an Amazons Program.** The paper studies forward pruning in the program Invader: at each node only the most promising moves, chosen by a cheap estimate, are searched further. The time saved lets the program search deeper along the lines that matter. The paper shows that a well-tuned selective search plays better than a full-width search under the same time. Section 6.11 shows the problem it addresses: our full-width search reaches only depth 1 at the start position.

**[4] Lieberum (2005), An Evaluation Function for the Game of Amazons.** The paper presents the evaluation used in the program Amazong. It measures territory with two distance measures, the number of queen moves and the number of king moves needed to reach each square, and adds mobility terms that describe how free each amazon is. The weights of these terms change with the stage of the game: mobility matters more in the opening, territory more as the board fills. Our two heuristics are a reduced version of this design: H1 uses the queen-move distance, H2 the king-move distance, and both add a simple mobility count with fixed weights.

**[5] Kloetzer, Iida and Bouzy (2007), The Monte-Carlo Approach in Amazons.** The authors apply Monte-Carlo methods to Amazons: a move is scored by playing many random games from the position. Plain random playouts give weak play in Amazons. Results improve when domain knowledge is added, for example by stopping playouts early and scoring the position with an evaluation function. The paper shows that Monte-Carlo methods become competitive in Amazons only when combined with a good evaluation.

**[6] Lorentz (2008), Amazons Discover Monte-Carlo.** Lorentz rebuilt Invader around Monte-Carlo tree search (UCT). Each playout runs for a small, fixed number of moves and then the evaluation function scores the position. The Monte-Carlo version beat the earlier Alpha-Beta version of the same program. Papers 5 and 6 show strong Amazons programs moving from Alpha-Beta to Monte-Carlo methods. This project uses Alpha-Beta, the method the course covers.

## 5. Dataset

The program searches instead of learning, so it needs no labelled dataset. Two kinds of data are used:

1. Test positions. `make_positions` in `experiments.py` plays random moves from the start position and keeps the position as soon as the side to move has between 15 and 40 legal moves. The random seed is fixed (361), so every run and every experiment uses the same positions.
2. Game records. Every game played in experiments 4 and 5 is saved move by move in `results/csvs/games_exp4.csv` and `results/csvs/games_exp5.csv` with the columns `game_id, move_number, colour, from_cell, to_cell, arrow_cell`.

Hand-made positions in `tests/test_evaluate.py` are used to check the evaluation function against values computed by hand.

## 6. Algorithms and experiment results

### 6.1 Problem representation: states, actions and state space

Amazons is a two-player, zero-sum game with perfect information and no chance. It is modelled as a search problem with the following parts.

| Part | Definition | In the code |
|---|---|---|
| State | The contents of the 100 squares (empty, white, black or arrow) and the player to move | `GameState.cells`, `GameState.turn` |
| Initial state | Four white amazons on a4, d1, g1, j4; four black amazons on a7, d10, g10, j7; no arrows; White to move | `GameState()` |
| Action | A triple (from, to, arrow): an amazon of the player to move slides from *from* to *to*, then its arrow lands on *arrow* | tuple `(from_cell, to_cell, arrow_cell)` |
| Legal actions | Every triple where both the amazon and the arrow travel in a straight line over empty squares; the square the amazon left counts as empty | `legal_moves()` |
| Transition | Move the amazon, block the arrow square, pass the turn | `make(move)`; reversed by `unmake(move)` |
| Terminal test | The player to move has no legal action | `is_over()` |
| Utility | Win or loss for the AI: +1,000,000 or −1,000,000, adjusted by depth so that faster wins are preferred | `_Searcher._terminal` |

For example, the action `d1-d7/g7` moves the amazon from d1 to d7 and blocks g7.

**Size of the state space.** The four white amazons can be placed in C(100, 4) ways, and then the four black ones in C(96, 4) ways. Each of the other 92 squares is empty or holds an arrow [2]:

`C(100, 4) × C(96, 4) × 2^92 ≈ 6.45 × 10^40`

This is an upper estimate: some of these positions cannot occur in a real game. The player to move is not counted.

**Size of the game tree.** Hensgens [2] measured an average of 374 legal moves for the first player and 299 for the second, and an average game length of 84 turns:

`374^42 × 299^42 ≈ 1.09 × 10^212`

| Measure | Value | Source |
|---|---|---|
| Legal moves at the start | 2,176 | our `legal_moves()` and [2] |
| Average legal moves, first / second player | 374 / 299 | [2] |
| Average game length | 84 turns | [2] |
| Longest possible game | 92 turns, one per empty square at the start | rules |

A complete search is impossible at this size. The program therefore searches to a limited depth and scores the positions it reaches with a heuristic.

### 6.2 Game engine

The board is a list of 100 integers (`cell = row * 10 + col`) with the values `EMPTY, WHITE, BLACK, ARROW = 0, 1, 2, 3`. A move is a tuple `(from_cell, to_cell, arrow_cell)`.

- `RAYS[cell]` holds, for each of the eight directions, the list of cells from `cell` to the board edge. Move generation walks these lists and stops at the first occupied square, with no bounds checks.
- Move generation: for each amazon of the side to move, the amazon is lifted from its square, every reachable destination is listed, and from each destination every reachable arrow square is listed. Lifting the amazon first is required by the rules: the arrow may pass over or land on the square the amazon has just left. The start position gives 2,176 moves, the known correct number.
- The search applies a move in place and takes it back after the recursive call (backtracking), so the state is never copied. `unmake` clears the arrow before it moves the amazon back, because the arrow may lie on the amazon's original square.
- A player has a legal move exactly when one of their amazons has an empty neighbouring square: it can step there and shoot back to where it stood. `is_over()` therefore checks at most 32 squares instead of generating all moves.

![Engine flowcharts](diagrams/engine-legal-moves-make-unmake.svg)

### 6.3 Heuristic 1 (H1): queen-move territory

`evaluate_h1(state, color)` scores a position from the point of view of `color`:

`H1 = 1.0 × queen territory + 0.2 × mobility`

- Territory: a breadth-first search starts from all four amazons of one side at the same time, where one step is one queen move. It gives, for every empty square, the least number of queen moves that side needs to reach it. The same is done for the other side. A square belongs to the side that needs fewer moves; a tie belongs to nobody. Territory is our squares minus the opponent's.
- Mobility: the number of squares our amazons can reach in one queen move, minus the opponent's.

**Reasoning.** Amazons move like queens, so this distance counts real turns: a square belongs to the side that can get there in fewer turns.

**Worked example** (two amazons per side, to keep the figure readable):

![Territory with queen moves, worked example](diagrams/territory-bfs-example.svg)

White owns 32 squares and Black 24, so territory is 8. Mobility is 45 − 35 = 10. H1 = 1.0 × 8 + 0.2 × 10 = **10**.

### 6.4 Heuristic 2 (H2): king-move territory

`evaluate_h2(state, color)` uses the same formula with a different distance:

`H2 = 1.0 × king territory + 0.2 × mobility`

One step of the breadth-first search is one king move, that is, one square in any direction. The two heuristics differ only in this step, so any difference in the results comes from the distance measure. Both measures are described by Lieberum [4].

**Reasoning.** The king distance measures how close an amazon is on the board. A square at the far end of an open line is one step away in H1, although a single arrow can cut that line. In H2 it stays far away.

**Worked example**, on the same position as H1:

| | White's squares | Black's squares | Ties | Territory | Mobility | Score for White |
|---|---|---|---|---|---|---|
| H1 | 32 | 24 | 32 | 8 | 10 | 10 |
| H2 | 41 | 39 | 8 | 2 | 10 | 4 |

The heuristics can disagree about one square. White reaches a9 in 1 queen move and Black in 2, so H1 gives a9 to White. In king moves White needs 4 and Black 3, so H2 gives it to Black. H2 also has fewer ties, because king distances take more different values.

Both heuristics score the start position 0, and the score for one side is always the negative of the score for the other. The tests in `tests/test_evaluate.py` check both properties.

### 6.5 Search algorithms: Minimax and Alpha-Beta

`search.py` searches the game tree to a fixed depth. MAX levels are the AI's turns and MIN levels are the opponent's. At depth 0 the position is scored by a heuristic (section 6.3 or 6.4); a position with no legal move is scored as a win or loss (±1,000,000, adjusted by depth so that faster wins are preferred). Alpha-Beta keeps the best value found so far for MAX (alpha) and for MIN (beta) and stops searching a node's remaining moves once alpha ≥ beta, because the node can no longer change the result.

![Alpha-Beta tree example](diagrams/alphabeta-tree-example.svg)

![Alpha-Beta node](diagrams/activity-alphabeta.svg)

The next four sections report Experiment 6, which runs each algorithm with each heuristic on the same 5 test positions at depths 1 to 3. Move ordering is off, so that only the algorithm and the heuristic change. Nodes and times are totals over the 5 positions.

### 6.6 Minimax with Heuristic 1

| Depth | Nodes | Time |
|---|---|---|
| 1 | 184 | 0.0 s |
| 2 | 22,626 | 3.4 s |
| 3 | 787,709 | 113.0 s |

Minimax visits every position down to the depth limit. One more level multiplies the nodes by 123 and then by 35.

### 6.7 Minimax with Heuristic 2

| Depth | Nodes | Time |
|---|---|---|
| 1 | 184 | 0.0 s |
| 2 | 22,626 | 2.5 s |
| 3 | 787,709 | 82.1 s |

The node counts are the same as with H1. Minimax skips nothing, so the heuristic changes only the scores and the time. At depth 3 the search took 27% less time with H2.

### 6.8 Alpha-Beta with Heuristic 1

| Depth | Nodes | Share of Minimax | Time | Same move and value as Minimax |
|---|---|---|---|---|
| 1 | 184 | 100% | 0.0 s | 5 of 5 |
| 2 | 9,848 | 43.5% | 1.4 s | 5 of 5 |
| 3 | 180,451 | 22.9% | 24.4 s | 5 of 5 |

**Experiment 1** is an earlier, separate run of Minimax and Alpha-Beta with H1 on the same positions. It gave the same node counts, with 110.8 s and 24.4 s at depth 3.

![Experiment 1](../results/analytics/exp1_minimax_vs_alphabeta.png)

### 6.9 Alpha-Beta with Heuristic 2

| Depth | Nodes | Share of Minimax | Time | Same move and value as Minimax |
|---|---|---|---|---|
| 1 | 184 | 100% | 0.0 s | 5 of 5 |
| 2 | 6,642 | 29.4% | 0.7 s | 5 of 5 |
| 3 | 202,629 | 25.7% | 20.3 s | 5 of 5 |

![Experiment 6: both algorithms with both heuristics](../results/analytics/exp6_heuristics_search.png)

### 6.10 Enhancement of Alpha-Beta: move ordering

`ordering.py` sorts moves by a cheap score before they are searched: moving towards the centre, landing on a square with free neighbours, and shooting the arrow next to an enemy amazon score higher; an arrow next to one's own amazon scores lower. The score needs no search, only a look at the squares around the move.

**Experiment 2: Alpha-Beta with and without move ordering** (same 5 positions).

| Depth | Nodes, no ordering | Nodes, with ordering | Ratio | Time, no ordering | Time, with ordering |
|---|---|---|---|---|---|
| 2 | 9,848 | 2,002 | 20.3% | 1.4 s | 0.3 s |
| 3 | 180,451 | 16,015 | 8.9% | 23.9 s | 1.8 s |

The value found was the same in every case. Ordering reduced the nodes searched at depth 3 by a factor of about 11, which agrees with paper [1]: pruning depends on searching the best moves first.

![Experiment 2](../results/analytics/exp2_move_ordering.png)

### 6.11 Enhancement of Alpha-Beta: iterative deepening under a time limit

`best_move(state, time_limit)` searches depth 1, then 2, then 3, and so on, each time with Alpha-Beta. (The window can run Minimax the same way, so that both can be compared under one time limit.) The best move of each finished depth is moved to the front of the list, which improves the ordering for the next depth. The deadline is checked at every node; when it passes, the unfinished depth is dropped and the move of the last finished depth is played. If even depth 1 did not finish, the best root move found so far is played.

![best_move activity diagram](diagrams/activity-best-move.svg)

**Experiment 3: depth reached per time limit.**

| Time limit | Start position (2,176 moves) | Test positions, average (min to max) |
|---|---|---|
| 0.1 s | 0 | 1.8 (1 to 2) |
| 0.25 s | 0 | 2.4 (2 to 3) |
| 0.5 s | 0 | 3.0 (2 to 4) |
| 1.0 s | 0 | 3.4 (3 to 4) |
| 2.0 s | 1 | 3.4 (3 to 4) |

With 15 to 40 moves per position the search reaches depth 3 to 4 within one second. At the start position, even depth 1 needs about 2 seconds, because every one of the 2,176 moves must be generated, ordered and evaluated. This is the cost of a full-width search in Amazons, and the reason strong programs use selective search (papers [2] and [3]).

![Experiment 3](../results/analytics/exp3_iterative_deepening.png)

### 6.12 Playing strength and weights

These experiments use H1.

**Experiment 4: win rate.** The AI (H1, 0.3 s per move) played 10 games against each opponent, alternating colours.

| Opponent | Games | AI win rate |
|---|---|---|
| Random player | 10 | 100% |
| Depth-1 greedy player (best evaluation after one move, no time limit) | 10 | 100% |

The ten games against the random player are all different. The AI and the greedy player almost always answer a position the same way, so the ten greedy games contain only two different games, one per colour. The second row therefore shows that the AI won with both colours; it is not a measured win rate.

![Experiment 4](../results/analytics/exp4_win_rate.png)

**Experiment 5: evaluation weights.** The AI played 10 games against the depth-1 greedy player with each weight setting.

| Weights (W1 territory, W2 mobility) | Games | AI win rate |
|---|---|---|
| Territory only (1, 0) | 10 | 100% |
| Mobility only (0, 1) | 10 | 0% |
| Both (1, 0.2), the values used in `evaluate.py` | 10 | 100% |

For the reason given above, the ten games per setting contain only 2, 4 and 3 different games. Within this limit, territory was the decisive term: with mobility alone, the deeper search lost every game to a one-move player that uses territory. Keeping amazons free to move does not stop the opponent from walling off larger regions. The test cannot separate "territory only" from "both".

![Experiment 5](../results/analytics/exp5_weights.png)

## 7. Discussion and analysis

### 7.1 Effect of Alpha-Beta pruning

Alpha-Beta returned the same move and value as Minimax in all 30 searches, as the theory requires [1]. The saving grows with depth: none at depth 1, where no branch can be skipped, and 74% to 77% of the nodes at depth 3.

The two trees below come from the "AI thinking" window. They show one position with 34 legal moves, searched to depth 2 with H1.

![Minimax tree: every move is searched](screenshots/thinking-minimax.png)

![Alpha-Beta tree: a double slash marks the skipped moves](screenshots/thinking-alphabeta.png)

Both choose `d10-c9/c8` with the value −20.2. Minimax needed 3,033 nodes and Alpha-Beta with move ordering 215. In the branch `i5-j6/i5`, Black's first reply already scores −21.0, which is worse for White than the −20.2 it has, so the other 86 replies are skipped.

### 7.2 Effect of the heuristics

| Question | Finding at depth 3 |
|---|---|
| Does the heuristic change Minimax's nodes? | No: 787,709 with both |
| Does it change Alpha-Beta's nodes? | Yes: 180,451 with H1, 202,629 with H2 |
| Which is cheaper to compute? | H2: Minimax took 104 µs per node, against 143 µs with H1 |
| Do they choose the same move? | In 11 of the 15 searches over all depths |

These times cover the whole search, including move generation. H2 is cheaper because a king looks at one square in each direction, while a queen walks the whole line.

Pruning depends on the scores, so the heuristic affects Alpha-Beta, but neither heuristic prunes better in every case:

| Alpha-Beta nodes as a share of Minimax, depth 3 | Pos. 0 | Pos. 1 | Pos. 2 | Pos. 3 | Pos. 4 | Total |
|---|---|---|---|---|---|---|
| H1 | 16% | 49% | 16% | 7% | 17% | 22.9% |
| H2 | 13% | 57% | 16% | 7% | 20% | 25.7% |

At depth 2 H2 visited fewer nodes in total, and at depth 3 slightly more. Although H2 visited more nodes at depth 3, Alpha-Beta still finished sooner with it (20.3 s against 24.4 s), because each evaluation costs less.

### 7.3 Effect of move ordering

Move ordering does not change the value found. It reduced Alpha-Beta with H1 from 180,451 to 16,015 nodes at depth 3. Together, pruning and ordering visit 2% of Minimax's nodes. Ordering and iterative deepening are enhancements of Alpha-Beta, not separate algorithms.

### 7.4 Limitations

- Five test positions, each with 33 to 40 legal moves, are too few to say which heuristic prunes better in general.
- The experiments compare the cost of H1 and H2, not their playing strength.
- The win rates in section 6.12 rest on few different games.
- The search is full-width. At the start position it needs about 2 seconds to finish depth 1, so it sees very little of the opening.

## 8. Analysis and design diagrams

| Diagram | File (Excalidraw source and SVG) | Owner |
|---|---|---|
| Use-case | `docs/diagrams/use-case` | Alaa |
| Class | `docs/diagrams/class-diagram` | Moaaz |
| Sequence of one turn | `docs/diagrams/sequence-one-turn` | Abdelrahman |
| Activity of `best_move` | `docs/diagrams/activity-best-move` | Hazem |
| Activity of one Alpha-Beta node | `docs/diagrams/activity-alphabeta` | Hazem |
| Search-tree example | `docs/diagrams/alphabeta-tree-example` | Hazem and Mohammed |
| Territory BFS worked example | `docs/diagrams/territory-bfs-example` | Marwan |
| Experiment pipeline | `docs/diagrams/experiment-pipeline` | Mohammed |
| Engine flowcharts | `docs/diagrams/engine-legal-moves-make-unmake` | Moaaz |

The `.excalidraw` files open at excalidraw.com (menu, Open) for editing.

![Use-case diagram](diagrams/use-case.svg)

![Class diagram](diagrams/class-diagram.svg)

![Sequence diagram](diagrams/sequence-one-turn.svg)

![Experiment pipeline](diagrams/experiment-pipeline.svg)

## 9. Testing

`pytest` runs 65 tests in five files.

| File | What it checks |
|---|---|
| `tests/test_game_state.py` | 2,176 moves at the start; `unmake` restores the board for every start move; the arrow may land on the vacated square; pieces block amazons and arrows; game-over detection; 50 random games with only legal moves (every move is in the legal list, the source holds the mover's amazon, the target and arrow squares are empty, at most 92 moves, one arrow per move); board notation |
| `tests/test_evaluate.py` | Mobility, queen distances (H1) and king distances (H2) on hand-made positions; H1 and H2 give different scores; a trapped amazon gives the exact expected score; the start position scores 0; the score for one side equals minus the score for the other |
| `tests/test_search.py` | Alpha-Beta returns the same move and value as Minimax, with H1 and with H2; it searches fewer nodes; ordering searches fewer nodes; the state is restored after a search; the time limit is kept; a forced win is found |
| `tests/test_levels.py` | Each difficulty level reaches the search; the AI plays with the chosen algorithm and heuristic; wrong input falls back to the default; End game stops a running search and New game restarts play |
| `tests/test_think_view.py` | The recorded search tree matches the real search for both algorithms, and recording it does not change the result |

## 10. Development platform

| Item | Used |
|---|---|
| Language | Python 3.12 |
| Libraries | Standard library (`collections.deque`, `time`, `threading`, `queue`, `tkinter`); `pytest` 7.4 for tests; `matplotlib` 3.6 for charts |
| Operating system | Ubuntu 24.04 LTS (the code runs on any system with Python 3.11 or later and tkinter) |
| IDE | Visual Studio Code |
| Version control | Git and GitHub, one branch per member, pull requests reviewed before merging |
| Diagrams | Excalidraw |

Run:

Setup differs by operating system (on Ubuntu the command is `python3`, on Windows `py`); the README gives the steps for each. After the virtual environment is active:

```
python src/main.py               # window
python src/play.py human ai      # terminal; players: human, ai, random
python src/experiments.py        # all experiments, output in results/
python -m pytest                 # tests
```

## References

1. D. E. Knuth and R. W. Moore, "An Analysis of Alpha-Beta Pruning", *Artificial Intelligence*, vol. 6, no. 4, pp. 293-326, 1975.
2. P. P. L. M. Hensgens, *A Knowledge-based Approach of the Game of Amazons*, MSc thesis CS 01-09, Universiteit Maastricht, 2001.
3. H. Avetisyan and R. J. Lorentz, "Selective Search in an Amazons Program", in *Computers and Games 2002*, LNCS 2883, Springer, 2003.
4. J. Lieberum, "An Evaluation Function for the Game of Amazons", *Theoretical Computer Science*, vol. 349, no. 2, pp. 230-244, 2005.
5. J. Kloetzer, H. Iida and B. Bouzy, "The Monte-Carlo Approach in Amazons", in *Proceedings of the Computer Games Workshop 2007*, Amsterdam, 2007.
6. R. J. Lorentz, "Amazons Discover Monte-Carlo", in *Computers and Games 2008*, LNCS 5131, Springer, 2008.
7. PlayStrategy, Amazons variant: https://playstrategy.org/variant/amazons
8. Little Golem: https://www.littlegolem.net
