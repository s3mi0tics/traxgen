# s58-t67 — block B's 17 verified labels, checked by eye

**Status:** DONE

**In one paragraph:** I looked at all 17 codes block B handed out as "verified", and wrote my call for each before I read the reader's reasons. In all 17 the marble ends in its goal. There are no disagreements. Every goal is in plain sight: no block-B course has a level, so nothing hides a goal. In every code I also watched the marble arrive at the goal, sit there for 1 to 4 frames, and vanish, with the finish burst at or after that frame. The reader verified all 17 on the last frame. None needed earlier frames. With s58-t23's 20, every code handed out tonight now has an eye check: 37 of 37 in goal.

## Open (written before the work)

- **Goal:** Check, independently of the trail reader, that each of block B's 17 handed-out codes ends with its marble in a goal, as s58-t23 did for the first 20, so every code handed out tonight has an eye check.
- **Scope:** this report only.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* for each handed-out code in block B's rounds 3 to 6 (`screenshots/night/20261208-000830/night.json` names them and their deliver folders), look at the last frame beside the course's goal, and at the earlier frames where the reader used them.
  2. *True after:* a 17-row table: code, label, what the eye sees (in goal, outside, cannot tell), agreement, and the frame judged.
  3. *Miss cases:* a row filled from the reader's own output; a hidden goal called "in goal" without seeing the marble arrive and stay; a disagreement smoothed over.
  4. *Reads:* the frames and `deliver.json` in those folders.
  5. *Check:* every row names its frame, and the count of disagreements is stated.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Block B is night rounds 3 to 6 in `screenshots/night/20261208-000830/night.json`. Their deliver folders are `screenshots/deliver/20261208-005637` (round 3), `-010956` (4), `-011814` (5) and `-012619` (6). The night lists 22 hand-outs, but only 17 codes: round 6 handed out five of round 3's codes again.
  - For each code I read only the tile list from `deliver.json`, to know where to crop. I cropped the before frame and the last frame around the whole course at full size, and the goal at 2x. Then I made a sheet of every frame around the goal, to watch the marble arrive. A sheet of every last frame shrunk shows no stray trail anywhere else on any board. A crop of the play button shows the triangle in every last frame, so every run was over.
  - I wrote all 17 calls to a scratch file before I ran the script that prints the reader's `label_reason`, `verdict`, `burst` and `ends`.
  - Where a code was played twice (round 3 and round 6), I judged both plays. They agree.
  - "Frame N" below means `after_0N.png`, counted from 0.

  | # | Code | Play | Goal | Label | Judged on | What the eye sees | Agrees |
  |---|---|---|---|---|---|---|---|
  | 1 | OA59BR6E6Y | r3 c1, r6 c1 | GOAL_RAIL after three curves | verified | r3 after_11, r6 after_06 | The trail runs along the goal rail to near its tip. r3: the marble sits at the tip in frames 1 to 3 and is gone in frame 4, with the burst. r6: on the rail in frame 1, gone in frame 2 with the burst. In goal. | yes |
  | 2 | LO48JC6O4T | r3 c2, r6 c2 | GOAL_RAIL after three crosses | verified | r3 after_12, r6 after_12 | A straight trail ends at the goal rail's tip. The marble sits there in frames 2 and 3 and is gone in frame 4, with the burst. In goal. | yes |
  | 3 | LCVLT59LYI | r3 c3, r6 c3 | GOAL_RAIL after two switches and the threeway | verified | r3 after_12, r6 after_12 | The trail ends at the goal rail's tip. The marble sits there in frames 1 to 3 and is gone in frame 4. In goal. | yes |
  | 4 | SK44YPFIDB | r3 c4, r6 c4 | GOAL_RAIL after the cannon | verified | r3 after_11, r6 after_11 | The trail goes through the cannon and ends at the goal rail's tip. The shot ball is on the rail in frames 0 to 2 and gone in frame 3, with the burst. The marble that came in stays in the cannon. In goal. | yes |
  | 5 | 4T7UYZVG8R | r3 c5, r6 c5 | GOAL_RAIL after three crosses | verified | r3 after_12, r6 after_11 | The trail runs up to the goal rail's cup. The marble sits there in frames 2 and 3 and is gone in frame 4. In goal. | yes |
  | 6 | G7V2FQJ4LO | r3 c6 | GOAL_RAIL after two switches and the threeway | verified | after_12 | The trail ends at the goal rail's tip. The marble sits there in frames 1 to 3 and is gone in frame 4. In goal. | yes |
  | 7 | ISTCCJG9JZ | r3 c7 | GOAL_RAIL after two switches and the cannon | verified | after_12 | The trail ends at the goal rail's tip. The ball sits near the tip in frames 2 and 3 and is gone in frame 4. In goal. | yes |
  | 8 | 6XZTW2OELC | r3 c8 | GOAL_RAIL after three curves, facing the viewer | verified | after_12 | The trail runs down the goal rail and ends about 15 px short of its tip. The marble sits there in frames 1 to 3 and is gone in frame 4. In goal. | yes |
  | 9 | COTKST6ZTC | r4 c1 | GOAL_BASIN on two stackers, up a rail from the cannon | verified | after_12 | The trail climbs the rail and ends on the basin's floor. The marble rolls around inside the basin in frames 1 to 4 and is gone in frame 5, with the burst. In goal. | yes |
  | 10 | DSTWFJ8FGP | r4 c2 | GOAL_BASIN, raised, after the cannon | verified | after_11 | The same. The marble is in the basin in frames 1 to 4 and gone in frame 5. In goal. | yes |
  | 11 | D8AGS3D28X | r4 c3 | GOAL_BASIN, raised, after the cannon | verified | after_13 | The same. The marble is in the basin in frames 1 to 4 and gone in frame 5. In goal. | yes |
  | 12 | DLNJZYDV27 | r4 c4 | GOAL_BASIN, raised, after the cannon | verified | after_13 | The same. The marble is in the basin in frames 1 to 4 and gone in frame 5. In goal. | yes |
  | 13 | DZGRYWEJCS | r5 c1 | GOAL_RAIL after the cannon, facing the viewer | verified | after_11 | The trail runs down the goal rail and ends about 15 px short of its tip. The ball sits there in frames 1 to 3 and is gone in frame 4. In goal. | yes |
  | 14 | RYE2OX3TP8 | r5 c2 | GOAL_RAIL after the cannon | verified | after_12 | The trail ends about 10 px short of the tip. The ball sits there in frames 1 to 3 and is gone in frame 4. In goal. | yes |
  | 15 | LI8HVC2QLM | r5 c3 | GOAL_RAIL after the cannon | verified | after_07 (an 8-frame run) | The trail ends near the tip. The ball sits there in frames 0 and 1 and is gone in frame 2, with the burst. In goal. | yes |
  | 16 | FY528F6RU6 | r6 c9 (also r3 c9) | GOAL_RAIL after three crosses | verified | r6 after_12, r3 after_12 | A straight trail ends near the goal rail's tip. The marble sits there in frames 1 to 3 and is gone in frame 4. In goal. | yes |
  | 17 | MCZSQWG36I | r6 c10 (also r3 c10) | GOAL_RAIL after two switches and the threeway | verified | r6 after_12, r3 after_12 | The trail ends at the goal rail's tip. The marble sits there in frames 1 to 3 and is gone in frame 4. In goal. | yes |

  - **Count:** 17 of 17 in goal by eye, all in plain sight. 0 outside, 0 cannot tell. **0 disagreements.**
  - No goal rail here is the #81 case, a marble stopped at the rail's foot. Every trail runs the length of the rail to its tip, and the marble is seen there.
