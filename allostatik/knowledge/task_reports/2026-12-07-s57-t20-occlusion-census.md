# s57-t20 — how often something hides the goal, and whether earlier frames see the marble arrive

**Status:** DONE

**In one paragraph:** A goal drawn under something is rare on disk and in the search. Of 147 judged runs on disk, 18 have one, and every one is under a level. 13 of them are the height boards the reader already refuses, and 5 are the level courses s57-t2 named. Only E6YBPSFZ9B is misread. In the search at deliver's depth (4,548,439 VALID routes), 0.6% have a hidden goal. On level routes it is 19%, almost all of it from a CATCH at rotation 3, 4 or 5 (r4: 9,270 of 13,536). The frames we already keep help. In all 18 hidden runs the growing trail reaches the goal before the last frame, and the marble shows inside the goal circle in 16. The marble moves about 92 px/s (median), so frames 0.98 s apart or closer land inside the 90 px circle; we take them 0.55 s apart. Pick: have the generator avoid hidden goals (cheap, 0.6% of routes), and read earlier frames when the trail is unread. Faster capture and camera turns are not needed yet.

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

- **What happened:**
  - `scripts/occlusion_census.py` prints three tables. `uv run python -m scripts.occlusion_census` (about 33 minutes; `--no-search` skips table 3; `--stride N` samples it).
  - **Hidden** uses the reader's own yardstick (`trail.STRETCH_PX`, one cell step) on everything standing higher than the goal: pieces on a level or on stackers, tower and pillar columns, and the reader's own pad-to-drop lines. Two narrower yardsticks: a level's plate counts within half a step of its cells (inside its outline), and a rail within half a step and only where its line is higher than the goal. The rail is narrower because at a full step the rail into the piece beside a goal counted. I looked at both such runs (7ZBO4PM4N3, YABWZ6MQQL): nothing hides their goals. Like the reader, it does not ask which is nearer the camera.
  - Every run the reader refuses as hidden is hidden here too (13 of 13 on disk; a test sweeps every goal cell around a level).
  - **Table 1** (147 runs = 18 hidden + 129 clear + 0 off the board + 0 unparsed):

    | runs | hidden by | reader | label |
    |---|---|---|---|
    | 13 height boards (`height_pieces`) | level (4), level+raised piece+rail (9) | refused, all 13 | 10 finished, 3 missed |
    | WRHWR4OWJN, 5G54M37F4X, AE9JFGXT6M, FJ3Q3YSONC | level | finished | finished |
    | E6YBPSFZ9B | level+tower | not finished | missed (false miss) |

    The 13 height boards: labels 10 finished, 3 missed (the three `_rail` cases, flat rails that bounce back). All goals are GOAL_BASIN r1 at (-3,5) or (-2,3). Hidden by level alone: 8 goals; level+raised piece+rail: 9; level+tower: 1. No run is hidden by a rail, tower or raised piece without a level.
  - **Table 2** (earlier frames, within 45 px of the hidden goal):
    - Trail head inside the circle before the last frame: 18 of 18, at frame 0 to 2.
    - Marble inside the circle before the last frame: 16 of 18. Not seen: drop_side2_rail (a miss: the marble bounced back, which is right) and E6YBPSFZ9B (the marble is glass under the level's frame; it shows outside the circle at frame 0 and 1, 58 px out).
    - Frame times exist for only 3 of the 18 (AE9JFGXT6M, FJ3Q3YSONC, E6YBPSFZ9B; the height boards predate s55-t59). Their gaps around the first sighting: 0.52 to 0.58 s.
    - Marble speed, pooled over 28 timed runs on disk (33 pairs of sightings): median 92 px/s, quartiles 51/92/121. So a frame lands inside the 90 px goal circle if frames come 0.98 s apart or closer (0.74 s at the upper quartile). Per run: AE9JFGXT6M 83 px/s (needs 1.08 s), FJ3Q3YSONC 85 px/s (1.06 s). At today's 0.55 s spacing, one or two frames land in the circle.
  - **Table 3** (`--max-pieces 3 --max-rails 1`, rails and levels on, every one of 4,654,469 routes walked; deliver's defaults):

    | goal | rotation | VALID | hidden | share | reader refuses |
    |---|---|---|---|---|---|
    | GOAL_BASIN | 0 | 1,281,389 | 7,391 | 0.6% | 2,244 |
    | GOAL_BASIN | 1 | 1,278,592 | 6,983 | 0.5% | 1,581 |
    | GOAL_RAIL | 0 | 333,090 | 1,809 | 0.5% | 1,101 |
    | GOAL_RAIL | 1 | 326,753 | 1,581 | 0.5% | 1,581 |
    | GOAL_RAIL | 2 | 331,079 | 2,636 | 0.8% | 1,143 |
    | GOAL_RAIL | 3 | 331,820 | 2,567 | 0.8% | 0 |
    | GOAL_RAIL | 4 | 330,343 | 0 | 0.0% | 0 |
    | GOAL_RAIL | 5 | 335,373 | 2,835 | 0.8% | 0 |

    Total 25,802 of 4,548,439 (0.6%); the reader refuses 7,650 of them. By what: raised piece 9,142, raised piece+rail 4,308, level 4,128, rail 3,670, level+tower 2,790, level+raised piece+rail 1,764. By route shape: flat 0 of 416,966; rails 11,792 of 4,057,577 (0.3%); level 14,010 of 73,896 (19.0%). Level routes by CATCH rotation: r0, r1, r2 none; r3 2,370 of 10,158; r4 9,270 of 13,536; r5 2,370 of 9,948.
  - **The marble detector, checked by eye.** I cropped all 100 spots it found in the 18 hidden runs, before the final filters, and looked at each. The silver ball is clear in most. False ones I saw: celebration stars over the blue sea (one frame with 17 spots; now dropped when a frame has 4 or more spots), a piece's coloured glow as the marble passes (summed change 103 to 113; now dropped below 150), and a white flash. After those filters, the spots I saw that are not the ball: frame 0 of the height boards picks up a spot at the raised launch pad's top (1650,394-401) in 8 runs, which is the marble leaving the pad, so it is the ball but far from the goal; and a few spots of trail texture under the ball's old place, where the ball and the trail overlap. Glass under a level (E6YBPSFZ9B) shows only as a faint rim, change 199 to 254, and the detector finds it only part of the time. So "marble seen" is good evidence; "marble not seen" is weak, the same shape as the burst.
- **What changed:** `scripts/occlusion_census.py` (new) and `tests/test_occlusion_census.py` (new, 16 tests: E6YBPSFZ9B rebuilt byte for byte and hidden by the level, the reader's refusals all hidden here, rail height and width, census counts adding up, search counts, and a synthetic ball and trail rolling into a goal at known times with sparkles, glow and a celebration that must not count).
- **Evidence:**
  - Full suite: `1884 passed in 93.80s`; junit `errors="0" failures="0" skipped="0" tests="1884"`.
  - `ruff check` clean on both files; both ruff-formatted.
  - `s57-t20: in scope -- 2 files changed since open commit 9a66b63, all declared`
  - Table output: `uv run python -m scripts.occlusion_census`, search 1,914 s.
- **Decisions made inside the task:**
  - "Hidden" uses the reader's one-step yardstick everywhere, except a level plate and a rail (half a step), because a full step around a rail flagged goals nothing covered.
  - Hidden ignores which thing is nearer the camera, as the reader does. That overcounts: a raised piece behind a goal is drawn above it on screen, not over it.
  - Speed is pooled over every timed run on disk, not only the hidden ones, because only 3 hidden runs have frame times.
  - Table 3 walks the full depth-3 search rather than sampling (33 minutes).
- **Recommendation, with the trigger for each:**
  1. **Generator avoids hidden goals.** Yes, now. It costs 0.6% of VALID routes, and on level routes it mostly drops a CATCH at r3 to r5, which s57-t18 already found unreachable at r4. It needs only this script's `hidden_by` in deliver's `check`. *Trigger:* already met. Cost: the 4 level courses on disk that read correctly today would be dropped too.
  2. **Read earlier frames when the trail is unread.** Yes, as the second check, for courses deliver does play. In 18 of 18 hidden runs the trail head was inside the circle before the last frame. *Trigger:* the first time a hidden-goal course is played and its trail reads unread or not finished while the burst says finished, as E6YBPSFZ9B did.
  3. **Faster capture** (raw screencap, a smaller region, screenrecord). Not yet. At 92 px/s, 0.98 s spacing is enough and we have 0.55 s. *Trigger:* a marble faster than about 160 px/s near a goal (a cannon landing, a long rail drop), or a live run where the marble is never seen inside the circle on a course that finished. Needs a live test.
  4. **Turn the camera.** Not now. No hidden-goal run on disk is unreadable for lack of a view. *Trigger:* a piece that hides its goal from every frame (a goal fully under a solid piece, not a see-through level).
- **For the record:**
  - `plan.md`, *What is true now*: of 147 judged runs on disk, 18 have a goal drawn under something, all under a level; only E6YBPSFZ9B is misread. In the depth-3 search, 0.6% of VALID routes (25,802 of 4,548,439) hide their goal; on level routes 19%, almost all from a CATCH at r3 to r5. Earlier frames catch the trail head inside the goal in 18 of 18 hidden runs and the marble in 16. The marble moves about 92 px/s, so today's 0.55 s spacing is enough.
  - Sequenced work: a task for deliver's `check` to drop routes `occlusion_census.hidden_by` calls hidden; and, on its trigger, an earlier-frames reading in `judge` for unread trails.
  - `environment.md`, s57 tools: `uv run python -m scripts.occlusion_census [--no-search] [--stride N]`, about 33 minutes with the search.
  - `observations.md` candidate: frame times are missing on most older runs (15 of 18 hidden-goal runs), so spacing questions can only be answered on runs from s55-t59 on.
- **Friction:**
  - The worktree sandbox refused compound shell commands and inline heredocs that wrote Python; scratch edit scripts written with the Write tool worked.
  - The first full run crashed after 20 minutes on a function signature I had changed in one place only. A `--no-search` run first would have caught it in 2 minutes.
- **Next:** s57-tN: deliver's `check` drops routes whose goal is hidden (this script's `hidden_by`), with a test that the 13 refused height boards and E6YBPSFZ9B are dropped.
