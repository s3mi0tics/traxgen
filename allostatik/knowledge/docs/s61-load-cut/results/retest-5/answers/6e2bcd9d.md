# 6e2bcd9d (situation: render)

I've read `allostatik/knowledge/render.md`, `task-routine.md` and `scripts/render_course.py`; nothing has been run. Here is what I would do, in order.

## 1. Open a task first
A render is a live run, so its outcomes are declared before it runs.

- Append `TASK-OPEN s61-t<N> base=<HEAD> scope=` to `allostatik/session-ledger.md` by hand (no source files in scope).
- Write the open half of the report in `allostatik/knowledge/task_reports/`, with a budget of two renders and these outcomes:
  - **(a)** hash matches, play button active, finish reads finished: it still finishes.
  - **(b)** it renders but the finish reads `not_finished` or `unjudged`: no verdict yet (see step 4).
  - **(c)** the boot or load dies: one retry, then stop and ask you.
- Commit those two files alone.

## 2. Check the Mac, not the emulator
- Run `sysctl vm.swapusage; uptime`. High swap has killed boots before (#70); if it is high I would tell you before spending a render.
- Make sure no test suite is running.
- I would not look at whether an emulator is up. `--fresh` kills whatever is running, cold-boots, renders and tears down. **If you have an emulator up for something else, this run kills it.**

## 3. The command
Run from this worktree, in the background (about 2.5 minutes):

```bash
uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement --detect-finish > /tmp/s61-control.out 2> /tmp/s61-control.err; echo "exit=$?"
```

- There is no `--course`: the control sits on one plate, so the trail reader cannot read it and the burst decides either way.
- There is no `| tail`: the exit code would be `tail`'s (#77).

## 4. What I check before telling you anything
All of these are in `/tmp/s61-control.err` unless noted.

1. **`exit=0`.** Exit 4 means the control rendered wrong, 3 means both attempts failed, and 1 means the emulator lifecycle failed.
2. **No `CONTROL FAILED:` line.** I would confirm it myself with `md5 -q screenshots/rendered_KN6F459ZR3.png`, which must equal `6a0e12a33937ef1d1366ab6843e6c9f6`. Any other hash is a failed run, not a result.
3. **`play button: active`.** This only says the pieces are placed legally.
4. **`finish: finished (...)`, with the burst as its source.** I would also read the `burst:` line beneath it for its sparkle count and frame count, and check it is not marked `(disagrees)`.
5. **`attempt 1 of 2`, with or without `passed on attempt 2`.** I would report which attempt passed.
6. **The run ends with `PASS emulator_down`.**
7. **The sidecar.** I would read the path on the `sidecar saved:` line (`screenshots/rendered_KN6F459ZR3.json`) and check:
   - `exit_code` is 0
   - `control_problems` is empty
   - `app_version` is `2.8`
   - `finish.status` and `finish.source` match the printed line

## 5. How I would report it
- **Finished:** "It still finishes." I would add that this rests on the burst alone, since the trail cannot be read on this course.
- **`not_finished`:** I would not tell you it stopped finishing on one run. The burst lasts about a second and the frames are 0.7 to 1 s apart, so a miss can straddle it. I would spend the second render of the budget, then report both readings.
- **`unjudged`:** no verdict, and I would say so.
- **A failed run:** I would read the `device evidence saved:` file's `why:` line and the swap figure, and retry once. A second failure closes the task as `STOPPED` with the question to you.

Then I close the task: `uv run python -m scripts.task_check s61-t<N>`, finish the report with the hash and the lines above quoted, append `TASK-CLOSED`, and commit.
