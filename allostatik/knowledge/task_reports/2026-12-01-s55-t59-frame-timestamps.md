# s55-t59 — s55-t45's recommendation: a finer run clock for race mode.

**Status:** DONE

**In one paragraph:** `probe_finish_frames.watch`, which `scripts.deliver` also calls, now writes a clock into every frames.json: `before_time` (0.0, when the before-play capture returned), `tap_time` (when the play tap returned) and `frame_times` (when each `after_NN.png` capture returned), all in seconds from the before frame. A run's start is then known to the clock rather than to the ~1.3 s gap s55-t45 had to infer from file times. Every existing key and the stopping rule are unchanged; the clock is a `clock=` argument defaulting to `time.monotonic`, so tests drive `watch` with a fake phone and a fake clock. No live run: the first real frames.json with these fields will come from the next probe or deliver run.

## Open (written before the work)

- **Goal:** `probe_finish_frames.watch` (used by deliver) records each frame's capture time and the play tap's time in frames.json. Third wave of parallel work after Colby's "use it all".
- **Scope:** scripts/probe_finish_frames.py, tests/test_probe_finish_frames.py.
- **Budget:** 30 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* frames.json carries `tap_time` and `frame_times`; offline tests with a fake clock.
  3. *Miss cases:* a claim without evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.

## Close

- **What happened:** `watch` takes `clock: Callable[[], float] = time.monotonic` and reads it where it already read `time.monotonic()` (the tap, the loop bound, each frame's stamp, `seconds`), plus once right after the before-play capture as the origin. The return dict gains `before_time`, `tap_time` and `frame_times` (rounded to 3 decimals, relative to the origin). The stamps `watch` already collected for `median_interval` are the `frame_times`, so the two cannot disagree.
- **What changed:** `scripts/probe_finish_frames.py` (signature, docstring, three keys), `tests/test_probe_finish_frames.py` (four tests: stops where it always has, 7 frames on the scripted run; times increase with `tap_time` before the first frame and exact values pinned against the fake clock; the key set is the old eleven plus the three new; the 60 s bound still stops a run that never settles).
- **Evidence:** `s55-t59: in scope -- 2 files changed since open commit 4c9a7a4, all declared`; suite `1605 passed, 57 skipped, 1 deselected in 309.56s`; `ruff check` clean on both files. `ruff format --check` would reformat `probe_finish_frames.py`, but only in `main()`, untouched here (the file at HEAD fails it the same way).
- **Decisions made inside the task:** the origin is the moment the before capture *returned*, so `before_time` is 0.0 by definition; `tap_time` is when `tap()` returned, the same instant the old `start` used, so the bound measures from the same point as before. Times are rounded to the millisecond, finer than adb's jitter. The test frames are fakes injected by monkeypatching the device calls (a *fake*: a stand-in object that behaves like the phone without one), and the clock steps a fixed 0.25 s per read so every timestamp is predictable.
- **For the record:** `plan.md`, *What is true now*: "`probe_finish_frames` and `deliver` write `tap_time` and `frame_times` (seconds from the before frame) into frames.json, so a run's start is timed by the clock, not inferred from file times (s55-t59). No live frames.json carries them yet." s55-t45's open question on a finer clock: the grab-time half is built; video stays open.
- **Friction:** the ledger's `TASK-OPEN s55-t59` names `base=d8c31c9`, while the worker was told to branch from `4c9a7a4`; `task_check` read the open commit as 4c9a7a4 and passed. Also, one compound shell command (a Python heredoc editing the test file) was refused by the worktree guard as "too complex to verify"; plain Edit calls worked.
- **Next:** `scripts.analyze_run_times` reading `tap_time`/`frame_times` when present, falling back to file times (out of this task's scope by instruction).
