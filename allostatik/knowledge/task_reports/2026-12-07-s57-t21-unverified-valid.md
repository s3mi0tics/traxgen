# s57-t21 — deliver hands out verified and unverified-valid courses; earlier frames upgrade what they can

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Colby's decision (s57): the track rules outrank seeing the ending. A course is *verified* when its trail ends in the goal; *unverified valid* when it passes every rule, the play button is active and the reader cannot tell (goal hidden or trail unread), with the burst recorded beside it but not upgrading it; *rejected* when the trail is seen to end elsewhere or the button is pale. `deliver` hands out verified and unverified-valid codes, labelled; coverage counts both and lists unverified separately; and when the last frame cannot tell, the reader looks at earlier frames (s57-t20: the trail head reached the hidden goal by frame 0-2 in 18 of 18) to upgrade to verified where the evidence is clear.
- **Scope:** scripts/deliver.py,tests/test_deliver.py,scripts/night_coverage.py,tests/test_night_coverage.py,traxgen/trail.py,tests/test_trail.py,scripts/render_course.py,tests/test_render_course_script.py,tests/test_render_finish.py
- **Budget:** 4 hours, no renders, no uploads.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `deliver` output and `deliver.json` carry a per-code label (verified / unverified valid / rejected) with the reason, and the printed hand-out list marks unverified codes; a course seen to miss is never handed out; `night_coverage` reports coverage counting both, with unverified placements listed; `trail` has an earlier-frames check used only on 'cannot tell', which never turns a seen miss into a finish; `render_course --detect-finish` prints the same three-way label; the planted-miss grader check (s55-t73) still withholds everything when the planted miss would be handed out.
  3. *Miss cases:* an unread trail on a course whose *visible* trail ends elsewhere labelled unverified instead of rejected; the earlier-frames check upgrading a run whose marble bounced back (drop_side2_rail, s57-t20); the burst silently upgrading unverified to verified; old deliver.json files no longer readable by night_coverage; the default hand-out of today's verified courses changed.
  4. *Reads:* s57-t2, t14, t18 and t20 reports; D117, D119-D122, D129 via the record index; `screenshots/` labelled sets (s54t7 dataset, height_pieces cases, deliver runs); `scripts/occlusion_census.py` for the hidden-goal geometry and marble/trail-head detection.
  5. *Check:* tests per label and per miss case, the labelled sets scored with the new verdicts (counts of verified / unverified / rejected and zero labelled misses handed out), and the full suite green by junit.
- **Outcomes declared before any live run:** none, because there is no live run. Expected over runs on disk: the 13 refused height-board runs become 10 unverified-or-verified finishes and 3 rejected or unverified misses; E6YBPSFZ9B upgrades to verified by its earlier frames; no labelled miss becomes verified.

## Close

_written at close_
