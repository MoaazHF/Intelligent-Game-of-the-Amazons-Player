# Intelligent Game of the Amazons Player

A Python program that plays the Game of the Amazons using Minimax and Alpha-Beta search with two territory heuristics. It also displays its search tree during play.

AI310 / CS361 Artificial Intelligence, Fall 2026-2027, Project 7

![An AI against AI game: Alpha-Beta with H1 plays White, Minimax with H2 plays Black](docs/screenshots/gui-game.png)

## Contents

1. [The game](#the-game)
2. [Features](#features)
3. [Getting started](#getting-started)
4. [Results](#results)
5. [How the brain thinks](#how-the-brain-thinks)
6. [Project structure](#project-structure)
7. [Team](#team)
8. [Documentation and references](#documentation-and-references)

## The game

Two players, 10×10 board, four amazons each. White moves first. Each turn has two parts:

| 1. Move an amazon | 2. Shoot an arrow |
|---|---|
| ![Dots mark the squares the selected amazon can reach](docs/screenshots/gui-move-amazon.png) | ![Crosses mark the squares the arrow can reach](docs/screenshots/gui-shoot-arrow.png) |
| The amazon moves like a chess queen. Dots mark its possible squares. | It then shoots an arrow, which also travels like a queen. Crosses mark the possible targets. |

The arrow blocks its square permanently and is drawn as a sword. A player with no legal move loses; draws are impossible.

The main difficulty is the number of moves: 2,176 at the start, compared with 20 in chess.

## Features

- Human, AI or random player for each side
- Separate algorithm (Minimax or Alpha-Beta) and heuristic (H1 or H2) for White and Black
- Three difficulty levels, with adjustable time limit and search depth
- Move list with algorithm, heuristic, depth, nodes and time for each AI move
- "AI thinking" window that displays the search tree
- Terminal version
- Six experiments and an H1 against H2 match, with saved data
- 70 automated tests

## Getting started

Requirements: Python 3.11 or later, with tkinter.

Ubuntu:

```
sudo apt install python3-tk python3-venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell (tkinter is included in the python.org installer):

```
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run, with the environment active:

```
python src/main.py               # game window
python src/play.py human ai      # terminal; players: human, ai, random
python src/experiments.py        # six experiments: charts in results/analytics/, data in results/csvs/
python src/match_h1_h2.py        # H1 against H2 at depth 1, about 10 minutes; add --depth 2 for about 3 hours
python -m pytest                 # tests
```

In each new terminal, activate the environment first.

## Results

The search experiments use the same five positions, each with 33 to 40 legal moves. A node is one position visited by the search. Times depend on the computer; node counts do not.

### Minimax against Alpha-Beta, with each heuristic

Total work for the five positions at depth 3:

| Search | H1 nodes | H1 time | H2 nodes | H2 time |
|---|---:|---:|---:|---:|
| Minimax | 787,709 | 113.0 s | 787,709 | 82.1 s |
| Alpha-Beta | 180,451 | 24.4 s | 202,629 | 20.3 s |
| Alpha-Beta with move ordering | 16,015 | 1.8 s | not measured | not measured |

![Nodes and time for each algorithm with each heuristic, at depths 1 to 3](results/analytics/exp6_heuristics_search.png)

- Alpha-Beta returned the same move and value as Minimax in every search.
- At depth 3, Alpha-Beta visited 23% of Minimax's nodes with H1 and 26% with H2.
- Move ordering reduced this to 2% with H1, with the same value.
- The heuristic does not change Minimax's node count, because Minimax skips nothing. It does change Alpha-Beta's: H2 needed fewer nodes than H1 at depth 2 and slightly more at depth 3.
- H2 is cheaper to compute. Minimax took 27% less time with it at depth 3.

### Depth reached in a time limit

![Average depth reached for time limits from 0.1 to 2 seconds](results/analytics/exp3_iterative_deepening.png)

In one second, the AI searches 3 to 4 turns ahead late in the game. At the start position, depth 1 alone takes about two seconds.

### Playing strength

Settings: H1, 0.3 seconds per move, alternating colours.

| Opponent | Games won |
|---|---:|
| Random player | 10 of 10 |
| Greedy player (looks one turn ahead) | 10 of 10 |

Both the AI and the greedy player are deterministic, so the ten greedy games are two distinct games, one per colour, each repeated five times.

### H1 against H2

Both sides use Alpha-Beta at the same fixed depth, so the faster heuristic has no advantage. Each of 50 random openings is played twice, with the colours swapped.

| Depth | H1 won | H2 won |
|---|---:|---:|
| 1 | 40 | 60 |
| 2 | 40 | 60 |

H2 won more games, but the lead is not conclusive: equal heuristics would give a gap this large in about one test out of ten.

## How the brain thinks

The brain (`src/brain/`) selects the move with the best outcome, assuming the opponent also plays well. The example below is a real position: White to move, 34 legal moves. The trees are taken from the "AI thinking" window.

<img src="docs/screenshots/thinking-position.png" width="420" alt="The example position, with White to move">

### Step 1. Look ahead with Minimax

The brain tries every move and every reply, then scores the resulting positions. A high score favours White.

| Node | Player | Chooses |
|---|---|---|
| MAX (triangle up) | White | the highest score |
| MIN (triangle down) | Black | the lowest score |

![Minimax search tree at depth 2](docs/screenshots/thinking-minimax.png)

The thick line is the expected play. White chooses `d10-c9/c8`: move from d10 to c9, shoot at c8. Its value is −20.2, and every other move is worse for White.

Cost: 3,033 nodes.

### Step 2. Skip useless branches with Alpha-Beta

![Alpha-Beta search tree at depth 2, with cut branches marked by a double slash](docs/screenshots/thinking-alphabeta.png)

Two values are kept during the search: alpha (α), the best result found so far for MAX, and beta (β), the same for MIN. A branch is abandoned when α ≥ β.

Example, branch `i5-j6/i5`:

1. The first move guarantees White −20.2, so α = −20.2.
2. Black's first reply in this branch scores −21.0, so the branch is worth at most −21.0.
3. White already has better. The remaining 86 replies are skipped, marked `//` in the tree.

Cost: 215 nodes, for the same move and value. Both costs include the depth 1 search, and Alpha-Beta also uses the move ordering of step 3.

```mermaid
flowchart TD
    S["alphabeta(state, depth, alpha, beta)"] --> T{"depth == 0 or<br/>state.is_over()?"}
    T -- yes --> V["Return the score of the position"]
    T -- no --> M["Sort the legal moves,<br/>best-looking first"]
    M --> L["Take the next move"]
    L --> K["state.make(move)"]
    K --> R["score = alphabeta(state, depth - 1, alpha, beta)"]
    R --> U["state.unmake(move)"]
    U --> W["Update alpha (our turn)<br/>or beta (opponent's turn)"]
    W --> P{"alpha >= beta?"}
    P -- "yes: prune" --> X["Skip the remaining moves"]
    P -- no --> Q{"More moves?"}
    Q -- yes --> L
    Q -- no --> Y["Return the best score"]
```

### Step 3. Search promising moves first (move ordering)

Alpha-Beta skips more when good moves are searched first. `ordering.py` sorts moves by a quick estimate that favours the centre, free space around the amazon, and arrows next to enemy amazons.

### Step 4. Search deeper until time runs out (iterative deepening)

The brain searches to depth 1, 2, 3 and so on. When time runs out, it plays the best move of the last completed depth.

```mermaid
flowchart LR
    A["AI's turn"] --> C["depth = 1"]
    C --> D["Search to this depth"]
    D --> E{"Time left?"}
    E -- yes --> F["Keep the best move,<br/>depth + 1"]
    F --> D
    E -- no --> G["Play the best move of<br/>the last finished depth"]
```

Move ordering and iterative deepening are enhancements of Alpha-Beta, not separate algorithms.

### Step 5. Score the position (heuristics)

At the depth limit, a heuristic scores the board:

```
score = 1.0 × territory + 0.2 × mobility
```

- Territory: empty squares we reach in fewer moves than the opponent, minus the squares they reach first. Distances come from a breadth-first search from all four amazons of each side.
- Mobility: squares our amazons can move to now, minus the opponent's.

The heuristics differ only in how distance is measured:

| Heuristic | One step is | What it measures |
|---|---|---|
| H1 | one queen move, any distance | who arrives in fewer turns |
| H2 | one king move, one square | who is physically closer |

Both measures come from Lieberum [4]; our formula is a simplified version.

Example with H1, two amazons per side: White reaches 32 squares first and Black 24, so territory = 8.

![Worked example of the territory count with queen moves](docs/diagrams/territory-bfs-example.svg)

## Project structure

```
src/
  main.py               opens the game window
  play.py               terminal game and the random player
  experiments.py        runs the experiments
  match_h1_h2.py        plays H1 against H2 at equal depth
  game/
    game_state.py       rules: board, legal moves, make and unmake
    controller.py       one game: turn flow and move history
  brain/
    search.py           Minimax, Alpha-Beta, iterative deepening
    evaluate.py         heuristics H1 and H2
    ordering.py         move ordering
    levels_config.py    difficulty levels
  ui/
    gui.py              game window: controls, clicks and AI thread
    board_view.py       draws the board and the pieces
    think_view.py       "AI thinking" tree window
    theme.py            colours and fonts
tests/                  all tests
docs/                   report and diagrams
results/
  analytics/            experiment charts
  csvs/                 experiment data
```

Dependencies: `game` uses no other package, `brain` uses `game`, and `ui` uses both.

## Team

| Member | Builds | Report section | Diagram | Paper |
|---|---|---|---|---|
| Moaaz | `GameState`, legal moves, make/unmake, game over | Development platform, engine design | [Class](docs/diagrams/class-diagram.svg) | [1] |
| Alaa | Tests, random player, terminal play | Main functionalities, testing | [Use case](docs/diagrams/use-case.svg) | [2] |
| Hazem | Minimax, Alpha-Beta, time limit | Algorithms: search | [Activity of `best_move`](docs/diagrams/activity-best-move.svg), [search tree](docs/diagrams/alphabeta-tree-example.svg) (with Mohammed) | [3] |
| Marwan | BFS territory, mobility | Algorithms: evaluation function | [Territory BFS example](docs/diagrams/territory-bfs-example.svg) | [4] |
| Mohammed | Move ordering, experiment charts | Dataset, experiments, results | [Experiment pipeline](docs/diagrams/experiment-pipeline.svg), search tree (with Hazem) | [5] |
| Abdelrahman | GUI, report assembly | Idea, similar applications, team roles | [Sequence of one turn](docs/diagrams/sequence-one-turn.svg) | [6] |

Paper numbers refer to the [reference list](#documentation-and-references).

### Agreed interface

| File | Interface | Owner |
|---|---|---|
| `game_state.py` | `EMPTY`, `WHITE`, `BLACK`, `ARROW`; `GameState` with `cells`, `turn`, `legal_moves()`, `make(move)`, `unmake(move)`, `is_over()` | Moaaz |
| `search.py` | `best_move(state, time_limit)` returns the chosen move | Hazem |
| `evaluate.py` | `evaluate(state, color)` returns a score; higher is better for `color` | Marwan |
| `ordering.py` | `order_moves(state, moves)` returns the moves, most promising first | Mohammed |
| `gui.py` | `main()` opens the game window | Abdelrahman |
| `tests/` | automated tests | Alaa |

Changes to these names, parameters or return types require the agreement of all six members.

A cell is `row * 10 + col` (0 to 99). A move is `(from_cell, to_cell, arrow_cell)`. Square values: `EMPTY, WHITE, BLACK, ARROW = 0, 1, 2, 3`.

### Workflow

1. Create a branch, for example `hazem-search`.
2. Make the change and run `python -m pytest`.
3. Open a pull request to `main` for review by another member.

## Documentation and references

- [Project report (PDF)](docs/Amazons_Project.pdf)
- [Diagrams](docs/diagrams/): each one as an `.excalidraw` source (open it at excalidraw.com) and an `.svg` copy
- [Experiment charts](results/analytics/) and [data](results/csvs/)

1. D. E. Knuth and R. W. Moore, "An Analysis of Alpha-Beta Pruning", *Artificial Intelligence*, vol. 6, no. 4, pp. 293-326, 1975.
2. P. P. L. M. Hensgens, *A Knowledge-based Approach of the Game of Amazons*, MSc thesis CS 01-09, Universiteit Maastricht, 2001.
3. H. Avetisyan and R. J. Lorentz, "Selective Search in an Amazons Program", in *Computers and Games 2002*, LNCS 2883, Springer, 2003.
4. J. Lieberum, "An Evaluation Function for the Game of Amazons", *Theoretical Computer Science*, vol. 349, no. 2, pp. 230-244, 2005.
5. J. Kloetzer, H. Iida and B. Bouzy, "The Monte-Carlo Approach in Amazons", in *Proceedings of the Computer Games Workshop 2007*, Amsterdam, 2007.
6. R. J. Lorentz, "Amazons Discover Monte-Carlo", in *Computers and Games 2008*, LNCS 5131, Springer, 2008.
