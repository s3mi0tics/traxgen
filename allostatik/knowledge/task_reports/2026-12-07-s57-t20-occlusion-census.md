# s57-t20 — how often something hides the goal, and whether earlier frames see the marble arrive

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Count, over every judged run on disk and over the generator's own search, how often a goal is drawn under something (a level, a raised piece, a tower, a rail), how the trail reader judged each, and whether the run's earlier frames (not just the last) show the marble reaching the goal; and say what frame spacing would have been needed to catch it.
- **Scope:** scripts/occlusion_census.py,tests/test_occlusion_census.py
- **Budget:** 3 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `uv run python -m scripts.occlusion_census` prints: (1) judged runs on disk with a hidden goal, by what hides it, with the reader's verdict and the label where one exists; (2) for each, whether any earlier frame shows the marble (or its trail head) within the in-goal radius of the goal, and the gap between frames around that moment; (3) the share of the search's VALID routes (rails and levels on, deliver's depth) whose goal is hidden, by goal kind and rotation; tests on synthetic frames and layouts cover the hidden test and the marble-in-earlier-frame test.
  3. *Miss cases:* 'hidden' decided by eye rather than by the same geometry the reader uses to refuse; a marble found in an earlier frame that is really another marble or a sparkle; runs with no frame_times counted for spacing; the search share computed at a depth different from deliver's without saying so.
  4. *Reads:* `screenshots/deliver/*`, `screenshots/height_pieces/`, `screenshots/trail_cases/`, their frames and frames.json (`frame_times`, `tap_time`); `traxgen/trail.py` (its refusal for a goal drawn under the raised part); `scripts/night_coverage.py` / `route_search` for the search share; s57-t2, t14 and t18 reports.
  5. *Check:* the script's three tables quoted in the report, with counts that add up to the runs read.
- **Outcomes declared before any live run:** none, because there is no live run. Expected: hidden goals are a small share of runs on disk (s57-t2 found 5 of 43 level runs) but a larger share of the search for some kind-rotation pairs (CATCH r4 is all of them); earlier frames at ~0.57 s spacing catch the marble near a hidden goal in some but not all cases.

## Close

_written at close_
