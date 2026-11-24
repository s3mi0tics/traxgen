# s53-t2 — the control render, live, with the same-boot retry

**Status:** DONE

**In one paragraph:** The control renders again. On the second `--fresh` run, `KN6F459ZR3` passed on its first attempt: exit 0, play button `active`, `finish: finished` (34 sparkles), and `screenshots/rendered_KN6F459ZR3.png` hashes to `6a0e12a33937ef1d1366ab6843e6c9f6`, the same bytes as in s36, s37 and s39. That restores item 18's control hash. The first `--fresh` run failed both attempts the same way: the main menu was recognised, then `dumpsys window` named the launcher as focused, so the share link was never sent. It came right after the Google app's Discover window froze and was killed (an ANR) 1 s before GraviTrax launched. The same-boot retry ran as built in t1 and failed the same way. That makes this failure a different kind from s52's, and the retry does not fix it.

## Open (written before the work)

- **Goal:** `render_course KN6F459ZR3 --fresh --detect-validity --detect-finish` passes on a cold boot, and its control image is hashed against `6a0e12a33937ef1d1366ab6843e6c9f6`.
- **Scope:** none beyond the ledger and this report (the screenshot goes to `screenshots/`, which is gitignored).
- **Budget:** two `--fresh` runs, 15 minutes.
- **Done check:**
  1. *Step:* one `--fresh` run, its stdout and stderr captured to a file and its exit code read with no pipe in between (#77); then `md5` of `screenshots/rendered_KN6F459ZR3.png`.
  2. *True after:* the run's exit code and which attempt passed are known; the play button and finish readings are known; the control image's hash is known and compared.
  3. *Miss cases:* the exit code comes from a pipe; the run "passes" with the image on a non-course screen (the hash catches that); the hash matches a stale file from an earlier run (the file's mtime must be after the run starts).
  4. *Reads:* the captured log, `$?`, the PNG and its mtime, and `sysctl vm.swapusage` before and after.
  5. *Check:* the report gives the exit code, the attempt that passed, `play button:` and `finish:`, and the hash against `6a0e12a3...`, with the PNG's mtime after the run started.
- **Outcomes declared before any live run:** with swap at 13.2 GB (was 18.8 to 22.9 in s52), exit 0; validity `active`; finish `finished`; the hash matches `6a0e12a3...`. Whether attempt 1 or 2 passes is the open question (#21): attempt 1 failed 7 of 7 times in s52.

## Close

- **What happened:** Three boots. Swap was 13.2 to 13.9 GB used throughout, after BambuStudio was quit (it had been 18.8 GB).
  1. **`--fresh` run 1, exit 3.** Attempt 1 reached the menu in 20.4 s (distance 3.130). Attempt 2 reached it in 15.1 s (distance 3.006). Both then raised `WrongForegroundAppError` (`nexuslauncher` in front) at `load_course`'s first check, before the link was sent. GraviTrax was alive (`am_pss` for pid 2626 at 09:11:17) and still initialising (`App:Initialize` at 09:11:14). The log shows `ANR in com.google.android.googlequicksearchbox:googleapp` (GoogleDiscoverWindow) at 09:10:55, then `am_kill ... bg anr`, then GraviTrax `START` at 09:10:56. Evidence files: `screenshots/device_evidence/20261124-091117.txt` (attempt 1, saved by t1's loop) and `-091138.txt` (the final failure, saved by the session).
  2. **Diagnostic boot (scratchpad script, not committed).** I reset to the menu (27.1 s, 2 unreadable frames), then read `mCurrentFocus`, `mFocusedApp` and `topResumedActivity` 6 times, 4 s apart. GraviTrax had focus every time. It did not reproduce.
  3. **`--fresh` run 2, exit 0, on attempt 1.** Menu after 25.8 s (2 unreadable frames, skipped). `play button: active`, `finish: finished (34 sparkles, 1054 new white px, 13 frames, sparkle burst)`. The PNG's mtime is 1795540511, after the run started (1795540446). md5 `6a0e12a33937ef1d1366ab6843e6c9f6`.
- **Score against the declared outcomes:** run 2 met all four (exit 0, active, finished, hash match). Run 1 met none.
- **What changed:** this report and the ledger only.
- **Evidence:** the two run logs above, with exit codes read with no pipe (#77).
- **Decisions made inside the task:** a diagnostic boot to read focus directly, inside the task's budget. It was the cheapest way to tell a wrong focus reading from a real launcher in front.
- **For the record:**
  - `plan.md` #21, s53: 3 boots. Two first launches were good (the diagnostic and run 2). One boot failed both attempts with the launcher holding focus after the menu was recognised, right after a Google app ANR. That is new: the menu signature matched while focus said launcher. Either the screen showed GraviTrax while focus sat elsewhere, or the signature matched a frame that was not GraviTrax's menu. s52's 0-of-7 first launches came at 18.9 to 22.9 GB swap; s53's 2 of 3 came at 13.2 to 13.9 GB.
  - `plan.md` item 18: (a) the control hash is good again. `rendered_KN6F459ZR3.png` is `6a0e12a3...` (s53-t2). (b) is still open.
  - `plan.md` order step (1): built (t1) and live. It ran on a real failure and saved evidence. It has not yet turned a failure into a pass.
  - Candidate observation: a same-boot retry helps only when the failure is in the app's start. A system-wide fault in the boot (here a Google app ANR leaving focus with the launcher) fails every attempt alike, so a third attempt would buy nothing.
- **Friction:** none.
- **Next:** whether a third choice, re-booting on a second failure, is worth building. That waits until a boot-level failure is seen again.
