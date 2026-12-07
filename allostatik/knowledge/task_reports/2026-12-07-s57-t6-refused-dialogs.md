# s57-t6 — the load check refuses the Load track and Track not found dialogs (plan item 18)

**Status:** STOPPED — needs Colby: the two dialog signatures belong in `traxgen/data/refused_screens/`, which is outside this task's scope. They are ready as one commit on branch `s57-t6-signatures`. May a new task declare that folder and merge it?

**In one paragraph:** Both dialogs have real frames on disk, from s41-t3, and both now have signatures built the same way as the build tutorial's: 150x67, BOX. Every Load-track and Track-not-found frame on disk sits within 1.9 of its signature. The nearest screen that is not a dialog is 38.2 away. The main menu is 48 away and the control render 91. `load_course` refuses either dialog when they are in its set. The menu wait's timeout now saves its last frame and names the path. What is not done on this branch: the signatures sit in `tests/fixtures/frames/refused/`, so the tests pass them in by hand and the shipped set still holds only the build tutorial. The shipped folder was not in the declared scope.

## Open (written before the work)

- **Goal:** `load_course` refuses the 'Load track' and 'Track not found' dialogs, and the main-menu wait saves the frame it timed out on, closing plan item 18's last two points.
- **Scope:** traxgen/android.py,tests/test_refused_screens.py,tests/test_main_menu_wait.py,tests/test_load_course.py,tests/fixtures/frames/
- **Budget:** 2 hours, no renders; uses frames already on disk.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* the refused-screen set includes both dialogs, matched from real frames on disk; a menu-wait timeout leaves its last frame on disk and names the path; existing refused screens still refused, the menu still not refused.
  3. *Miss cases:* a dialog signature built from a synthetic image only; a signature that also matches the main menu or a rendered course; no real frame of a dialog found and the task claims it done anyway.
  4. *Reads:* s41-t3's frames (dialogs), `screenshots/` folders holding refused screens, `tests/fixtures/frames/`, `traxgen/android.py`.
  5. *Check:* the three test files passing, including a test per dialog on a real frame and a test that the control render and the main menu are not refused.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Found the frames. s41-t3's `screenshots/finish_frames/failed_typing/I4BA3N5V6Y/` holds 21 frames of the typed Load-track dialog, its field reading `II4`. `failed_typing/8I8EVU4NCU/` holds 37 of Track not found, and `failed_typing_2/I4BA3N5V6Y/` 5 more from the second session. I looked at each kind by eye.
  - Built the signatures from the two `rendered.png` frames, at 150x67 with BOX, as the build tutorial's was built.
  - Scanned all 3,252 screenshots on disk against both. Dialog frames: Load track 0.649-1.877 from its signature; Track not found 0.503-1.817 from its. The share link's confirm dialog ("Do you want to load the selected track"): 2.875-4.712 from the nearer signature. The two signatures are 4.826 apart. Nearest non-dialog: the keyboard over the Load-track dialog (`diag_s32/cold_after_code_field.png`), 38.242. Then the main menu, 48.3-49.0; the build tutorial, 75.8; rendered courses, 75.8 and up; the control `rendered_KN6F459ZR3.png`, 91.27 and 91.09.
  - So the threshold of 10.0 holds: 2.1x above the widest dialog distance, 3.8x below the nearest other screen.
  - The confirm dialog is the screen the link load expects before `load_track_button`. At 150x67 it matches the dialog signatures. `load_course` takes exactly one screencap, after its last tap, and only that frame is checked. So the confirm dialog is refused only if it is still up after the load, which means the load failed. A test pins the one-screencap-after-every-tap order.
  - `wait_for_main_menu` keeps its last readable frame. On a timeout it writes it to `timeout_frame_dir` (default `screenshots/menu_wait_timeout/`, read at call time) and puts `last frame saved: <path>` in the message, or in the note on `WrongForegroundAppError`. With no readable frame it says `no frame to save`. `reset_to_main_menu` passes the folder through, and `render_course` passes its own `screenshot_dir`.
- **What changed:**
  - `traxgen/android.py`: the dialog measurements and where the check applies, in the refused-screens comment; `load_course`'s docstring; `MENU_TIMEOUT_FRAME_DIR`, `_save_timeout_frame`, and the `timeout_frame_dir` argument on `wait_for_main_menu` and `reset_to_main_menu`.
  - `tests/fixtures/frames/refused/load_track.png`, `track_not_found.png`: the signatures.
  - `tests/fixtures/frames/`: `track_not_found_dialog.png` (s41-t3's second session), `load_track_link_dialog.png` (the share link's confirm dialog), `load_track_keyboard.png` (the nearest non-dialog), `control_KN6F459ZR3.png` (the control render). All 150x67, BOX, from 2400x1080 frames.
  - `tests/test_refused_screens.py`: 12 tests on the dialogs. `tests/test_load_course.py`: 7. `tests/test_main_menu_wait.py`: 6, plus a fixture that keeps every timeout frame in `tmp_path`.
- **Evidence:**
  - Full suite: `1 failed, 1750 passed, 1 deselected in 649.11s`. The failure is `tests/test_deliver.py::test_depth_3_with_rails_spreads_over_pads_and_kinds_quickly`, a file this task did not touch. Run alone it passed, `1 passed in 33.66s`. Other agents' suites were running on the same Mac at the time, so this looks like a timing flake under load.
  - The three test files: `test_refused_screens.py` 35 passed, `test_load_course.py` 15 passed, `test_main_menu_wait.py` 22 passed.
  - `s57-t6: in scope -- 13 files changed since open commit b095bc1, all declared`
  - No `screenshots/menu_wait_timeout/` folder after the suite ran, so no test wrote a timeout frame into the repo.
  - ruff check on the four files: all checks passed.
- **Decisions made inside the task:**
  - The two dialogs are two signatures, not one "dialog over the menu" signature. The nearest match names Load track or Track not found correctly on all 21 and 42 frames, so the name helps a reader.
  - The check stays where it was, on the captured frame only. A confirm dialog there is a failed load, so refusing it is right.
  - The share link's confirm dialog gets no signature of its own: the two signatures already refuse it at the capture (4.712 at most).
  - The timeout frame goes to a folder resolved at call time, so tests can redirect it. `render_course` uses its screenshot folder, so a render's frames stay together.
  - The signatures went to `tests/fixtures/frames/refused/`, not the shipped folder, because the shipped folder was not declared. Widening the scope after the work is not allowed.
- **For the record:**
  - `plan.md` item 18: the two dialogs have signatures from real frames (s41-t3), measured against 3,252 screenshots: dialogs within 4.712, the nearest other screen 38.242. They ship once `s57-t6-signatures` merges. The menu wait's timeout saves its last frame and names the path. Left after that merge: nothing of item 18's named points.
  - `plan.md`: after a dialog is refused, `render_course` still runs its four cleanup taps. No editor opened, so they land on the dialog or the menu. Untested live; a caller should reset before a retry.
- **Friction:** The open line's scope named `tests/fixtures/frames/` but not `traxgen/data/refused_screens/`, where every refused-screen signature lives. A task that adds a refused screen needs both.
- **Next:** a task that declares `traxgen/data/refused_screens/` and `tests/test_refused_screens.py`, `tests/test_load_course.py`, and merges `s57-t6-signatures`. That commit moves the two PNGs into the shipped folder, points the tests at `default_refused_screens()`, and updates the shipped-set test.
