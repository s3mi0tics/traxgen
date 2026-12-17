# s59-t15 — broken windows named tonight and in s58: stale docs and two census checks

**Status:** DONE

**In one paragraph:** The README's night section now states Colby's swap wait and the second-wait stop, in place of the 5 GB swap stop. `deliver --help` says a `--levels` course can go out unverified valid whenever the trail reader cannot tell, and its header no longer says every code finished. `tower_census` now reads the checker's measured gaps, so a SPIRAL 6 above its CATCH is no longer a reason. Its dead launch-refusal text is gone: it now uses the audit's `refused_before_walk`, because the narrowed switch guard's refusal names a doorway. The switch-guard docstrings in `probe_two_marbles` and `route_search` and the tolerance docstrings in `test_frame_stability` now match the code. The census moves only where "a SPIRAL 6 above its CATCH" used to be a reason. Two new tests pin the census fixes, and each one fails when its fix is undone.

## Open (written before the work)

- **Goal:** Fix the small wrong things s58 and tonight's tasks named but left: the README's night stop rules, `deliver --help` on `--levels`, `tower_census`'s launch-refusal text and drop gap, and stale docstrings on the switch guard and the frame-stability tolerance.
- **Scope:** `README.md`, `scripts/deliver.py`, `scripts/tower_census.py`, `tests/test_tower_census.py`, `scripts/probe_two_marbles.py`, `traxgen/route_search.py`, `tests/test_frame_stability.py`
- **Budget:** 60 minutes, no renders, no uploads; tests at `-n 1`.
- **Done check:**
  1. *Step:* (a) README's `night` section: Colby's swap rule and the second-wait stop replace the 5 GB swap stop; (b) `deliver --help` for `--levels`: courses can go out unverified valid under D134 (s58-t35); (c) `tower_census`: its launch-refusal text matches the narrowed switch guard's wording (s59-t5), and its drop-gap check reads `LEVEL_DROP_GAPS` (s59-t4); (d) `probe_two_marbles` and `route_search` docstrings describe the narrowed guard; (e) `tests/test_frame_stability.py` docstrings stop calling the tolerance unmeasured (s58-t12).
  2. *True after:* each named text matches the code it describes; `tower_census`'s tests pass and one pins each census fix.
  3. *Miss cases:* a behaviour changed under cover of a doc fix; the census's counts changed without the report saying why.
  4. *Reads:* s59-t1, t4, t5, t11 reports; s58-t12, t35 reports; the code each text describes.
  5. *Check:* the tests of the touched files pass at `-n 1`, and the report quotes the census's output before and after.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - I read `night.py`'s stop rules (`dead_boots_stop`, `wait_out_swap`, `run_night`), `trail.label_run`, the checker's drop-gap and switch-guard code, and `android.py`'s tolerance comment. Then I fixed each text against the code it describes.
  - (b) was half done already. s58-t40 had rewritten the `--levels` help. It still named only the hidden goal, so I widened it to match `label_run`. I also fixed the help's header line.
  - I ran the census once before the change and once after, and diffed the two outputs. A scratch script then compared every course's reasons under the old and new gap rule.
  - I wrote two census tests and broke each fix on purpose to check that a test catches it.
- **What changed:**
  - `README.md`: the night stop list loses the 5 GB swap stop and `--swap-limit-gb`. A new paragraph covers the swap wait (s59-t1) and the stop after a second wait (s59-t11). The s58-t19 sentence now says that the stop that night was the old 5 GB stop.
  - `scripts/deliver.py`: the `--levels` help text and the module docstring's first line, which is the `--help` header. Text only.
  - `scripts/tower_census.py`:
    - `_cells` reads `LEVEL_DROP_GAPS[upper.kind]`, not `LEVEL_DROP_GAP`.
    - Its own `refused_before_walk` and `AT_LAUNCH` are deleted. It imports the audit's `refused_before_walk`, the same rule without the text check.
    - `S58_T42` is removed from the rules-in-order tables, which now start with towers.
    - The no-op `RAIL_PIECES | {THREEWAY}` patch is removed from `what_if_walk`.
    - The docstrings say all of this.
  - `tests/test_tower_census.py`: two new tests.
    - On s58-t17's gap-6 SPIRAL boards, the census finds no reason and the checker reaches the walk. With the SPIRAL swapped for a DROP, the census says "a DROP 6 above its CATCH" and the checker refuses before the walk.
    - On `test_switch_guard`'s two-marbles-into-one-switch board, the checker's `SECOND_MARBLE` refusal counts as inside the walk, and the census finds no reason.
  - `scripts/probe_two_marbles.py`, `traxgen/route_search.py`: the docstrings describe the narrowed guard (s59-t5).
  - `tests/test_frame_stability.py`: the module docstring and one test docstring say the tolerance was measured from frames on disk in s58-t12 (0.05). They also say the wait now lives in `load_course`, not in `after_load` and `after_render_load`.