- **What changed:** this report only. Scratch scripts, crops and my calls (`my_calls.md`, written before the reasons) are in `/private/tmp/claude-501/s58-t67/`, outside the repo.
- **Evidence:** the frames named in the table, in the four deliver folders above. The reader, read after my calls: every one of the 17 is `verified` with reason `1 of 1 trails end in a goal`, on the last frame. None used earlier frames. `task_check`: `s58-t67: in scope -- 1 files changed since open commit 06185f6, all declared`
- **Decisions made inside the task:**
  - I judged both plays of each code played twice, not just the play that handed it out.
  - I used the cell-to-screen map (`ring_board.STANDARD_SQUARE_SCREEN`, tiles stored `[y, x]`) only to place crops, never to judge.
  - I read the reader's reasons only after all 17 calls were written.
- **For the record:**
  - s58-t67: all 17 "verified" codes from night rounds 3 to 6 end in the goal, checked by eye. All 17 goals are in plain sight. The marble is seen arriving and resting in each. No disagreement with the reader. With s58-t23, 37 of 37 codes handed out tonight are in goal by eye.
  - Round 6 replayed round 3's ten courses byte for byte: the same sha256 and the same ten codes. So it handed out five codes again and found two new ones. Round 3, the `--rails` round, placed no rail in any of its ten courses (0 rails each, read with the parser). Likely cause, inferred from `sample_routes`' docstring and not tested: the sampler is deterministic, and it ranks by middle-piece count first, so with the same palette `--rails` picks the same rail-free routes as a plain round.
  - In round 6, G7V2FQJ4LO, ISTCCJG9JZ and 6XZTW2OELC were never played (adb timeouts) and are labelled `rejected`, with reason `never played`. Round 3 handed out the same three codes as verified. So in the night's record a course that was never played carries the same label as a seen miss.
  - The burst second opinion disagreed once: OA59BR6E6Y in round 6 read `not_finished, 1 sparkles`, but the frames show the marble on the goal rail in frame 1 and gone in frame 2 under the burst. The trail decided it, as D117 says. LCVLT59LYI (round 3) and MCZSQWG36I (round 6) read `finished` on 2 sparkles, under the 6-sparkle threshold.
- **Friction:** the system `python3` has no Pillow, so I ran the crop scripts with the main checkout's `.venv` Python. It has Pillow but no numpy.
- **Next:** none needed for the labels. If a repeated night round should find new courses, it needs a different palette or a way to skip codes already handed out; that is the night runner's call, not this task's.
