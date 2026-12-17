# s59-t20 — the old sweep campaigns load courses by share link

**Status:** DONE for five of the six campaigns. `probe_plate_boundary` is held back because its test has to change with it (see Next).

**In one paragraph:** Five old campaigns now open every course by share link: `sweep_side_hex_rot`, `sweep_starter_rotation`, `sweep_goal_rotation`, `sweep_parity_model` and `probe_plate_membership`. That is nine of the ten render calls. The tenth is in `probe_plate_boundary` and stays on the typed route for now. Moving it breaks five tests in `tests/test_probe_plate_boundary.py`, which is outside this task's scope. The fake phone in those tests never shows the link's confirm dialog. A fix for that fake is written below and passed in a scratch copy, so the next task can move the probe and its test together. No render ran. The first live sweep is the real proof.

## Open (written before the work)

- **Goal:** Move the campaigns that still load by typed code onto `by_link=True` (plan.md item 16, its last open piece; D094's trigger), so every render path uses the one load the harness guards (D102).
- **Scope:** `scripts/sweep_side_hex_rot.py`, `scripts/sweep_starter_rotation.py`, `scripts/sweep_goal_rotation.py`, `scripts/sweep_parity_model.py`, `scripts/probe_plate_boundary.py`, `scripts/probe_plate_membership.py`, `tests/test_sweep_starter_rotation.py`, `tests/test_sweep_goal_rotation.py`, `tests/test_sweep_parity_model.py`, `tests/test_run_sweep_queue.py`
- **Budget:** 60 minutes, no renders; tests at `-n 1`.
- **Done check:**
  1. *Step:* pass `by_link=True` where each campaign calls the render; keep a way to choose the typed route if one exists today.
  2. *True after:* no campaign calls the render without `by_link=True`; their tests pin it.
  3. *Miss cases:* a campaign missed; a test that fakes the render ignores the argument.
  4. *Reads:* `grep -n render_course scripts/*.py`; plan.md item 16; D094.
  5. *Check:* a grep shows every campaign render call with `by_link=True`, and the scope's tests pass at `-n 1`; the first live sweep proves it (not this task).
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Before any change, the scope's tests plus the boundary, membership and half-hole tests: 268 passed.
  - Every campaign gets its share code from its own upload, so each one can open its course by link. None needs the typed route.
  - None of the six had a way to choose the route. So there was no typed option to keep.
  - Tried `by_link=True` in `probe_plate_boundary` first. 5 of its tests failed. The fake phone shows the main menu until the first tap, so the wait for the link dialog timed out. Reverted.
  - Moved the other five. Removed `first_render` and `expect_disclaimer` from them, because `render_course` ignores `expect_disclaimer` on the link route.
  - Pinned it in two tests. The goal sweep's fake render now requires `by_link` and records it, and a new test runs the whole sweep and checks that all 43 renders asked for the link (42 cells plus the closing bracket). A new source check reads each campaign's file and fails on any `render_course` call without `by_link=True`, naming the line. `probe_plate_boundary` is in that check as a strict expected failure. On the day it moves, the check fails until the marker comes off.
  - Checked two broken versions. With the goal sweep's closing bracket on the typed route, the run test failed at index 42. With `by_link` gone from `sweep_side_hex_rot`, the source check failed at line 190. Both were restored.
- **What changed:** `scripts/sweep_side_hex_rot.py`, `scripts/sweep_starter_rotation.py`, `scripts/sweep_goal_rotation.py`, `scripts/sweep_parity_model.py`, `scripts/probe_plate_membership.py`, `tests/test_sweep_goal_rotation.py`, `tests/test_sweep_starter_rotation.py`.
- **Evidence:**
  - `s59-t20: in scope -- 7 files changed since open commit 72cb084, all declared`
  - `uv run pytest -n 1` on the six files `scripts.affected_tests --base 72cb084` lists, plus `tests/test_probe_half_hole.py`: 274 passed, 1 xfailed (the held-back probe). Before: 268 passed.
  - `ruff check` on the 7 files: all checks passed.
  - `grep -A 9 "render_course(" scripts/<the six>.py`: nine calls carry `by_link=True`. `probe_plate_boundary.py:271` does not.
  - The next step's fake, in a scratch copy of the five failing tests plus one route probe: 6 passed with the probe on the typed route, and 6 passed with it on the link route, where the fake saw `am start` and no typed text.
- **Decisions made inside the task:**
  - Held `probe_plate_boundary` back rather than leave five red tests on the branch, because its script and its test should change in one task.
  - Removed `first_render` and `expect_disclaimer` from the five campaigns, because they do nothing on the link route.
  - Added no `--typed` flag. No campaign had a route choice before, and `scripts/render_course.py --typed` still reaches the typed route.
  - Pinned the route twice. The goal sweep's run test shows what the render is asked for. The source check covers every campaign, including the two with no test of their own (`sweep_side_hex_rot`, `probe_plate_membership`).
  - Added no route field to the sidecars. Sidecars written after this commit are link runs, older ones typed, and their timestamps tell them apart.
- **For the record:**
  - plan.md item 16: "campaigns on `by_link=True`" is done for five campaigns (s59-t20). Left: `probe_plate_boundary`, and `probe_half_hole`, which renders through its `render_arm`.
  - D094 says the campaigns keep the typed route. Five no longer do. Its trigger to flip the library default is unchanged: one live sweep on links.
  - Inferred from the code, not measured: `deliver` and the night already load many codes per boot by link through `load_course`, and then make the same four cleanup taps as `render_course` (`probe_finish_frames.clean_up`). So the campaigns' new pattern has run live in that form, with no reset between codes. It has not run through these scripts yet.
  - Stale text outside this scope, not edited: `scripts/run_sweep_queue.py` lines 43-44 ("each sweep's first render meets a fresh app session whose disclaimer is on screen for the unconditional disclaimer tap"), and `traxgen/android.py` lines 1796-1797 in `render_course`'s docstring ("the campaign scripts keep the route their records were measured on until a live sweep has run on links").
  - Still typed, and not a campaign here: `scripts/probe_finish_frames.py` without `--link` renders with `by_link=False` (line 197).
- **Friction:**
  - The scope named `scripts/probe_plate_boundary.py` but not `tests/test_probe_plate_boundary.py`, and that test drives the script's real render through a fake phone. A script and the test that drives it belong in one scope.
- **Next:**
  - A task with `scripts/probe_plate_boundary.py`, `tests/test_probe_plate_boundary.py` and `tests/test_sweep_starter_rotation.py` in scope, in two commits that each stay green.
    1. In `tests/test_probe_plate_boundary.py`, give `_ScriptedAdb` a third phase. From an `am start` until the next tap, it serves `fixtures/frames/load_track_link_dialog.png`. This passes on both routes. The changed lines of `__call__`, with `self._linked = False` added in `__init__`:
       ```python
       if "force-stop" in joined:
           self._attempt += 1
           self._tapped = False
           self._linked = False
       elif "am start" in joined:
           self._linked = True
       elif "input tap" in joined:
           self._tapped = True
           self._linked = False
       if "screencap" in joined:
           if self._linked:
               self.screencap_png = LINK_DIALOG
           elif self._tapped and self._attempt >= 0:
       ```
    2. Add `by_link=True` to `render_arm`'s `render_course` call, and remove the `xfail` marker on `probe_plate_boundary` in `tests/test_sweep_starter_rotation.py`.
  - Then the first live sweep on links, which is D094's trigger to flip the library default.
