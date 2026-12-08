# s58-t28 — polling, proved live on the control

**Status:** DONE

**In one paragraph:** With s58-t12's polls in place of the fixed sleeps, the control `KN6F459ZR3` loaded by link on the first attempt, rendered byte-identical to its reference (`6a0e12a3...`, D115) and finished. So `render_course` now waits for the "Load track" dialog and for a still, non-white course frame instead of sleeping, and the polling code is merged to main. One check slot was not met: the sidecar does not name which steps polled.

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

- **What happened:** merged `s58-t22` (s58-t12's polling plus the test-fake fix) into this worktree; fixed s58-t27's leftover RUF059 in `tests/test_night.py`; ran `render_course KN6F459ZR3 --fresh --detect-finish` at 23:4x: 0 `bad color buffer`, main menu after 26.0 s, attempt 1 of 2, `finish: finished` (burst, 29 sparkles), exit 0, `failed_attempts: []`. The label line reads `rejected` only because no `--course` was given, so no track rules ran.
- **What changed:** `traxgen/android.py`, `tests/test_android_polling.py`, `tests/test_render_finish.py`, `tests/test_load_course.py`, `tests/test_probe_plate_boundary.py` (from s58-t12/t22), `tests/test_night.py` (lint).
- **Evidence:** `s58-t28: in scope -- 8 files changed since open commit e675541, all declared`; `md5 screenshots/rendered_KN6F459ZR3.png` = `6a0e12a33937ef1d1366ab6843e6c9f6`; sidecar `screenshots/rendered_KN6F459ZR3.json` exit_code 0, app_version 2.8; the load path calls `wait_for_screen` for the link dialog (android.py:1932) and `wait_for_stable_frame` for the course (android.py:1684).
- **Decisions made inside the task:** merge on the hash and the first-attempt load, and record the unmet slot (the sidecar does not name polled steps) rather than hold the merge for it.
- **For the record:** plan item 3 is done for the link load and the course load (tolerance 0.05, s58-t12's measurement); still fixed: `after_load` on the typed route, the keyboard steps, the cleanup waits, `after_tap`. A sidecar field naming each polled step and its wait is the open slot.
- **Friction:** the done check asked the sidecar for the polled steps, which nothing writes; the check was written before reading the sidecar's fields.
- **Next:** night block B.
