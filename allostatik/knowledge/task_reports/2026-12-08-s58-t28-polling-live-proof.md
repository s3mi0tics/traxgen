# s58-t28 — polling, proved live on the control

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** Render the control with s58-t12/t22's polling code and merge it to main only if the render is right; also clear one lint finding s58-t27 left in `tests/test_night.py`.
- **Scope:** `traxgen/android.py`, `tests/test_android_polling.py`, `tests/test_render_finish.py`, `tests/test_load_course.py`, `tests/test_probe_plate_boundary.py` (arriving by merging branch `s58-t22`), `tests/test_night.py`.
- **Budget:** 2 boots, 20 minutes.
- **Done check:**
  1. *Step:* in this task's worktree, merge `s58-t22`, then `uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-finish`.
  2. *True after:* the control rendered through both polls and hashes to `6a0e12a33937ef1d1366ab6843e6c9f6` (D115), and main carries the polling code.
  3. *Miss cases:* a render that passed on a retry counted without saying so; a hash checked on a different frame; the branch merged after a wrong hash.
  4. *Reads:* `render_course`'s output and sidecar, `rendered_KN6F459ZR3.png`'s md5.
  5. *Check:* exit 0, the printed hash line matches, and the sidecar names the polled steps.
- **Outcomes declared before any live run:** the control renders on the first or second attempt in one boot, hashes to `6a0e12a3...`, and reads finished.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
