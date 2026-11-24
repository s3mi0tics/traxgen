# s53-t2 — the control render, live, with the same-boot retry

**Status:** OPEN

**In one paragraph:** _written at close_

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
