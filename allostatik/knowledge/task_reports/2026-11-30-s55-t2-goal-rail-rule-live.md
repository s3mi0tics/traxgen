# s55-t2 — the goal-rail direction rule, live: every wrong rotation and a near-pad miss

**Status:** DONE

**In one paragraph:** live, the direction rule never called a miss a finish. The goal rail was tried at all five wrong rotations of one route (`NEJM79WSO7`, `WBXSO9D4J2`, `PWTPXR7J46`, `VMMPLFGQ2J`, `Q4N6FDOW42`). Each trail ended 5.7-16.5 px from the goal centre, heading against the catch, and read unread. The burst then said not finished, which is right. The three positives (`7E42IYN64D`, `CM6U8242HX`, `T8BHWZYO9R`) finished by trail at 27-35 px. All 11 declared outcomes matched. **But the verdict is still wrong on two-pad boards:** on `WLTPUBTGFJ` and `W6FS6WRBNE` (one goal turned beside a pad that finishes), the turned pad's trail is unread, so the burst decides. The burst is board-wide and fires for the other pad's finish, so `decide_finish` says finished, a false finish. The fix is s55-t3.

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

## Close

- **What happened:** I added six cases to `probe_trail_cases`: `miss_turn2`..`5`, `near_one_misses` and `base`. I also added `--judge`, which reads each case's newest saved run with its course file, after checking the sha256 against the manifest. `--upload` now keeps the codes of unchanged cases, and six were uploaded. One `probe_finish_frames --link` boot played all 10 codes, every one on the first attempt. Swap was 2.9 GB at the start.
- **What changed:** `scripts/probe_trail_cases.py`, `tests/test_probe_trail_cases.py`.
- **Evidence:**
  - `task_check`: in scope. `tests/test_probe_trail_cases.py`: 36 passed. ruff is clean.
  - `--judge` output, one line per case. Trail verdict, then the burst, then the final verdict:
    - miss NEJM79WSO7 [run_1]: None (against catch, 16.3 px h5); not_finished, 0 sparkles; not_finished by burst. Match yes.
    - miss_turn2 WBXSO9D4J2: None (5.7 px h5); not_finished, 0; not_finished. Match yes.
    - miss_turn3 PWTPXR7J46: None (16.5 px h4); not_finished, 0; not_finished. Match yes.
    - miss_turn4 VMMPLFGQ2J: None (12.1 px h5); not_finished, 0; not_finished. Match yes.
    - miss_turn5 Q4N6FDOW42: None (6.3 px h5); not_finished, 0; not_finished. Match yes.
    - one_misses WLTPUBTGFJ: None (15.3 px h5 / 36.2 px h4); **finished, 6 sparkles; finished by burst.** Match yes on the trail, **but the verdict is a false finish.**
    - near_one_misses W6FS6WRBNE: None (30.9 px h5 / 44.9 px h4); **finished, 28; finished by burst.** Same as above.
    - base 7E42IYN64D: True (27.0 px h5); finished, 29. Match yes.
    - long CM6U8242HX [run_1]: True (34.8 px); finished, 30. Match yes.
    - two_far T8BHWZYO9R [run_1]: True (32.9 / 34.4 px); finished, 62. Match yes.
- **Decisions made inside the task:** the declarations covered the trail's verdict, not `decide_finish`'s. I report the verdict-level failure here rather than redefining the declaration after the fact.
- **For the record:**
  - `plan.md`, *What is true now*: the direction rule held live on every wrong rotation of a goal rail (5 of 5 unread, 0 finished).
  - On a board with more than one trail, a burst cannot speak for an unread trail (#81's follow-on). Fixed in s55-t3.
  - `observations.md`: a declared outcome on a component, here the trail, is not a declared outcome on the product's verdict. Declare both.
- **Friction:** none.
- **Next:** s55-t3, where `decide_finish` stops letting a board-wide burst decide when more than one trail was seen.
