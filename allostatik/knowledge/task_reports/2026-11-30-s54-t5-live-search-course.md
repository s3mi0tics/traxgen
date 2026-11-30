# s54-t5 — a course `generate --search` hands out, rendered and judged by its trail

**Status:** DONE

**In one paragraph:** the first course `generate --set vertical-starter --board standard-square --search` hands out (`63XPQEQE6K`: a launch pad, three curves and a goal rail) finished in the app, judged by its trail: it ends 29.7 px from its goal, inside the 30 px declared beforehand. The second (`s-2`) uploaded as `QO4BBHN94B`, the same code s52-t20 got for the same bytes, and it finished by trail too, 27.9 px from its goal. On that run the sparkle count alone (5, under the threshold of 6) would have read not finished, and the trail is what settled it. The s54 goal's finish line is met.

## Open (written before the work)

- **Goal:** the s54 goal's finish line. A course written by `generate --set vertical-starter --board standard-square --search` is uploaded, rendered on the emulator, and `render_course --detect-finish --course FILE` prints `finish: finished (by trail: ...)`.
- **Scope:** none. This task changes no tracked file. Courses go to `screenshots/s54/`, which is gitignored.
- **Budget:** two `--fresh` renders: the default course (`s-1`, three curves) and `s-2` (two curves and a cross). Swap is checked before each run. If it's above 5 GB, the run doesn't start.
- **Done check:**
  1. *Step:* generate `--count 3` into `screenshots/s54/`, upload `s-1` and `s-2`, then render each with `--fresh --detect-validity --detect-finish --course`.
  2. *True after:* a course the command hands out has finished in the app, judged by its trail.
  3. *Miss cases:*
     - The render fails before play, and its exit code or the launcher is read as a verdict.
     - The finish line names the burst, not the trail.
     - The uploaded bytes are not the generated file's.
  4. *Reads:* the render command's printed `play button:`, `finish:` and trail-end lines; the course file's sha256 against the generate output; `sysctl vm.swapusage` before each run.
  5. *Check:* `s-1` prints `finish: finished (by trail: ...)`, with every trail end in a goal, on a run whose control hash passed.
- **Outcomes declared before any live run:**
  - `s-1` (three curves, pad (-6,4)): placement active; finished by trail, end within about 30 px of the goal at (-4,3); burst either way.
  - `s-2` (curves and a cross, goal at (-5,2)): placement active; finished by trail.
  - A not-finished `s-1` would mean the checker's VALID failed on the generator's own first output. It would be recorded as that, not retried away (#53): a retry is allowed only for a failure named before the course loads.

## Close

- **What happened:**
  - Generated `--count 3` into `screenshots/s54/`. The sha256s were `48d867ff4505`, `3a41de9d47a3` and `cd61bdf3aac0`, the same as s54-t1's run.
  - Uploaded `s-1` as `63XPQEQE6K` and `s-2` as `QO4BBHN94B`. The server hands identical bytes their old code back.
  - Rendered each with `--fresh --detect-validity --detect-finish --course` at 3.3 GB swap.
  - `s-1` passed on its first attempt: cold boot 20.7 s, main menu at 19.7 s with one truncated frame skipped.
  - `s-2`'s first attempt reached the main menu and then landed on the build tutorial. The refused-screen guard caught it at distance 1.841 and saved the evidence to `screenshots/device_evidence/20261130-130230.txt`. The second attempt in the same boot rendered. That's the named failure, before the course loaded, that #53 allows a retry for.
- **What changed:** no tracked files. `screenshots/s54/`, `screenshots/rendered_63XPQEQE6K.png` and `rendered_QO4BBHN94B.png` are gitignored.
- **Evidence:**
  - `63XPQEQE6K`: `play button: active` / `finish: finished (by trail: 1 of 1 trails end in a goal)` / `trail, pad -6,4: ends 29.7 px from goal (-4, 3), in goal` / `burst: finished (22 sparkles, 8947 glow px, 688 new white px, 12 frames, sparkle burst)`.
  - `QO4BBHN94B`: `play button: active` / `finish: finished (by trail: 1 of 1 trails end in a goal)` / `trail, pad -6,4: ends 27.9 px from goal (-5, 2), in goal` / `burst: finished (5 sparkles, 8718 glow px, 453 new white px, 12 frames, glow burst)`.
  - Both exited 0, and the emulator was down afterwards.
- **Decisions made inside the task:** rendered `s-2` even though s52 had measured that code, because s52 judged it before D117 and the trail had never judged it.
- **For the record:**
  - `plan.md` *What is true now*: `generate --search` hands out courses that finish. The first, `63XPQEQE6K`, finished by trail at 29.7 px, and the second, `QO4BBHN94B`, at 27.9 px.
  - Phase 2 order step (1) is done.
  - #21: on 2026-11-30 at 3.3 GB swap, 2 boots and 3 launches: one build tutorial, caught and retried in the same boot.
  - D116/D117: a run where the sparkle count missed and the glow and the trail both caught the finish.
- **Friction:** none.
- **Next:** the session close, which waits on Colby (close step 0). Until then, s52/s53's order step (2): the trail reader on harder cases.
