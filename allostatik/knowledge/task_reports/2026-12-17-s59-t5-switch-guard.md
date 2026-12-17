# s59-t5 — narrow D104's guard to a switch a second marble can reach, with a *switch, one marble* mark

**Status:** DONE

**In one paragraph:** The checker now refuses a two-marble course only where two of the pad's marbles reach the same switch. A course where several marbles leave the pad and each switch sees one is checked by the one-marble tables. Its verdict carries the *switch, one marble* mark, `TrackVerdict.switch_one_marble`. The census re-ran deliver's default-depth candidates. It found the same 2,584 courses the old guard refused, and every one now carries the mark: 1,346 VALID (1,345 also pass `validate`) and 1,238 INVALID. Those are s58-t48's figures. A per-course check agrees with s58-t48's state search on all 2,584. No other switch course changed its verdict.

## Open (written before the work)

- **Goal:** Carry out Colby's call 8, option 1 (`knowledge/docs/s59-colby-calls.md`): `check_course` refuses a two-marble switch only when a second marble can reach it, and every course the narrower guard lets back in carries a *switch, one marble* mark.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `tests/test_switch_guard.py`, `scripts/switch_guard_census.py`, `tests/test_switch_guard_census.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* narrow the guard; add the mark to the check's result; write a census script that re-counts deliver's default-depth candidates the guard used to refuse.
  2. *True after:* the census says how many of s58-t48's 2,584 refused candidates now read VALID (s58-t48 predicted 1,346) and how many INVALID; every one of them carries the mark; a course where a second marble does reach a switch is still refused.
  3. *Miss cases:* the guard dropped rather than narrowed; the mark set on courses with no switch; the census quotes s58-t48's figure instead of re-running.
  4. *Reads:* `s58-t48`'s report and branch (the state search, for comparison only, not merged), D104.
  5. *Check:* the new tests pass and the report quotes the census's counts beside s58-t48's.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **The guard.** The old guard ran at the launch: a switch on the course and more than one marble meant UNMEASURED. The new one runs in the same place, and only when both are true. It walks each of the pad's marbles alone, with every lever where it starts, and notes each switch the marble arrives at. If two marbles arrive at one switch, the course reads UNMEASURED: "a second marble reaches the SWITCH_LEFT at (y, x): which reaches it first decides its lever (s48-t4)". The verdict names the second marble's doorway into that switch. Otherwise the walk runs as before, and its verdict, VALID, INVALID or UNMEASURED, carries the mark.
  - **Why that is enough.** A marble's route can differ from its one-marble walk only at a switch whose lever another marble moved first. If no switch is reached by two marbles, no lever is moved before its one marble gets there, so every route is its walk, in any order. A marble that comes back into its own switch is still caught by the old second-visit check.
  - **Why each marble is walked alone.** The walk does not follow a marble past a doorway another marble already finished. Two marbles that join in a THREEWAY and then reach a switch would read VALID if the guard read the shared walk. `test_two_marbles_that_join_before_a_switch_are_unmeasured` builds that course, and a mutant that shares the finished doorways fails it.
  - **Arriving counts, by any side.** A marble that rolls into a switch's shut side counts as reaching it. No run has rolled a marble into a shut side mid-route, so whether it moves the lever is not measured. This rule can only turn a course that is not VALID into UNMEASURED. It cost nothing here: none of the 2,584 is refused.
  - **The census.** `uv run python -m scripts.switch_guard_census` re-runs the route search's candidates at deliver's defaults: vertical starter set, standard square, up to 3 middle pieces, no rails, no levels. It took 103 s (64 s of CPU) on a loaded Mac. Every figure matches s58-t48's:

    | | s59-t5 census | s58-t48 |
    |---|---|---|
    | candidates holding a switch | 212,776 | 212,776 |
    | unmarked VALID | 210,192 | 210,192 |
    | unmarked INVALID or UNMEASURED | 0 | 0 |
    | refused by D104's old guard | 2,584 | 2,584 |
    | refused now: a second marble reaches a switch | 0 | 0: in all 2,584 the second marble never touches the switch |
    | marked *switch, one marble* | 2,584 | |
    | marked VALID | 1,346 | 1,346 by the state search |
    | marked VALID that `validate` also passes | 1,345 | 1,345 |
    | marked INVALID | 1,238 | 1,238 by the state search |
    | marked UNMEASURED | 0 | |

  - **The per-course cross-check** (scratch, not committed). It ran the checker from before the change (`5855bcf`) and s58-t48's `switch_state.search` (from branch `s58-t48`, imports pointed at the old checker) beside the new checker, on every switch candidate, in 153 s. The old guard refused exactly the 2,584 the new checker marks. All 210,192 others give the same status, reason and doorway, unmarked. On the 2,584, the new checker and the state search agree on every course: 1,346 VALID and 1,238 INVALID. Disagreements: none, so there are no courses to list.
