# s58-t12 — item 3: render_course polls instead of sleeping, on a branch

**Status:** STOPPED. Question: may a follow-up task declare `tests/test_probe_plate_boundary.py`? Five of its tests fail on this branch. Its fake (`_ScriptedAdb`) alternates menu and capture frames by screencap parity, so it assumes exactly two screencaps per attempt, and any poll breaks that. That file is outside this task's scope. The code work is otherwise done: two of the load's three fixed waits are now polls (the share link waits for its dialog, and the course load waits for the editor to hold still). `after_load` stays a fixed 4 s, because its screen animates and no frame of it exists. Not merged: the five tests and a live run come first.

**In one paragraph:** The load used to sleep 3 s after the share link, 4 s after "Load track", and 5 s after opening the track. Now the link polls until a frame matches the "Load track" dialog. The last step polls until the editor holds still on a frame that is not near-white. I measured the stillness tolerance from frames on disk: 0.05. A settled editor differs by exactly 0.0 in 224 of 227 pairs, and the animating menu moves at least 1.52. The middle wait can't be polled yet. It waits for the main menu to show the loaded track, the menu animates, and no frame of that screen exists on disk. The typed route and cleanup keep their fixed waits too (reasons below).

## Open (written before the work)
- **Goal:** Replace `render_course`'s fixed sleeps with polls (plan item 3), on a branch that merges only after a live run calibrates it.
- **Scope:** `traxgen/android.py`, `tests/test_android_polling.py`, `tests/test_render_finish.py`, `tests/test_load_course.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* each fixed wait in `WAITS` that `render_course` uses becomes a poll with a bound: `wait_for_node` where `uiautomator` can see the screen, `wait_for_stable_frame` where only pixels can (the Unity surface), keeping the frame guard and the foreground guard.
  2. *True after:* no `render_course` step sleeps a fixed time except as a poll interval; each poll reports which step timed out; `FRAME_STABILITY_TOLERANCE` has a value chosen from frames on disk, with the frames named.
  3. *Miss cases:* a poll with no bound; tolerance left at 0.0, which never passes on an animating screen; a guard removed because the poll "covers" it; three truncated frames in a row read as a device death during a load.
  4. *Reads:* frames under `screenshots/` from s57 and s58 renders (pairs taken while a course loads), the tests.
  5. *Check:* the tests drive each poll with fake frames (still, animating, truncated, never settling) and fail when a bound or guard is removed; the report names the live command that would calibrate it.
- **Outcomes declared before any live run:** none here; the branch is not merged until a live run passes.

## Close

- **What happened:**
  - I measured stillness on frames on disk. A settled course, `rendered.png` against `before.png` in `screenshots/finish_frames/*/`: 224 of 227 pairs differ by exactly 0.0. The other 3 change once, in one corner or in the piece toolbar (8D9CU5AEY3 3.12, 8NN7VNHLIA 1.64, 5H5NQ7HT7D 1.43). The main menu, `screenshots/diag_s32/cold_t50..t120.png`, 10-14 s apart: 2.13 to 2.97. The link's dialog over the menu, `screenshots/share_link/{W8IEN7MG92,I4BA3N5V6Y}/from_menu_*.png`, about 2.5 s apart: 1.52 to 2.08.
  - The same 30 dialog frames sit 2.87 to 4.71 from the `load_track` signature. The threshold is 10.
  - The main menu is 0.674 to 0.683 near-white, above the 0.50 limit. The link dialog is 0.184.
  - The screen after "Load track" is the main menu with the loaded track in its centre hex. That is the hex `loaded_track_hex` taps and `trash_icon` deletes (`docs/refs/android-automation.md`). I scanned every PNG on disk against the menu signature. Only cold-boot menus, showing the Tutorial hex, came within 10. No frame of the menu with a loaded track exists.
  - The kickoff expected `<name>_before_play.png` files. None are on disk in the main checkout, so I used the probe pairs instead: the same two captures, with no tap between them.
- **What changed:**
  - `traxgen/android.py`:
    - `open_share_link` polls until a frame matches the `load_track` signature, then returns. It is bounded at 30 s and saves its last frame on a timeout.
    - `load_course` replaces `after_render_load` with `wait_for_stable_frame(refuse_near_white=True)`, bounded at 30 s. The foreground check and the near-white and refused-screen guards all still run on the capture after it.
    - `FRAME_STABILITY_TOLERANCE` changes from 0.0 to 0.05, measured.
    - `wait_for_stable_frame` on a device now treats a truncated frame as a missed look and restarts the streak. Three frames in a row with nothing in them raise. A timeout names the step and the last differences, and saves the last frame.
    - `wait_for_main_menu`'s body became `wait_for_screen`, so the dialog wait shares it. Its behaviour for the menu is unchanged.
    - New helpers: `_MissedLooks`, `FrameStability.restart`.
    - `after_link` and `after_render_load` are removed from `WAITS`, with no switch back.
  - Tests: 11 new tests in `test_android_polling.py`. In `test_load_course.py`, 3 new and 2 rewritten: the loading-screen check now runs on the capture, after the poll, and the confirm dialog is refused only after the last tap. The scripted frame runs in `test_load_course.py` and `test_render_finish.py` now include the dialog and the settled frames the polls read.
- **Evidence:**
  - `task_check`: `s58-t12: in scope -- 5 files changed since open commit 272d6a1, all declared`.
  - The three scoped files, serially: 75 passed.
  - Full suite (`-n 3`): 1894 passed, 66 skipped, 5 failed, all in `tests/test_probe_plate_boundary.py`. The failing tests are `test_a_refused_screen_is_retried_once_and_can_recover`, `test_two_refusals_in_a_row_stop_and_stay_recorded`, `test_the_screenshot_is_not_named_png_png`, `test_each_attempt_writes_its_own_frame` and `test_each_menu_wait_an_arm_ran_is_recorded_on_the_arm`. The cause: `_ScriptedAdb` serves the menu on even screencaps and the scripted capture on odd ones. The new stillness poll therefore reads menu, capture, menu, capture... and never settles. The menu is near-white, so it restarts the streak each time. The fix belongs in the test: serve by phase, not parity. Serve the menu from the force-stop until the first tap, then the scripted frame for that attempt.
  - Mutation check: with `refuse_near_white=False` in `load_course`, `test_load_course_waits_out_a_loading_screen` fails (`OracleFrameError`). Reverted.
  - `ruff check` passes on the four changed source and test files.
- **Decisions made inside the task:**
  - The link waits for a signature, not for stillness. The dialog's own frames move 1.52-2.08 apart, because the menu behind it animates.
  - `after_load` stays fixed. Stillness can't tell a menu with the Tutorial hex from one with the loaded track, and either one animates. There is no frame to build a signature from.
  - The editor wait refuses near-white frames. This keeps a still loading screen from ending it (2026-08-23). It also keeps a frozen main menu from ending it, since the menu is 0.68 near-white.
  - Tolerance 0.05, not something looser. A settled editor is bit-exact, the control render must hash byte for byte, and 0.05 is already the "unchanged" line `watch_play_run` stops on.
  - The typed route's IME steps keep their fixed waits. `wait_for_node` fits them, but `test_android_foreground.py`'s fake answers no `uiautomator dump`, and that file is outside this task's scope. Wiring it here would time out every typed-route test in that file.
  - Cleanup's waits (`after_back`, `after_delete`) stay fixed. Their screens are unmeasured (#25), and `scripts/probe_finish_frames.py` (out of scope) still reads them.
  - `after_tap` stays. It paces input on every tap in the module, `watch_play_run`'s included, and it isn't a wait for a screen.
- **For the record:**
  - Plan item 3: `after_link` and `after_render_load` are polls on branch `s58-t12`. `after_load` is still a sleep, for the reason above. Merge after the live run below.
  - Triggered-review row "the two Unity-surface waits": `after_render_load` is wired. `after_load` cannot be polled by stillness, because its screen is the animating main menu. Keep the row until it has a signature.
  - `FRAME_STABILITY_TOLERANCE` = 0.05, measured from the frames named above.
  - Broken window, not fixed: `tests/test_frame_stability.py`'s docstrings still call the tolerance unmeasured. That file is out of scope.
- **Friction:** This worktree refuses compound shell commands, so every calibration script went into the scratchpad and ran as its own call.
- **Next:**
  0. A task that declares `tests/test_probe_plate_boundary.py`: make `_ScriptedAdb` serve by phase (the menu from the force-stop to the first tap, then that attempt's scripted frame) instead of by parity. Then rerun the full suite.
  1. The live proof, before merging: `uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-finish`. It loads by link, so it runs both new polls, and it must hash to `6a0e12a3...` (D115; exit 4 otherwise). A deliver boot proves it too, since its controls load by link through `load_course`.
  2. To poll `after_load`: one live load that saves a frame every 0.5 s from the "Load track" tap until the editor opens. That gives a signature of the menu showing the loaded track, and how long it takes to appear.
  3. To poll the typed route: give `test_android_foreground.py`'s `FakeAdb` a `uiautomator dump` answer, then wire `wait_for_node` into the IME steps.
