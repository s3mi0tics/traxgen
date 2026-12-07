# s57-t21 — deliver hands out verified and unverified-valid courses; earlier frames upgrade what they can

**Status:** DONE

**In one paragraph:** Every played run now gets one of three labels. *Verified*: its trail is seen to end in the goal. *Unverified valid*: the reader cannot tell, the track rules call the course VALID and the play button read active. *Rejected*: anything else, a seen miss included. `deliver` hands out both good labels, verified first, and marks the unverified ones. When the last frame cannot tell, the reader now looks at the earlier frames for where the trail stopped growing. Over the 142 labelled runs on disk, no labelled miss is handed out: all 15 misses are rejected. But 5 of them are rejected only by the rules, not by anything seen. The 10 hidden-goal height boards that finished all become verified through earlier frames. `E6YBPSFZ9B` does not: its last frame reads a (false) miss, and a seen miss is never overruled.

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

- **What happened:**
  - `traxgen/trail.py`:
    - `FinishLabel` (verified / unverified valid / rejected), `RunLabel` and `label_run(trail, burst, placement=, rules=)`. Rejected when the run never played (burst UNJUDGED), the button is not active, or a trail is seen to end outside every goal. Verified when the trail ends in a goal. Otherwise unverified valid only if `check_course` says VALID and the button read active. The burst goes in `RunLabel.burst` ("burst says finished") and never decides.
    - `read_run(before, frames, course)`: the last frame, then earlier frames when it cannot tell.
    - `trail_layout` split into `layout_and_hidden`, so a course whose goal is drawn under the raised route can still be read. On such a course the last frame is "cannot tell" in both directions. Measured: on the 13 hidden-goal height boards the last frame read 8 of 10 finishes as misses and all 3 misses as finishes.
    - `earlier_frames`: per frame, the trail pixels that grew in it. Finished when 90% or more of the last growing frame's new pixels lie within `IN_GOAL_PX` of the goal, and an earlier frame grew the trail outside that circle. One pad and one goal only. Never a miss.
    - Earlier frames are not asked where the last frame saw a trail reach a goal in clear view and still could not tell (a turned goal rail, #81). They would have called `NEJM79WSO7` and `W8IEN7MG92` finished: the marble stops at the rail's foot, inside the circle.
    - An earlier-frames "finished" makes a run verified only on a course the rules call VALID.
  - `scripts/deliver.py`: `judge` returns `label`, `label_reason`, `label_burst`; `verdict` and `source` are kept as before. `delivered` is verified or unverified valid. `hand_out` puts verified first. `deliver.json` gains `unverified`. Printed codes: a verified code alone, an unverified one as `CODE unverified valid`. The planted-miss check now also fails when the miss is labelled unverified valid. `--cover` no longer passes `trail_readable` to `cover_pool`; default `candidates()` still does, so the default picks are unchanged.
  - `scripts/night_coverage.py`: `HandedOut.label` (a row without one reads verified). Coverage counts both. The table marks a placement held only by unverified courses `~`, a line lists them, and each unverified code is listed. `seen_placements(..., labels=)` and `unverified_only()`.
  - `scripts/render_course.py`: re-reads the saved before and last frames with `read_run`, prints `label: ...` and writes `label`, `label_reason`, `label_burst` in the sidecar's `finish`. Only two frames are kept there, so it gets no earlier-frames upgrade.
- **The labelled runs, scored** (142 = `score_trail_maps.labelled_runs()`, with `E6YBPSFZ9B` labelled finished as s57-t2 found; scratch `t21/score.py`):

  | truth | verified | unverified valid | rejected |
  |---|---|---|---|
  | finished (127) | 124 | 2 | 1 |
  | missed (15) | 0 | **0** | 15 |

  - **Misses handed out as unverified valid: 0 of 15.** The honest price is hidden in how they were caught. 10 of the 15 are rejected because their trail is seen to end elsewhere. **5 are rejected only by the rules**: the 3 flat rails that bounce back (`drop_side2_rail`, `spiral_side5_rail`, `three_entrance_funnel_side0_rail`: "the rail rises 1"), `NEJM79WSO7` (INVALID) and `W8IEN7MG92` (UNMEASURED: balconies). Nothing on screen rejects them. A course that misses this way and that the rules call VALID would go out as unverified valid.
  - Upgraded by earlier frames: 10, all labelled finishes, all hidden-goal height boards (`drop/spiral/three_entrance_funnel_side*_adjacent`, the six `*_rail_fall1/2`). None of the 15 misses was upgraded.
  - The bounce guard holds on all 3 bounce misses, but `spiral_side5_rail` came close: 87% of its last growth was in the goal, against the 90% bar.
  - Unverified valid finishes: `catch_side5_from_raised_curve`, `catch_side3_from_raised_curve` (a CATCH fed from beside; the reader refuses the layout).
  - Rejected finish: `E6YBPSFZ9B`. Its last frame sees two trail pieces end 119.5 and 56.8 px from the goal (s57-t2), a false miss, and a seen miss is never overruled.
  - Caveat: the labels of the ~100 deliver rows are the old reader's own verdicts, so they say little about the new rules.
- **What changed:** `traxgen/trail.py`, `scripts/deliver.py`, `scripts/night_coverage.py`, `scripts/render_course.py`, `tests/test_trail.py` (+22 tests), `tests/test_deliver.py` (+5, and 10 repointed to patch `traxgen.trail.judge_trail`), `tests/test_night_coverage.py` (+4), `tests/test_render_course_script.py` (+3).
- **Evidence:**
  - Full suite: `1918 passed in 148.52s`; junit `errors="0" failures="0" skipped="0" tests="1918"`.
  - `ruff check` clean on all 8 files. `night_coverage.py` and its test ruff-formatted (they were formatted at the base); the rest keep their own style.
  - `deliver --cover --dry-run --count 10 --candidates 20`: `covered by these picks: 20 of 20` (19 of 20 in s57-t18). `c1` holds `CATCH@(-3,4)r4`.
  - Tests per label and per miss case: verified, seen miss rejected, unverified valid, burst does not upgrade, pale button / unjudged / rules invalid / no rules / no button read rejected; earlier frames verify only a VALID course; a trail that comes into the goal and stops is finished; one that reaches the goal and rolls back out is not; growth only inside the circle says nothing; a stop outside the goal is no verdict; two pads not read; read_run never asks earlier frames after a seen miss; the hidden height boards on disk (no miss handed out, none read as a miss by the last frame); the two turned-rail runs stay unread and are rejected; old deliver.json rows read verified; unverified listed apart; the planted miss labelled unverified fails the grader; the real planted miss is rejected by the rules; cover does not call `trail_readable`.
  - `s57-t21: in scope -- 8 files changed since open commit b4ec302, all declared`
- **Declared outcomes:**
  - The 13 refused height-board runs: 10 finishes verified (all by earlier frames), 3 misses rejected. Met, better than declared (no unverified).
  - `E6YBPSFZ9B` upgrades to verified by earlier frames: **not met.** Its last frame reads a miss, so earlier frames are never asked.
  - No labelled miss becomes verified: met (0).
- **Decisions made inside the task:**
  - Earlier frames read where the trail stopped growing, not just where its head passed. The head passing the goal is not enough: on the compact height boards the whole route sits inside the goal's circle, and the bounce-backs pass through it too.
  - On a hidden goal the last frame cannot tell either way, so its "miss" is not trusted there either. This differs from the brief's "a seen miss is rejected": on hidden goals the miss is not really seen (8 of 10 finishes read as misses).
  - Earlier frames only upgrade a course the rules call VALID. Without that, `NEJM79WSO7` and `W8IEN7MG92` (turned rails) would have been verified before the at-goal guard was added.
  - Unverified valid needs the button read active. A record with no reading is rejected.
  - "Never played" and "run not judged" are labelled rejected, so there are still only three labels.
  - Default `candidates()` keeps its `trail_readable` filter, so today's default picks are unchanged. Only `--cover` drops it.
  - The earlier-frames code lives in `trail.py`, not imported from `scripts/occlusion_census.py`: library code should not import scripts. It is a simpler rule than the census's head and marble detectors (growth only).
- **For the record:**
  - `decisions.md`: three labels (Colby, s57). Verified, unverified valid (rules VALID, button active, reader cannot tell), rejected. Both good labels are handed out, verified first, unverified marked. The burst never decides. Earlier frames upgrade unverified valid to verified when the trail's last growth is inside the goal and it came from outside; never on a course the rules refuse, never after a seen miss, never where the last frame saw a goal rail reached against its catch.
  - `plan.md`, *What is true now*: over 142 labelled runs no miss is handed out, but 5 of the 15 misses are rejected only by the track rules. The rules are now part of the grader, so a wrong rule would hand out a miss labelled unverified valid. The 10 hidden-goal height-board finishes verify through earlier frames.
  - `plan.md`, #44: `E6YBPSFZ9B` is still rejected under the labels (its broken trail reads as a seen miss). Colby's call: should a goal drawn under a level (s57-t20's `hidden_by`) make a last-frame miss "cannot tell"? That would need `hidden_by` moved into the library.
  - `plan.md`: `deliver --cover` now covers 20 of 20 missing placements in a dry run; CATCH r4 goes out unverified valid unless its earlier frames verify it.
  - `observations.md` candidate: on the compact height boards the whole route lies inside one goal's circle, so "the trail head reached the goal" is evidence of nothing there. A check designed on one kind of board needs its counter-case before it ships.
- **Friction:**
  - The worktree sandbox refused some long inline Python heredocs as "too complex"; writing the edit script with the Write tool and running it worked, as in s57-t14 and t20.
  - Pure-Python pixel loops over 2400x1080 frames are slow (a scoring pass over 142 runs took about 12 minutes). `re.finditer` on the mask bytes is what keeps `growth` usable.
- **Next:** Colby's call on #44 (hidden goal makes a last-frame miss "cannot tell"?). Then a live `deliver --cover` run, which would be the first to hand out unverified-valid codes.