- **What changed:**
  - `traxgen/track_graph.py`: `TrackVerdict.switch_one_marble` (default False); `SECOND_MARBLE`, the refusal's opening words; `_Walk.switches_met`, filled in `_enter`; `_Walk._second_marble_at_a_switch`; `launch` uses it in place of the old count. The switch tables' comment says the new rule.
  - `tests/test_switch_guard.py` (new): seven courses around one launch pad. Marked VALID; marked INVALID; two marbles and no switch, unmarked; one marble and a switch, unmarked; two marbles into one switch, refused; two marbles joining in a THREEWAY before a switch, refused; a second marble against a switch's shut side, refused.
  - `tests/test_track_graph.py`: the old guard test now expects VALID with the mark. Its control test's name dropped "but for the guard".
  - `scripts/switch_guard_census.py` and `tests/test_switch_guard_census.py` (new).
- **Evidence:**
  - New and changed tests: `pytest -n 0 tests/test_switch_guard.py tests/test_switch_guard_census.py tests/test_track_graph.py`: 147 passed.
  - Affected tests (`scripts.affected_tests --base 5855bcf`, 74 files, `-n 2`): `1752 passed, 81 skipped in 393.51s`. None of the skips is in the changed files; they are runs whose frames or manifests are not on disk in a worktree.
  - Mutants, 7 of 7 killed, each run against those three files: guard dropped (4 failed); old guard back (7); the guard's walks sharing finished doorways (1); only a switch that takes the marble in counts (1); mark never set (4); mark on every switch course (2); guard and mark without a switch (1). The shared-doorways mutant survived the first version of the THREEWAY test, whose switch sat right at the join; the test now puts a curve between them.
  - With the guard switched off, the tests' courses read as their docstrings say: two marbles into one switch INVALID, the THREEWAY join VALID, the shut side INVALID.
  - Census output: above. Cross-check: `parity breaks 0`, `disagreements with s58-t48's search: 0`.
  - ruff: clean on all five files.
  - task_check: `s59-t5: in scope -- 6 files changed since open commit 5855bcf, all declared`
- **Decisions made inside the task:**
  - The mark is one boolean on `TrackVerdict`, not a set of marks. The checker has one mark. s59-t3's *goal hidden* mark lives in deliver's records, not in the checker.
  - A marble arriving at a switch counts, whatever side it comes in by and whether or not the step is measured. That is the cautious reading of "a switch a second marble can reach".
  - The refusal names a doorway, so `tower_census.refused_before_walk` still counts it as a walk refusal (it tests `at is None` first).
  - The census tells the new refusal by `track_graph.SECOND_MARBLE`, and imports `route_search._candidates` and `_plates`, as s58-t48's census did.
  - The census prints s58-t48's figures as constants beside its own, and only at depth 3, where they were taken.
- **For the record:**
  - **D104, new wording** (at Colby's call 8, s59): *The checker holds the switch for one marble per switch, and says UNMEASURED where a second marble reaches a switch.* What: `track_graph.SWITCH_LEFT_TRACKS` and `SWITCH_RIGHT_TRACKS` through `tracks_rule`, which takes `None` for a side that holds the marble (accepts, no way on: a dead end, INVALID). UNMEASURED when two of the launch pad's marbles arrive at one switch, each marble walked alone with every lever where it starts and arriving by any side counting, or when a route comes back into a switch it already passed. Where the pad releases several marbles and each switch is reached by one, the one-marble tables decide, and the verdict carries the *switch, one marble* mark (`TrackVerdict.switch_one_marble`). Why: with two marbles, which reaches the switch first decides its lever (s48-t4), and arrival order is the app's physics, not the layout. With no switch reached by two marbles, every marble meets each lever where it starts, in any order. The old guard blocked a second marble even when its route never touched the switch; it was narrowed when the first generated courses needed it: 2,584 at deliver's depth, now 1,346 VALID and 1,238 INVALID, every one marked, matching s58-t48's state search course by course (s59-t5). Mutation-checked (s48-t5; s59-t5, 7 of 7).
  - `plan.md`, #27: the state search stays on branch `s58-t48` until a generated course sends two marbles through one switch. At deliver's depth, none does (census: 0 refused).
  - The 1,346 marked VALID courses can now be handed out. Deliver plays each before handing it out, but its records do not yet store the mark.
  - Broken windows, named and not fixed (outside this task's scope):
    - `scripts/tower_census.py`'s `AT_LAUNCH = "marbles on a course with a switch"` no longer matches any verdict. Its check still works, through `at`.
    - `scripts/probe_two_marbles.py`'s docstring says the checker refuses a two-connection pad on a course with a switch; it now refuses only a shared switch.
    - `traxgen/route_search.py`'s docstring says the switches serve "the one marble a route carries (D104)". A route's pad can release more than one.
    - s58-t48's gap is still open: `_Walk._enter` checks for a loop before the second-visit check, so a route back into its own switch by the side it first came in reads INVALID "loop", not UNMEASURED. No generated route does this.
- **Friction:**
  - Bash calls start in the main checkout. `uv run python -c` there imported the main checkout's `traxgen`, not the worktree's. `uv run --directory <worktree>` fixed it, with no `cd`.
  - Swap stood at 15.9 of 16.4 GB, so the census, the cross-check and the suite ran one after another.
- **Next:**
  - Deliver stores the mark in `deliver.json` beside the unverified-valid label, as s59-t3 does for *goal hidden*, so the handed-out switch, one marble courses are one filter away.
  - A live board where two marbles meet at one switch and order decides the finish (s58-t48's Next: `ZJR47DUFFX`'s left pair with a goal past side 2) tests the refusal's premise in the app.
