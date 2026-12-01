# s55-t5 — `render_course` keeps the frame before play and the last frame

**Status:** DONE

**In one paragraph:** `render_course(detect_finish=True)` now writes `<name>_before_play.png` and `<name>_last.png` beside its screenshot. They are exactly the frames the burst and trail readings used, and `RenderResult.play_frames` returns their paths. The CLI prints `play frames saved: ...`. Nothing is written when play never ran or the screen was refused.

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

## Close

- **What happened:** frames are written right after `watch_play_run` returns and before either reading.
- **What changed:** `traxgen/android.py`, `scripts/render_course.py`, `tests/test_render_finish.py`.
- **Evidence:**
  - `task_check`: in scope.
  - `tests/test_render_finish.py`: 27 passed, and with the CLI tests, 40 passed.
  - The new tests compare the saved bytes with the fake's frames, check that no files are written without `detect_finish`, and check that no `*_last.png` is written on a refused screen.
  - ruff's N818 on `android.py:180` (`UiConditionTimeout`) is pre-existing and was not touched.
- **Decisions made inside the task:** none beyond the file names.
- **For the record:** `plan.md` item 16: the render half of "render_course writes no sidecar" is partly done, since the frames are kept. A JSON sidecar is still owed.
- **Friction:** none.
- **Next:** s55-t6, the build palette (`generate --pieces`).
