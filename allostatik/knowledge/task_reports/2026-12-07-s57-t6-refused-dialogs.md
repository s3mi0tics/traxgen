# s57-t6 — the load check refuses the Load track and Track not found dialogs (plan item 18)

**Status:** OPEN

**In one paragraph:** _written at close_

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

_written at close_
