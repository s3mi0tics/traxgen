# s55-t72 — #39's last check: are EC5F4HNDRB's flagged rails drawn?

**Status:** DONE

**In one paragraph:** loaded by link (exit 0, play button active) and read by eye on the before-play frame: both flagged spans, rail 5 and rail 14, have a rail drawn along them. So the second declared outcome, by one look: the five rails 16-21 past the limit are not simply saved-but-undrawn, against s55-t71's best-supported reading. Low confidence: the red marks are `trail.screen_point` estimates, and `STANDARD_SQUARE_SCREEN` is off by about 17 px (s55-t62), with other rails passing near both spans. #39 stays open on this population.

## Open (written before the work)

- **Goal:** load the app-saved corpus course `EC5F4HNDRB` by link and look at its before-play frame for rails 5 and 14, which join pieces 22 small stackers apart over 2 cells (s55-t71).
- **Scope:** none.
- **Budget:** one boot.
- **Outcomes declared before any live run:** rails missing means saved-but-undrawn is measured (#39 closes); rails drawn means the limit has an exception tied to saved files.
- **Done check:**
  1. *Step:* the load, then a look.
  2. *True after:* one of the two.
  3. *Miss cases:* a failed load read as missing rails.
  4. *Reads:* the frame.
  5. *Check:* the frame.

## Close

- **What happened:** `probe_finish_frames --link EC5F4HNDRB`, one boot, exit 0, validity active. Rail endpoints marked from `trail.screen_point` (heights 8/30 and 7/29) on the before frame (`$TMPDIR/ec5f_rails.png`, not kept). A grey rail runs between each pair of marks.
- **What changed:** nothing in the repo.
- **Evidence:** one frame, read by Claude; not a check.
- **Decisions made inside the task:** called it drawn rather than inconclusive, since both spans show a rail end to end; the confidence is stated instead.
- **For the record:** `plan.md` #39: EC5F4HNDRB's rails 5 and 14 (16-21 past the limit) look drawn on a link load (s55-t72, by eye). The cheap test that settles it: rebuild the course without those two rails and diff the before frames.
- **Next:** that diff.
