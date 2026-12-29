# a7cfcef7 (situation: render)

**The command** (run from this worktree, in the background, since it takes about 2.5 minutes):

```bash
caffeinate -di uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement --detect-finish > /tmp/s61_control.log 2>&1; echo "exit=$?" >> /tmp/s61_control.log
```

`--fresh` settles the "may or may not be up" question: it kills any running emulator, cold-boots, waits for a recognised main menu, renders, and tears down whatever happens. I never render against an emulator that happens to be up.

One thing before I run it: `--fresh` kills an emulator another session may be using. If you have a night or another lane rendering right now, tell me and I wait.

**What I check in the output, in order, before I tell you anything:**

1. **`exit=0`**, read from the log file, not through a pipe.
   - `1` means the emulator lifecycle failed.
   - `3` means every render attempt failed.
   - `4` means the control rendered but not as it always does.
   - On anything but 0 the answer is "the run failed", not "it does not finish", and I read the `device evidence saved:` file.
2. **No `CONTROL FAILED:` line.** That line means the screenshot's md5 is not `6a0e12a33937ef1d1366ab6843e6c9f6`, or the play button read inactive, so the run measured some other screen.
3. **The main-menu arrival line is present** and there is no `render failed:` line, so the load started from a recognised menu.
4. **`play button: active`.** This only says the pieces are placed legally.
5. **`finish: finished (...)`.** This is the line that answers your question. I also read the `burst:` line under it: sparkles at 6 or more, a sane frame count, and no `(disagrees)`.
6. **`sidecar saved: <path>`.** I open that JSON and confirm `exit_code` 0, empty `control_problems`, `app_version` 2.8, and the same finish verdict.
7. **`PASS emulator_down`** as the run's last lifecycle line, so nothing is left running.

**A caveat on the finish line.** Without `--course`, the verdict will read `by burst, a guess (no course file given)`. The trail reader only works on the standard square, and I believe the control is a lone-plate course, though I have not confirmed that. The burst is the same instrument that measured this course in s42. A `finished` from it is strong; a `not_finished` is weaker, because frames can straddle the burst.

So if it reads `not_finished` or `unjudged`, I do not report "it stopped finishing". I look at the last play frame (`play frames saved:`) for where the trail ends, run it once more, and report both readings.

If the boot fails on its first app launch, I read `sysctl vm.swapusage` and `uptime` before blaming the emulator.
