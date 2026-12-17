# s58-t42 — tonight's measured rules on a branch: THREEWAY rails, spiral gap 6

**Status:** DONE (on branch `s58-t42`, not merged; it waits for Colby)

**In one paragraph:** Both rules s58-t29 measured are in the checker, on this branch only. A STRAIGHT rail may now join a THREEWAY, and a SPIRAL may sit 6 or 7 small stackers above its CATCH. The DROP and the funnel stay at 7 only. The seven THREEWAY rail tests and the four SPIRAL courses that played tonight all check VALID, and each test names its board. No search route changes verdict (0 of 4,654,469), and no labelled run changes (0 of 160). The change does reach three tests outside this task's scope. Two pinned the old rule on purpose. The third is the corpus check: one app-saved course, `WG2VGPXIXM`, now reads INVALID on the last what-if rung, at a dead end that does not touch a THREEWAY. Fixes for all three sit on a second branch, `s58-t42-followups`.

## Open (written before the work)
- **Goal:** Put s58-t29's two live results into the track rules on a branch for Colby to approve (the rules decide labels under D134): a STRAIGHT rail may enter or leave a THREEWAY, and a SPIRAL may sit 6 small stackers above its CATCH.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* THREEWAY joins the rail pieces (s58-t17's proposal), LEVEL_DROP_GAP accepts 6 for SPIRAL (or the gap rule widens to what was measured, no further), each with a test citing the live board.
  2. *True after:* the four gap-6 and THREEWAY-rail boards check VALID; every search route and labelled run that was VALID stays VALID; new VALID routes are counted.
  3. *Miss cases:* the gap widened for DROP or funnel too, which were not measured at 6; the branch merged.
  4. *Reads:* s58-t17 and s58-t29 reports, the boards' course files, `scripts/audit_checker_corpus.py --generated`.
  5. *Check:* the tests pin both rules against the measured boards, and the report lists how many search routes change verdict and in which direction.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **THREEWAY joins the rail pieces.** One line in `RAIL_PIECES`. That set is read in one place: the check that refuses a rail end at a piece no run has measured. The THREEWAY's own table (D124) still decides which sides take a marble. So a rail into side 0 or 4 loads no marble, and a test says so.
  - **The gap rule is now per piece.** `LEVEL_DROP_GAPS` gives each drop piece the gaps it was played at: DROP {7}, SPIRAL {6, 7}, funnel {7}. `LEVEL_DROP_GAP` stays 7, because the search builds every level at 7. The refusal now names the measured gaps, for example "a SPIRAL 5 above its CATCH: only 6 or 7 measured".
  - **Verdicts before and after.** A scratch script recorded every verdict once on the old code and once on the new, then compared them. It is `t42_verdicts.py` and `t42_diff.py` in the session scratchpad. `audit_checker_corpus --generated` lives on the unmerged s58-t16 branch, so it is not on this base. The search set is s58-t16's: depth 3, rails (at most 1), levels, the standard square. The new rules can only change a course the old code refused for a rail end at a THREEWAY or a SPIRAL 6 above its CATCH. So routes holding a THREEWAY and a rail, or a SPIRAL, were checked in full (1,531,040). One in 499 of the rest was checked as a sample (6,265), to test that argument. The before file carries the old refusal text 23 times, so it ran on the old code.
    - Search routes: 4,654,469. 0 changed, in the full set or the sample. The search never puts a rail on a THREEWAY and builds every level at 7, so this is expected.
    - Labelled runs: 160. 0 changed.
    - App-saved corpus, 674 courses. On this base the checker still refuses the app's baseplates at -0.2, so the first four rungs do not move. On the last rung, 43 courses get past their old refusal: the 20 THREEWAY-rail courses and the 23 SPIRAL gap-6 ones. 42 stop at their next refusal, which is still UNMEASURED. The commonest: two tiles in one cell (9), a SPIRAL 5 above its CATCH (7), a rail end at a TWO_WAY (5), a SPIRAL 9 above (4). None reads VALID. One reads INVALID: `WG2VGPXIXM`.
  - **`WG2VGPXIXM` ("Mega marble launch").** Its route runs STARTER, a 4-cell rail, CURVE, CURVE, then into a SWITCH_LEFT by the switch's side 5, which takes no marble (D103). No THREEWAY is on that route. The THREEWAY refusal used to stop the check before the walk, so it hid this dead end. It shows only on the last rung, which reads small levels as large and allows tiles on pillar tops. Those are both what-ifs, never claims.
  - **Three tests outside the scope now fail.** All of them read the checker:
    - `test_probe_threeway_rail.py::test_as_is_every_probe_meets_the_corpus_refusal...` pinned the old refusal on purpose (s58-t17).
    - `test_probe_spiral_height.py::test_as_is_gap6_meets_the_corpus_refusal...` did the same.
    - `test_audit_checker_corpus.py::test_the_corpus_holds_no_invalid_course...` asserts 0 INVALID on any rung. `WG2VGPXIXM` breaks that.
  - **Where their fixes are.** They are on branch `s58-t42-followups`, one commit on top of `s58-t42`. The two probe tests now check the old rule by putting it back with `monkeypatch`, and the new rule as it is. The corpus test names `WG2VGPXIXM` on "pillar tops" as the one known INVALID. Merged together, the two branches pass every test file that reads `track_graph`.
