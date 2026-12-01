# s55-t5 — `render_course` keeps the frame before play and the last frame

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** a render with `detect_finish` saves its before-play and last frames beside its screenshot, so a surprising verdict can be re-read offline. s54-t7 couldn't re-read `WLTPUBTGFJ`'s first run for exactly this reason (plan item 16).
- **Scope:** `traxgen/android.py`, `scripts/render_course.py`, `tests/test_render_finish.py`, `tests/test_render_course_script.py`.
- **Budget:** 30 minutes, with no renders.
- **Done check:**
  1. *Step:* write `<name>_before_play.png` and `<name>_last.png`, return their paths in `RenderResult`, and have the CLI print them.
  2. *True after:* a faked finishing run leaves both files on disk, byte-identical to the frames the readings used.
  3. *Miss cases:* the files are written from the screenshot rather than the play frames; nothing is written when the watch fails; the files are written on a refused screen.
  4. *Reads:* the test's tmp dir.
  5. *Check:* tests compare the files' bytes with the fake's before and last frames, and assert none exist on a refused screen.
- **Outcomes declared before any live run:** none, because there is no live run.
