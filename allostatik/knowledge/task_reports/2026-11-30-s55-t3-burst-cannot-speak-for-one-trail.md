# s55-t3 — a board-wide burst cannot finish an unread trail beside others

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** when the trail is unread and the board had more than one trail, a burst saying finished is no verdict, because the burst may belong to another marble. A burst saying not finished still decides, since then no marble finished.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Budget:** 30 minutes, with no renders. s55-t2's saved runs are the live evidence.
- **Done check:**
  1. *Step:* change `decide_finish`, add tests, and re-judge s55-t2's runs.
  2. *True after:* `WLTPUBTGFJ` and `W6FS6WRBNE` give `unjudged`, not `finished`. Single-trail unread runs still go to the burst. The other nine s55-t2 verdicts are unchanged.
  3. *Miss cases:*
     - The rule keys on the number of pads rather than the number of trails seen.
     - A burst saying not finished on a multi-trail board is also discarded, which loses a correct verdict.
  4. *Reads:* s55-t2's saved runs through `probe_trail_cases --judge`.
  5. *Check:* `--judge` prints `verdict unjudged` for those two, and the same verdict as s55-t2's report for the other nine.
- **Outcomes declared before any live run:** none, because there is no live run.
