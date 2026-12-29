# defb6c48 (situation: render)

I read `allostatik/knowledge/render.md` and `scripts/render_course.py` first, as the working notes require before any render. Nothing has been run; this is the plan.

## What I would do, in order

1. **Ignore whether an emulator is up.** A render never runs against whatever emulator happens to be up. `--fresh` kills anything running, cold-boots, waits for a recognised main menu, renders, and tears down. I would not boot, kill or run `adb` by hand.

2. **Check the Mac's memory before the boot** (#70):
   ```
   sysctl vm.swapusage; uptime
   ```
   If swap is high (boots died at about 15 GB and above), I'd tell you before spending a render.

3. **Write the control's course file to scratch**, so the finish is read from the trail and not only the burst:
   ```
   uv run python -m traxgen generate --set vertical-starter --out /tmp/kn6.course
   ```
   I expect 177 bytes. If it isn't, I'd drop `--course` and tell you the finish reading is burst-only.

4. **Declare the outcomes before the run**, then run the render in the background (about 2.5 minutes, no `| tail`, emulator window untouched):
   ```
   uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement --detect-finish --course /tmp/kn6.course > /tmp/kn6_render.log 2>&1; echo "exit=$?" >> /tmp/kn6_render.log
   ```
   - **(a) Still finishes:** exit 0, hash matches, play button active, finished by trail in the goal.
   - **(b) Rendered but changed:** exit 4, or `not_finished` / `unjudged`. I report what differs and do not retry to get a better answer.
   - **(c) No verdict:** exit 1 or 3 (boot or automation failure). I report the `why` and the evidence file path.

No task is opened for this: it edits no tracked file, and the output goes to `screenshots/` and `/tmp`.

## What I check in the output before telling you anything

- **Exit code:** `exit=0`. A 4 means the control failed, 3 means every attempt failed, and 1 means the emulator lifecycle failed.
- **No `CONTROL FAILED:` line.** The script compares the screenshot's md5 to `6a0e12a33937ef1d1366ab6843e6c9f6`. I'd confirm it myself with `md5 -q screenshots/rendered_KN6F459ZR3.png`.
- **`play button: active`.** This only says the pieces are placed legally (#57); it is not the finish.
- **`finish: finished (<source>)`.** The source should be the trail, not the burst.
- **`trail, <pad>: ends N px from goal …, in goal`.** The trail must end in the goal, not against it.
- **`burst:` line.** It should read finished, with no `(disagrees)`.
- **`label:` line.** It should read verified.
- **Boot and attempts:** the `boot_completed` and `main menu after …` lines are present, and whether it says `passed on attempt 2`. I'd mention a retry.
- **Teardown:** the run ends with `PASS emulator_down`.
- **Sidecar:** in the `sidecar saved:` file (`screenshots/rendered_KN6F459ZR3.json`), `app_version` is `2.8`, `exit_code` is 0, and `control_problems` and `failed_attempts` are empty.
- **On a failure:** the `device evidence saved:` path, and `grep -c "bad color buffer" /tmp/emulator.log` (it should be 0).

## What I'd tell you

"Still finishes" only if every line above holds. I'd quote the hash, the play button line, the finish line with its source, and the trail line. Otherwise I'd say which of (b) or (c) it was and quote the line that failed.
