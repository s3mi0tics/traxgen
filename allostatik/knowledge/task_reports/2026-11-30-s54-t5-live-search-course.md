# s54-t5 — a course `generate --search` hands out, rendered and judged by its trail

**Status:** OPEN

**In one paragraph:** _written at close_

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