- **Evidence:**
  - task_check: `s59-t15: in scope -- 7 files changed since open commit 4064ddb, all declared`
  - Tests at `-n 1`, one run at a time:
    - `tests/test_tower_census.py tests/test_frame_stability.py tests/test_probe_two_marbles.py tests/test_route_search.py`: `88 passed in 83.33s`.
    - `tests/test_deliver.py`: `46 passed, 1 skipped in 49.10s`. The skip is `no s55-t37 level run on this machine`.
  - Mutation check (scratch `mutate.py`, census patched in memory, no file edited): 3 of 3 killed, each at the predicted line.
    - Old rule, 7 only: failed at `assert tc.blockers(spiral) == frozenset()`, with spiral `['a SPIRAL 6 above its CATCH']`.
    - Gap check deleted: failed at `assert tc.blockers(drop) == {"a DROP 6 above its CATCH"}`, with drop `[]`.
    - Before-walk ignoring the doorway: failed at `assert not tc.refused_before_walk(verdict)`.
  - `ruff check` on the six changed Python files: `All checks passed!`
  - `deliver --help` now prints: `--levels  also start routes on a level, down a drop piece into a catch; handed out verified, or unverified valid when the trail reader cannot tell, as when the goal is hidden under the level (D134)`.
  - The census (`uv run python -m scripts.tower_census`), before against after:
    - Unchanged: `census and check_course disagree on reaching the walk: 0 of 674 []`; tracks 625; `before any: 17 of 625` and `17 of 49`; the top-20 reasons; the walk section (4 tower tracks reach the walk, all UNMEASURED); the usage section; the tower-height window.
    - `towers and more`: before `4 others 3, 5 others 7, 6 others 238`, after `4 others 4, 5 others 8, 6 others 236`. The bins still sum to 258.
    - Towers-first table: before, it opened with `rails at THREEWAY 0 0 17` and `a SPIRAL 6 above its CATCH 82 0 17`. After, those two rows are gone, and every other row is unchanged through `rails at CATCH 168 8 63`. Two new rows close the table: `a DROP 6 above its CATCH 26 5 68` and `BERNOULLI_SMALL_RIGHT rails 116 5 73`.
    - Most-tracks-first table: before, `a rule for TWO_WAY 166 5 22` ... `a rule for SPINNER 112 4 67`. After, `a rule for TWO_WAY 166 6 23` ... `BERNOULLI_SMALL_RIGHT rails 116 5 73`.
    - Colby's-set table: the same two zero rows are gone. Two rows close it: `rail ends on a balcony or light base 9 0 38` and `balconies 9 1 39`. "a SPIRAL 6 above its CATCH 7" drops out of that set's reasons line.
    - Why, measured per course (scratch `blockers_diff.py`, old rule patched in): `reasons gone: {'a SPIRAL 6 above its CATCH': 86}`, `reasons new: {}`, `courses with a reason before and none now: []`, disagreements 0. So 86 app-saved courses lose that one reason, 82 of them tracks, and every move above comes from that.
    - No course reached the walk on this fix alone. Each of the 86 still has another reason, which is why agreement held before the fix too.
    - The most-tracks-first totals rise because a course blocked by "SPIRAL 6" plus one other rule is now freed by that other rule alone.
- **Decisions made inside the task:**
  - I deleted the census's launch-refusal text instead of rewording it. Since s59-t5, the switch guard's refusal names a doorway, so `at is None` already reads it as inside the walk. A reworded string would be a second check that never fires. The audit already had the same function without the text check, so the census imports it. Done check (1) asked for the text to match the new wording. No text is left to drift, and a test pins the behaviour the text was meant to protect.
  - I removed `S58_T42` and `what_if_walk`'s THREEWAY patch from the census. Both rules have been in the checker since s59-t4, so the patch did nothing. After the gap fix, both rows would read 0 under a title that said "waiting on its branch".
  - The `--levels` help now says "when the trail reader cannot tell, as when the goal is hidden". `trail.label_run` gives any VALID, active, cannot-tell run the unverified-valid label, so the hidden goal is one case, not the only one.
  - `test_frame_stability`'s other "unmeasured guess" (line 244, in the test of `FRAME_STABILITY_REQUIRED_SAMPLES`) is left as it is. It is about the required count, which `android.py` still calls "declared, not measured".
  - The gap test uses `scripts.probe_spiral_height.build_case` and swaps one tile's kind. No new bytes are vendored.
- **For the record:**
  - `plan.md`'s *Named, not fixed*: the `deliver --help` line (s58-t35) and the `test_frame_stability` docstrings line (s58-t12) are done. Both can come off.
  - s59-t1's note (README line 57) is done.
  - s59-t4's census gap note is done. `tower_census` still imports `grounded` and `pillar_tops_allowed` until the pillar half (`s59-t4-pillar`) merges.
  - s59-t5's three named windows (`AT_LAUNCH`, `probe_two_marbles`, `route_search`) are done. Its fourth, a route back into its own switch reading "loop", is untouched.
  - Broken window, named and not fixed, outside scope: `tests/test_deliver.py`'s module docstring still says "only share codes finished by trail out (s55-t7)". Under D134 deliver also hands out unverified-valid codes.
- **Friction:**
  - Swap stood at 11.3 of 12.3 GB through the task. The census, the mutation script and the tests ran one at a time, and none was stopped.
  - One Edit call named the main checkout's `traxgen/route_search.py` by mistake. It changed nothing, because its old and new text were the same and the tool refused it. `git -C <main> status --short` was empty right after.
- **Next:** The main session merges `s59-t15`, which branches from `4064ddb` on main. A later task can fix `tests/test_deliver.py`'s docstring.
