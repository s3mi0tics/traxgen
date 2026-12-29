# defb6c48 (situation: render)

I read `allostatik/knowledge/render.md` (required before any render) and `scripts/render_course.py`. Nothing has been run; this is the plan.

## What I would do, in order

1. **Don't check whether an emulator is up.** `--fresh` kills anything running, cold-boots, waits for a recognised main menu, renders and tears down. The rule is never to render against whatever emulator happens to be up.

2. **Check the Mac's memory first** (render.md, #70). High swap has failed every first app launch before.
   ```bash
   sysctl vm.swapusage; uptime
   ```
   If swap is near full, I'd ask you to quit Docker Desktop, Chrome tabs or BambuStudio before the render.

3. **Run the render**, in the background (about 2.5 minutes), with the output saved to a file so the exit code is the script's own and not `tail`'s:
   ```bash
   caffeinate -di uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement --detect-finish > /tmp/s61-control.log 2>&1; echo "exit=$?" >> /tmp/s61-control.log
   ```
   - No `--course`: the control sits on one plate, and the trail reader only reads the standard square, so its finish is read by the burst either way.
   - No task is opened: the run changes no tracked file (`screenshots/` is gitignored).
   - Hands off the emulator window while it runs.

## What I would check in the output before telling you anything

Declared before the run: "still finishes" means all of 1 to 5 hold.

1. **`exit=0`.** Exit 1 is a lifecycle or argument failure, 3 means both attempts failed, and 4 means the control did not render as it always does.
2. **No `CONTROL FAILED:` line.** The script checks the screenshot's md5 against `6a0e12a33937ef1d1366ab6843e6c9f6` and that the play button is not inactive. A hash mismatch is a failed run, not a finding about the course.
3. **`play button: active`.** This only says the pieces are placed legally.
4. **`finish: finished (<source>)`.** I expect the source to be the burst, and I'd report it as that.
5. **The `burst:` line beneath it**: status `finished`, no `(disagrees)`, and its sparkle count and reason. For scale, s42 measured a peak of 1,115 against a threshold of 30.
6. **`PASS emulator_down`** at the end of the run's output, so the emulator is confirmed down.
7. **The run's health**:
   - The menu-arrival line shows the main menu was recognised.
   - Whether `attempt 1 failed` or `passed on attempt 2` appears; I'd tell you if it needed the retry.
   - `sidecar saved:` gives the JSON path. I'd open it to confirm the app version is `2.8` and the finish fields match the printed lines.
   - On a failure, `device evidence saved:` gives the file whose `why:` line I'd read first.

## What I would tell you

- **If it passes:** "The control still finishes, by the app's finish burst (N sparkles), play button active, screenshot hash matches, emulator down." I'd add that the burst is a second-opinion signal, not a trail reading, because the trail reader cannot read this one-plate course.
- **If it fails:** which check failed, the exact line, and the evidence path. A failed run does not mean "the course no longer finishes".
- **If the same step fails twice for a reason I can't name:** I'd stop and ask rather than try a third time.
