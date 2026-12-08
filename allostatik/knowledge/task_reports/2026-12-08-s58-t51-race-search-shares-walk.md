# s58-t51 — race_search shares route_search's walk instead of copying it

**Status:** DONE

**In one paragraph:** `race_search` no longer keeps its own copy of the search's moves. The goal turn, the usable-cell test and the rail moves now live once in `route_search`, and both searches call them. Its `--search` output is the same as before.

## Open (written before the work)
- **Goal:** s58-t44's `race_search.walks` copies `route_search`'s moves; expose the walk from `route_search` and have `race_search` use it, so a rule change reaches both.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `scripts/race_search.py`, `tests/test_race_search.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* one walk function in `route_search` that both callers use; delete the copy.
  2. *True after:* `race_search --search` prints the same boards as before; route_search's counts are unchanged.
  3. *Miss cases:* the copy left behind under another name; a count that changes without saying why.
  4. *Reads:* `affected_tests`, `race_search --search`'s output before and after.
  5. *Check:* the affected tests pass and the two `--search` outputs are identical.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I saved `race_search --search` output first. I moved three moves into `route_search` and pointed both searches at them. The output after was identical. The tests pass.
- **What changed:** `route_search` has new public functions `goal_rotation`, `usable_cell` and `rail_moves`. Its own walk uses them. `race_search.walks` uses them too, and its copy of the rail code is deleted. It also uses `usable_cell` to pick launch pads. One new test pins the three functions.
- **Evidence:** `uv run python -m scripts.task_check s58-t51`: "s58-t51: in scope -- 3 files changed since open commit ff51821, all declared". `race_search --search`: identical before and after (71 lines, the same boards). `route_search` and `race_search` tests: 67 passed before. 1030 passed after, in the affected set, which includes the new test. Ruff passes.
- **Decisions made inside the task:** I shared the moves, not the whole walk. The two walks differ on purpose: one is in fixed order and lists every route, the other is random, prunes by time and stops after a budget. Merging them would change the order of random draws, so the boards would change. `race_search` still chooses its own order and its own limits. The moves are the rules, and those now live once.
- **For the record:** `race_search`'s walk still has its own shape. If route_search ever gets a new kind of move (a level, say), `race_search` must be told to take it. Today it is told by its list of middle pieces and rail sources, which come from `route_search` already.
- **Friction:** none.
- **Next:** none.
