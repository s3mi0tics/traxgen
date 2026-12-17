# s59-t21 — the plate-boundary probe loads by share link too

**Status:** DONE

**In one paragraph:** `probe_plate_boundary` now opens each arm's course by share link. `probe_half_hole` renders through the same function, so it moved too. Every campaign render call now passes `by_link=True`. The test's fake phone first learned to show the link's confirm dialog, in its own commit that stayed green on the typed route. Then the probe moved, the strict xfail came off, and a new test checks that the phone got the link and no typed code. Two broken versions proved the checks bite. No render ran. The first live sweep on links is still the real proof.

## Open (written before the work)

- **Goal:** Finish what s59-t20 held back: `probe_plate_boundary`'s `render_arm` (and `probe_half_hole`, which renders through it) loads by share link, with its test's fake taught the link dialog, so every campaign is on the guarded link load.
- **Scope:** `scripts/probe_plate_boundary.py`, `tests/test_probe_plate_boundary.py`, `tests/test_sweep_starter_rotation.py`
- **Budget:** 30 minutes, no renders; tests at `-n 1`.
- **Done check:**
  1. *Step:* two commits that each stay green: the fake's link-dialog phase (s59-t20's report, *Next*, and its scratch check), then `by_link=True` in `render_arm` with the xfail marker removed.
  2. *True after:* no campaign calls the render without `by_link=True`; the source check passes with no xfail.
  3. *Miss cases:* the fake taught to pass whatever it is asked; the xfail left in.
  4. *Reads:* s59-t20's report; `/private/tmp/claude-501/s/526551741206/scratchpad/boundary_link_check/test_boundary_link.py`.
  5. *Check:* the scope's tests and `tests/test_probe_half_hole.py` pass at `-n 1` with no xfail.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Before any change, the three test files: 142 passed, 1 xfailed (the held-back probe).
  - Checked the command order first. The app relaunch uses `monkey`, so an `am start` only ever means the share link. The link route opens the link, waits for the dialog, then taps the load button.
  - Commit 1: `_ScriptedAdb` serves `load_track_link_dialog.png` from an `am start` until the next tap. This is s59-t20's proposed fix as written. The probe was still typed, and the tests passed unchanged: 142 passed, 1 xfailed.
  - Commit 2: `render_arm` passes `by_link=True`. The strict xfail came off. A new test, `test_the_render_opens_the_course_by_share_link`, renders one arm and checks the fake saw an `am start` with the arm's code and no `input text`. 144 passed, no xfail.
  - Mutant (a): `by_link=True` removed from `render_arm`. 2 failed: the source check at line 271, and the new run test, which saw no `am start`. Restored.
  - Mutant (b): the fake's link phase removed, probe on the link route. 6 failed. Each render waited for the link dialog, timed out and saved a `link_dialog_timeout_*.png`. Restored. So the fake does not pass whatever it is asked: the link route needs the dialog phase.
  - Both mutants ran with `PYTHONDONTWRITEBYTECODE=1`.
- **What changed:** `scripts/probe_plate_boundary.py` (one line), `tests/test_probe_plate_boundary.py` (the fake's phase, one new test), `tests/test_sweep_starter_rotation.py` (the xfail marker removed).
- **Evidence:**
  - `s59-t21: in scope -- 3 files changed since open commit 4fa5c32, all declared`
  - `scripts.affected_tests --base 4fa5c32` lists the three scope test files, `tests/test_probe_half_hole.py` among them.
  - `uv run pytest -n 1 tests/test_probe_plate_boundary.py tests/test_sweep_starter_rotation.py tests/test_probe_half_hole.py`: 144 passed, no xfail. Before: 142 passed, 1 xfailed.
  - `ruff check` on the three files: all checks passed.
  - `grep -A 12 "render_course(" scripts/*.py`: all ten campaign calls carry `by_link=True`.
- **Decisions made inside the task:**
  - Added a run test on top of the source check. The source check reads the script's text. The run test checks what the phone was asked to do, so it also covers `probe_half_hole`, which has no `render_course` call of its own.
  - Kept the fake passing on both routes, as s59-t20 proposed. The route is pinned by the new test, not by the fake refusing one route.
  - Changed no docstring in the probe. None of its text names the load route.
- **For the record:**
  - plan.md item 16: "campaigns on `by_link=True`" is done. s59-t20 moved five campaigns, and s59-t21 moved `probe_plate_boundary` and, through it, `probe_half_hole`. What is left is the first live sweep on links, which is D094's trigger to flip the library default.
  - D094 says the campaigns keep the typed route. None does now.
  - Stale text outside this scope, still not edited (s59-t20 named both): `scripts/run_sweep_queue.py` line 44 ("the unconditional disclaimer tap"), and `traxgen/android.py` line 1796 in `render_course`'s docstring ("the campaign scripts keep the route ..."). The second is now false for every campaign.
  - Still typed, and not a campaign: `scripts/probe_finish_frames.py` without `--link` (`by_link=False`, line 197).
- **Friction:**
  - None. s59-t20's *Next* gave the exact fix, and the scope held the script and its test together this time.
- **Next:**
  - A small task for the stale `render_course` docstring and the `run_sweep_queue.py` comment. Both are now wrong about every campaign.
  - Then the first live sweep on links, which decides whether the library default flips (D094).
