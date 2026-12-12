# Tasks

## Task 1: Heuristic 2, king-move territory
**Description:** Add `_king_bfs_distances(cells, amazon_positions)` (multi-source BFS, one step = one king move through empty squares) and `evaluate_h2(state, color) = W1 × king_territory + W2 × mobility`. Add `evaluate_h1 = evaluate`. `evaluate` stays unchanged.

**Acceptance criteria:**
- [x] King BFS distances on a hand-made position equal values worked out by hand
- [x] `evaluate_h2` is 0 at the start position and `evaluate_h2(s, W) == -evaluate_h2(s, B)`
- [x] On one position H1 and H2 give different territory (shows they are different heuristics)

**Verification:** `python -m pytest tests/test_evaluate.py`
**Dependencies:** None
**Files:** `evaluate.py`, `tests/test_evaluate.py`
**Scope:** S

## Task 2: Alpha-Beta equals Minimax under H2
**Description:** Run the existing equivalence and node-count tests with `evaluate_fn=evaluate_h2` as well.

**Acceptance criteria:**
- [x] Same move and value as Minimax for H1 and H2 at depth 2
- [x] Alpha-Beta nodes ≤ Minimax nodes for both

**Verification:** `python -m pytest test_search.py`
**Dependencies:** 1
**Files:** `test_search.py`
**Scope:** XS

## Checkpoint A
- [x] `python -m pytest`: all pass

## Task 3: Exp 6, Minimax and Alpha-Beta per heuristic
**Description:** For H1 and H2, depths 1 to 3, ordering off: Minimax nodes and time, Alpha-Beta nodes and time, same move. Save `exp6_heuristics_search.csv` and a grouped bar chart of nodes.

**Acceptance criteria:**
- [x] CSV has a row per (heuristic, position, depth)
- [x] Chart shows the four series: MM-H1, AB-H1, MM-H2, AB-H2
- [x] Same move = true for every row

**Verification:** `python experiments.py 6 --positions 2` runs; the full run is done once for the report
**Dependencies:** 1
**Files:** `experiments.py`
**Scope:** S

## Task 4: Exp 7, H1 vs H2 games and evaluation cost
**Description:** H1-AI against H2-AI, colours alternating, 20 games, 0.3 s per move. Measure the average time per evaluation call for each heuristic on the test positions. Save `exp7_h1_vs_h2.csv`, a chart, and `games_exp7.csv`.

**Acceptance criteria:**
- [ ] The win rate of each heuristic is recorded
- [ ] Average microseconds per evaluation for H1 and H2 are recorded
- [ ] Game records use `GAME_HEADER`

**Verification:** `python experiments.py 7 --games 2` runs
**Dependencies:** 1
**Files:** `experiments.py`
**Scope:** S

## Checkpoint B
- [ ] Full `python experiments.py 6 7` done; results committed
- [ ] Review the numbers before writing the report

## Task 5: GUI, heuristic and algorithm choice
**Description:** For each AI player add a Heuristic combobox (H1/H2) and an Algorithm combobox (Alpha-Beta/Minimax). Minimax runs `search_fixed_depth(..., "minimax", use_ordering=False)` at max depth (default 2 when it is 0). Show the time taken in the move log. Typed values in the spinboxes that are not numbers are caught and the default is used, with no crash.

**Acceptance criteria:**
- [ ] AI vs AI game runs with each of the 4 combinations
- [ ] Each AI log line shows algorithm, heuristic, depth, nodes and time
- [ ] Entering "abc" in the time box does not crash the GUI

**Verification:** `python gui.py`, manual check; `python -m pytest` still passes
**Dependencies:** 1
**Files:** `gui.py`
**Scope:** S

## Task 6: Report, states, actions and state space
**Description:** New section: state, initial state, actions, transition (`make`/`unmake`), terminal test, utility; state-space size 6.45×10^40, game-tree complexity 1.09×10^212, average branching factor 374 and game length 84 plies (Hensgens ch. 2); measured 2,176 moves at the start.

**Acceptance criteria:**
- [ ] Each element of the formal model is named and linked to code
- [ ] The figures are cited to [2]

**Verification:** Read the section against the rubric line
**Dependencies:** None
**Files:** `docs/report.md`
**Scope:** XS

## Task 7: Report, heuristics, per-heuristic search, discussion
**Description:** Sections: Heuristic 1, Heuristic 2 (formula, reasoning, worked example, cost); Minimax with H1, Minimax with H2, Alpha-Beta with H1, Alpha-Beta with H2 (tables from Exp 6); Discussion (heuristic effect from Exp 6 and 7, pruning effect, ordering). Iterative deepening and ordering presented as Alpha-Beta enhancements.

**Acceptance criteria:**
- [ ] Every rubric line has a matching heading
- [ ] Every number matches a CSV in `results/`
- [ ] Testing section count updated

**Verification:** Compare headings to the rubric list; compare numbers to the CSVs
**Dependencies:** 3, 4, 6
**Files:** `docs/report.md`
**Scope:** M (docs only)

## Task 8: README, cover sheet, participation
**Description:** README mentions H1/H2 and experiments 6 and 7. Fill in and commit the cover sheet. Each member commits their task under their own name.

**Acceptance criteria:**
- [ ] `git shortlog -sn` lists all 6 members
- [ ] Cover sheet is committed

**Verification:** `git shortlog -sn`
**Dependencies:** 5, 7
**Files:** `README.md`, `docs/AI_Group_Project_Cover_Sheets_*.docx`
**Scope:** XS

## Checkpoint C
- [ ] All tests pass; GUI runs; report matches the rubric; ready for submission
