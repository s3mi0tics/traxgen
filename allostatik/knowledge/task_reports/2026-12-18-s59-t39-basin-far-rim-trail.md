# s59-t39 — why the trail reader calls the left BERNOULLI board a miss when the eye and the burst say it finished

**Status:** open

## Open (written before the work)

- **Goal:** `53BGHGUWAD` (pad 6 up, a BERNOULLI_SMALL_LEFT rail falling 6 into a GOAL_BASIN at the board's E corner) read 'trail ends outside a goal' on all three runs (2026-12-18 12:28, and two replays at about 13:28), while the burst said finished (5, 25, 22 sparkles) and, by eye, run_1's last frame shows the trail crossing the basin floor and ending at its far rim inside the basin. Find why the reader says outside (the screen map at that corner, the basin's goal radius, the trail end at a rim, or the rail's last segment), and fix it on a branch if the reader is wrong, without turning any labelled miss into a finish.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`
- **Budget:** 90 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* measure where the reader puts the trail end and the basin for each of the three runs (pixels and distance), against the control `KSI4JZPSIC`'s runs; name the cause with numbers; if the reader is wrong, fix it with a test built from these frames that fails on main; run `scripts/eval_hidden_miss.py --all` and the labelled-run scorer before and after.
  2. *True after:* the cause is named with measured numbers; if fixed, the three left-rail runs read finished, the 15 labelled misses stay rejected, and every change on the 216 labelled runs on disk is listed.
  3. *Miss cases:* a radius widened until the case passes (a tuned fix); a fix that moves a labelled miss; reading the eye's verdict as evidence the reader is wrong without measuring where it put the end.
  4. *Reads:* `screenshots/finish_frames/53BGHGUWAD/` (the first run at the top level, run_1, run_2), `screenshots/finish_frames/KSI4JZPSIC/`, `traxgen/trail.py`, `scripts/read_trail_ends.py`, `scripts/plan_unknowns.py`'s `bernoulli` builder for the course.
  5. *Check:* affected tests pass with `-n 1`; the before/after labels quoted.
