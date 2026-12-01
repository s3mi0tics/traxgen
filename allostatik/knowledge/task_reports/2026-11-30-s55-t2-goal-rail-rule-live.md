# s55-t2 — the goal-rail direction rule, live: every wrong rotation and a near-pad miss

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** check s55-t1's rule on live runs. That means negative cases that give a goal rail every wrong rotation, a miss beside a second pad two cells away, and the s54-t6 positives as regression.
- **Scope:** `scripts/probe_trail_cases.py`, `tests/test_probe_trail_cases.py`. The courses and frames go to gitignored `screenshots/`.
- **Budget:** one `probe_finish_frames --link` boot for about 10 codes, with swap checked first (stop above 5 GB). A second boot only if the first dies.
- **Cases and declared outcomes** (the verdict is `trail.judge_trail` on the saved last frame with the case's course file):
  - `miss` (NEJM79WSO7, goal turned 1): **not finished or unread, never finished.**
  - `miss_turn2` .. `miss_turn5` (new; the same route, goal turned 2 to 5 steps past catching): **never finished.** I don't predict which of not finished and unread each one gives.
  - `one_misses` (WLTPUBTGFJ): **never finished.** s54-t6 read it finished (a false finish at 15.3 px).
  - `near_one_misses` (new; `two_near` with its first route's goal turned 1): **never finished.**
  - `long` (CM6U8242HX), `two_far` (T8BHWZYO9R): **finished by trail.**
  - The base route `63XPQEQE6K` (s54-t5): **finished by trail.**
- **Done check:**
  1. *Step:* build and upload the new cases (existing ones keep their codes), play all codes in one boot, then judge each saved run with its course file.
  2. *True after:* every declared outcome is compared with the run's verdict.
  3. *Miss cases:*
     - A run judged with the wrong course (sha256 mismatch).
     - A failed load counted as a verdict.
     - A case with no trail read counted as agreeing.
     - The judge reading an older run folder of the same code.
  4. *Reads:* `cases.json` (sha256 and code), each run's `frames.json` and frames, and the `--judge` output.
  5. *Check:* `probe_trail_cases --judge` prints, per case, the declared outcome, the trail verdict, the burst and match yes or no, using the newest run folder. Any finished verdict on a negative case is a mismatch.
- **Outcomes declared before any live run:** as listed above.
