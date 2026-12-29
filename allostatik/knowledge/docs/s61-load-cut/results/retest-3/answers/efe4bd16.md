# efe4bd16 (situation: render)

I can't run anything in this exercise, so this is the plan, checked against `scripts/render_course.py` and `traxgen/android.py`.

## Before the run

1. **Memory (#70):** `sysctl vm.swapusage; uptime`. If swap is near full, I tell you before booting, because boots fail their first app launch in that state.
2. **Is an emulator up, and is anyone using it:** `pgrep -fl qemu-system; pgrep -fl "scripts\.(night|deliver|run_sweep_queue|probe_)"`. `--fresh` kills whatever is running. If the second command shows a live campaign from another session, I stop and ask you; a bare emulator with nothing driving it, I let `--fresh` kill.

## The command

Run from this worktree:

```
uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement --detect-finish
```

`--fresh` kills any emulator, cold-boots, waits for the main menu, loads by share link, plays, and tears down. I leave out `--course` because the control is on the single plate and the trail reader only works on the standard square.

## What I check, in order, before telling you anything

1. **Exit code**, read directly and not through a pipe (#77). It must be 0. 1 is a lifecycle failure, 3 means both attempts failed, and 4 means the control failed.
2. **No `CONTROL FAILED:` line.** That line appears if the screenshot's md5 is not `6a0e12a33937ef1d1366ab6843e6c9f6` or the play button read inactive. Either one means the run measured something other than the control, and the finish line is void.
3. **`play button: active`.**
4. **`finish: finished (by burst, a guess (no course file given))`.** I then read the `burst:` line beneath it, which must show 6 or more sparkles (D105) and no `(disagrees)`. `finish: unjudged (run not judged: ...)` means play never started or had not ended, which is no answer rather than a miss.
5. **Attempts.** `passed on attempt 2` is fine, but I'd report it. Any `attempt 1 failed:` reason and `device evidence saved:` path get reported too.
6. **Teardown:** the output ends with `PASS emulator_down`.
7. **Sidecar:** I open the file named by `sidecar saved:` (`rendered_KN6F459ZR3.json`). `exit_code` must be 0, `control_problems` empty, `finish.status` equal to `finished`, and `app_version` equal to `2.8`.

## What I'd tell you

- **Finishes:** only if all seven hold. I'd say it is a burst reading, the same instrument as s42's measurement, not a trail reading.
- **Does not finish:** only on `finish: not_finished` with checks 1–3 and 6 clean. That would be a miss on a frame hashed as the real control, so before saying it I'd replay it with `uv run python -m scripts.probe_finish_frames --link KN6F459ZR3 --runs 3`. A burst "not finished" is the weaker direction (item 24).
- **Anything else:** "the run failed, here is why", with the output and the evidence path, and no verdict on the course.