- **What changed:** `traxgen/track_graph.py` (THREEWAY in `RAIL_PIECES`; the new `LEVEL_DROP_GAPS`; the gap check reads it). `tests/test_track_graph.py` (17 new test cases: the 7 THREEWAY rail tests and the board each played on, 2 closed sides, the 4 SPIRAL courses, the funnel kept at 7, a SPIRAL at 5 and at 8). This report.
- **Evidence:**
  - `task_check`: `s58-t42: in scope -- 3 files changed since open commit 1963dbc, all declared`.
  - `tests/test_track_graph.py -n 0`: 154 passed in 6.63 s.
  - Every other test file that imports `track_graph`, 21 files, `-n 0`: 3 failed, 377 passed in 391.64 s. The three failures are the ones named above.
  - `ruff check` on both source files: all checks passed.
  - Verdict comparison: search `{'routes': 4654469, 'sampled': 6265, 'filtered': 1531040}`, 0 changed; labelled 160, 0 changed; corpus "pillar tops" rung `UNMEASURED -> INVALID: 1` (`WG2VGPXIXM`), every other rung unchanged.
- **Decisions made inside the task:**
  - THREEWAY joins `RAIL_PIECES` for any STRAIGHT rail within D123's limits, not only a rail falling 2 over 2 cells. The CROSS and the switches joined on the same single rail in s55-t15, and the drop limits belong to the rail, not to the piece.
  - The gap rule became a table per piece, not a second constant. The kickoff said to widen only the SPIRAL, and a table states that in one place.
  - `LEVEL_DROP_GAP` keeps its name and value of 7, so `route_search` and its tests are untouched.
  - The tests pin each board by the sha256 of the bytes that were uploaded, mapped to the code that played. So a test names the board it was measured on.
  - The out-of-scope fixes went to a separate branch, not this commit. The scope was declared at open, and a scope cannot be widened after the work.
- **For the record:**
  - **For Colby, yes or no:** merge `s58-t42` and `s58-t42-followups`, so that the rules hand out THREEWAY-rail and SPIRAL-gap-6 courses? Measured live tonight, and no search route or labelled run changes verdict.
  - Merging the follow-up branch needs a task that declares its three test files. They are outside s58-t42's scope.
  - D124 and D125 would gain a line each. D124: a STRAIGHT rail joins a THREEWAY by any side its table opens (`RODC9VKI8M`, `VNDQ7FUKNG`, s58-t29). D125: a SPIRAL drops into a CATCH 6 below too (`8O8UQ8QA4R`, `984PBD5KZV`); the DROP and the funnel stay at 7.
  - The corpus holds a DROP 6 above its CATCH (3 courses) and a funnel 6 above (1). Those are the next boards if the gap is to widen further.
  - `WG2VGPXIXM` is a CURVE into a closed side of a SWITCH_LEFT on a small level. Either a curve or switch rule disagrees with a saved course, or the small-level reading (#46) is wrong there. One look at the course in the app would tell.
- **Friction:**
  - The scope named two files, but tests in three other files read the rules this task changes. Two of them pinned the old rule on purpose. The scope check could not see that. A task that changes a rule could declare every test file that imports the module, found with the same `grep -l` the kickoff gave.
  - `audit_checker_corpus --generated` exists only on the unmerged s58-t16 branch, so this task used a scratch comparison.
  - `STANDARD_SQUARE` now lives in `traxgen.boards`, not `traxgen.plates`, so s58-t16's import failed on the first try.
- **Next:** Colby's yes or no. On a yes, a task that declares the three test files merges `s58-t42-followups` with this branch, then the main session runs the full suite.
