# s55-t4 — a raised launch pad, and a trail's end found along the trail (#37)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** the trail reader reads PROBOOK12-family runs, where the launch pad stands on two stacker towers. Three changes:
  - Pads and goals sit at a screen point raised by their stack height.
  - A trail is joined across small gaps where it passes behind pieces.
  - A trail's end is the far end along the trail rather than the pixel farthest from the pad. The pixel farthest from the pad lands mid-loop.
  This ports the s55 read-only investigation (prototype in the session scratchpad, `s55-37/raised.py`) with one change: every gap-joined trail beside a pad gets its own end, so a pad with two routes gives two ends.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `scripts/probe_trail_cases.py`, `tests/test_probe_trail_cases.py`.
- **Budget:** 90 minutes, with no renders.
- **Done check:**
  1. *Step:* heights from the course tree; the screen raise per small stacker taken from one geometric calibration (the lime tops of two plain 28-small stacks on `PROBOOK12/before.png`, not from trails); gap-joined components; two-sweep ends.
  2. *True after:* through `judge_trail` on s54-t7's 29 labelled runs:
     - no false finish;
     - all 11 raised runs readable;
     - finishes read finished, apart from any the report names;
     - s55-t2's 11 runs give the same trail verdicts or better (`95LZ9N3ISO` reads finished).
  3. *Miss cases:*
     - The raise constant is fitted to trail labels.
     - A two-route pad loses its second end, so a miss on one route hides.
     - Ground-level runs regress.
  4. *Reads:* the dataset JSON, frames on disk, and `probe_trail_cases --judge`.
  5. *Check:* the dataset test asserts 0 false finishes and lost finishes within a named set. It counts readable raised runs (11) and prints the confusion table, and `--judge` is compared line by line with s55-t3's output.
- **Outcomes declared before any live run:** none, because there is no live run.
