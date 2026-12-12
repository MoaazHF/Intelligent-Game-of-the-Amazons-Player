# Implementation Plan: Rubric gaps (two heuristics, per-heuristic Minimax/Alpha-Beta, report)

## Overview
The rubric grades two separately designed heuristics, Minimax and Alpha-Beta run with each, and a discussion of their effects. The project has one heuristic. This plan adds H2 (king-move territory), runs the per-heuristic experiments, exposes the choice in the GUI, and restructures the report so each rubric line has its own section.

## Architecture Decisions
- **H1 = existing `evaluate`** (queen-move territory + 0.2 × mobility). Unchanged, so the GUI, tests and earlier results stay valid. `evaluate_h1` is an alias.
- **H2 = `evaluate_h2`**: same formula with territory measured in **king moves** (one step to any of 8 neighbours through empty squares), after Lieberum [4]. The two heuristics differ only in the distance measure, so the difference in results comes from the heuristic design alone.
- **Search is not changed.** `search_fixed_depth` and `best_move` already accept `evaluate_fn`.
- **Heuristic experiments run with move ordering off.** The node counts then show the effect of the heuristic and of pruning without the effect of ordering mixed in.
- **Iterative deepening and move ordering are described as Alpha-Beta enhancements**, not separate algorithms (the "another algorithm" deduction is 6 marks).
- **GUI Minimax option** uses `best_move(..., algorithm="minimax")`, under the same time limit as Alpha-Beta. A fixed depth of 2 would take minutes for one opening move.

## Task List
Detailed tasks are in `tasks/todo.md`.

### Phase 1: Heuristic 2
- [x] Task 1: Add `evaluate_h2` (king-move territory) with tests
- [x] Task 2: Check that Alpha-Beta matches Minimax under H2

### Checkpoint A
- [x] `python -m pytest` passes

### Phase 2: Experiments
- [x] Task 3: Exp 6, Minimax vs Alpha-Beta for H1 and H2 (nodes, time, move)
- [x] Task 4: dropped (extra experiment, not required by the rubric)

### Checkpoint B
- [ ] `python src/experiments.py 6` writes PNGs to `results/analytics/` and CSVs to `results/csvs/`

### Phase 3: GUI and report
- [x] Task 5: GUI selectors for heuristic and algorithm, time per move shown, spinbox input checked
- [ ] Task 6: Report section on states, actions and the state space
- [ ] Task 7: Report sections for H1, H2, Minimax/Alpha-Beta per heuristic, and the discussion
- [ ] Task 8: README, cover sheet, participation

### Checkpoint C
- [ ] Every rubric line maps to a report heading
- [ ] Tests pass and the GUI runs a game with each heuristic and algorithm

## Risks and Mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Minimax at depth 3 is slow (about 111 s for 5 positions with H1); H2 doubles the run | Med | Same depths 1 to 3; drop to depths 1 to 2 with `--positions 3` if needed |
| H2 plays the same as H1, so there is no contrast | Low | The contrast is still in node counts and evaluation cost; report it honestly |
| Grader counts iterative deepening or ordering as "another algorithm" | High (−6) | Framing in the report; heuristic results use plain Minimax/Alpha-Beta; ask the TA |
| Members with no commits (Alaa, Abdelrahman) | High (−70 to 100% each) | Each member commits at least one task under their own name (Task 8) |

## Open Questions
- Who owns which task? Assign Alaa and Abdelrahman tasks with commits (suggested: Task 2 and Task 6 for Alaa, Task 5 for Abdelrahman).
- Does the course want the report as PDF/DOCX, or is Markdown accepted?
