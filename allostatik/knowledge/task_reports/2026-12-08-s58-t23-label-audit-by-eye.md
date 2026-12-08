# s58-t23 — tonight's 20 verified labels, checked by eye

**Status:** DONE

**In one paragraph:** I looked at all 20 codes handed out as "verified" on 2026-12-07 without reading the reader's reasons first. In all 20 the marble ends in its goal. There are no disagreements. In 17 I can see the trail end on the goal rail or on the basin floor in the last frame. The other 3 share one layout: the goal rail sits on the ground under a funnel or spiral on the level, so the goal itself cannot be seen. In those 3 the app draws the hidden marble as a dark see-through ball. I watched it roll off the catch, stop where the goal rail lies, sit there for 2 or 3 frames, and vanish, with the finish burst after. That is good evidence of a finish, but it is weaker than seeing the goal. Four codes, not three, were verified through earlier frames. In two of them the "growth" the reader found is the marble vanishing, not the trail arriving. It was in the right place this time.

## Open (written before the work)
- **Goal:** Check, independently of the trail reader, that each of tonight's 20 handed-out codes really ends with its marble in a goal, since "verified" is the label a builder will trust.
- **Scope:** this report only (`allostatik/knowledge/task_reports/`).
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* for each code in `screenshots/deliver/20261207-224309/` (8 handed out) and `screenshots/deliver/20261207-231939/` (12), look at the last frame beside the course's pieces, and for the three verified through earlier frames, at the frames the reader named; say where the trail ends.
  2. *True after:* a table of 20 rows: code, label, what the eye sees (in goal, outside, cannot tell), and agreement.
  3. *Miss cases:* a row filled from the reader's own output; a hidden goal called "in goal" without seeing the trail arrive; a disagreement smoothed over.
  4. *Reads:* the frames and `deliver.json` in those two folders, `played.json`.
  5. *Check:* every row names the frame it was judged on, and the count of disagreements is stated.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - For each code I cropped the before frame and the last frame around the course at full resolution and zoomed on the goal. Where the goal was hidden or the reader used earlier frames, I made a sheet of every frame.
  - I wrote down every call before I ran the script that prints the reader's reasons. I opened `label_reason`, `verdict`, `burst` and `ends` only after all 20 calls were made.
  - One sheet of all 20 last frames shows no stray trail anywhere else on any board.
  - "Frame N" below means `after_0N.png`, counted from 0, as the reader counts.

  | # | Code | Run | Goal | Label | Judged on | What the eye sees | Agrees |
  |---|---|---|---|---|---|---|---|
  | 1 | MZUAK96LU6 | 22:43 c1 | GOAL_RAIL (-3,5), hidden under the funnel | verified (earlier frames, frame 9) | after_00 to after_16 | The trail fills the funnel and drops through it. The see-through marble sits at the goal rail's place in frames 6 to 8, then vanishes in frame 9, and the burst follows. In goal, hidden. | yes, weaker evidence |
  | 2 | 4EGB9EWYMZ | 22:43 c2 | GOAL_RAIL after the cannon | verified | after_11 | The trail runs along the goal rail to its end. In goal. | yes |
  | 3 | YGR2V7NNQE | 22:43 c3 | GOAL_RAIL out of the catch | verified | after_10 | The trail leaves the catch and ends on the goal rail, about 13 px from its tip. In goal. | yes |
  | 4 | XTXHVSYP2F | 22:43 c4 | GOAL_RAIL under the level's edge | verified | after_11 | A faint trail shows through the level from the catch to the goal rail's tip, which pokes out at the level's edge. In goal. | yes |
  | 5 | CY59968DSE | 22:43 c5 | GOAL_RAIL (facing the viewer) | verified | after_10 | The trail runs down the goal rail and ends on it, about 20 px from its tip. In goal. | yes |
  | 6 | BZ7ZYRIMGZ | 22:43 c6 | GOAL_RAIL after the switch | verified | after_11 | The trail ends on the goal rail near its end. In goal. | yes |
  | 7 | M7G2EPUMJ8 | 22:43 c7 | GOAL_RAIL after the cannon | verified | after_10 | The trail ends on the goal rail near its end. In goal. | yes |
  | 8 | D3B6WBRLSQ | 22:43 c8 | GOAL_BASIN | verified | after_09 | The trail ends on the basin's floor. In goal. | yes |
  | 9 | BF7CZMNM3W | 23:19 c1 | GOAL_BASIN | verified | after_08 | The trail ends on the basin's floor. In goal. | yes |
  | 10 | F4AKMIK88B | 23:19 c2 | GOAL_BASIN | verified | after_08 | The trail ends on the basin's floor. In goal. | yes |
  | 11 | YYXPAKYOVJ | 23:19 c3 | GOAL_BASIN after the cannon | verified (earlier frames, frame 1) | after_00, after_01, after_05 | The marble sits on the basin floor in frame 0. The trail ends there in every later frame. In goal, in plain sight. No trail is drawn from the pad to the cannon or over the curve. | yes |
  | 12 | D2W95RBJGP | 23:19 c4 | GOAL_RAIL after the cannon | verified | after_10 | The trail runs down the goal rail and ends on it, about 18 px from its tip. In goal. | yes |
  | 13 | TV7WBR7QUI | 23:19 c5 | GOAL_RAIL (-3,5), hidden under the spiral | verified (earlier frames, frame 2) | after_00 to after_11 | The see-through marble is at the catch in frame 1. It is at the goal rail's place in frames 2 and 3, with a faint trail between them. It is gone in frame 4, and the burst shows then. In goal, hidden. | yes, weaker evidence |
  | 14 | XM353ZDJNJ | 23:19 c6 | GOAL_RAIL (-3,5), hidden under the funnel | verified (earlier frames, frame 9) | after_00 to after_16 | The marble circles the funnel and drops through it. The see-through marble sits at the goal rail's place in frames 6 to 8 and vanishes in frame 9. The burst shows in frame 12. In goal, hidden. | yes, weaker evidence |
  | 15 | 3EFPHV79PV | 23:19 c7 | GOAL_RAIL after three curves | verified | after_11 | The trail ends on the goal rail near its end. In goal. | yes |
  | 16 | JLD9WUDPN6 | 23:19 c8 | GOAL_RAIL after the switch | verified | after_10 | The trail ends on the goal rail near its end. In goal. | yes |
  | 17 | SN6DIVM8ZQ | 23:19 c9 | GOAL_RAIL after the threeway | verified | after_11 | The trail ends on the goal rail near its end. In goal. | yes |
  | 18 | PEM5A8ZWZU | 23:19 c10 | GOAL_RAIL after the cannon (facing the viewer) | verified | after_10 | The trail runs down the goal rail and ends on it, short of its tip. In goal. | yes |
  | 19 | 7FKXQG8EQ3 | 23:19 c11 | GOAL_RAIL after three crosses | verified | after_10 | The trail runs up the goal rail and ends at its cup. In goal. | yes |
  | 20 | S8Y8J8V68X | 23:19 c12 | GOAL_RAIL after the threeway | verified | after_11 | The trail ends on the goal rail near its end. In goal. | yes |

  - **Count:** 20 of 20 in goal by eye: 17 seen, 3 hidden. 0 outside, 0 cannot tell. **0 disagreements.**
  - **Why I trust the 3 hidden ones:** all three have the same layout: CATCH at (-3,4), GOAL_RAIL r1 at (-3,5), on the ground under the level. In all three the see-through marble rests at the same screen spot, about (1604-1607, 334-337). It travels about 0.9 of a cell step from the catch, which is what a marble does on a goal rail I can see: in 4EGB9EWYMZ it runs about 93 px along a 103 px cell step to the rail's end. So it stops at the rail's far end, not at its foot.
- **What changed:** this report only. Scratch scripts and crops are in `/private/tmp/claude-501/s58-t23/`, outside the repo.
- **Evidence:** the frames named in the table, in `screenshots/deliver/20261207-224309/` and `screenshots/deliver/20261207-231939/`. The frame-to-frame differences that back the "earlier frames" notes: MZUAK96LU6 and XM353ZDJNJ frames 8 to 9 differ only by the marble's disc at the goal spot and the burst above it. TV7WBR7QUI frames 1 to 2 differ by the marble moving from the catch to the goal spot and a trail between them. YYXPAKYOVJ frames 0 to 1 differ only by the marble's disc on the basin floor. `task_check`: `s58-t23: in scope -- 1 files changed since open commit 6be79de, all declared`
- **Decisions made inside the task:**
  - I scored a hidden goal "in goal, hidden" when the see-through marble was seen arriving and resting where the goal lies. I kept that apart from "in goal" seen in plain sight, so the weaker evidence stays visible.
  - I used the cell-to-screen map (`ring_board.STANDARD_SQUARE_SCREEN`) only to decide where to crop, never to judge. Note that `deliver.json` stores tiles as `[y, x]`.
  - I read the reader's reasons only after all 20 calls were made.
- **For the record:**
  - s58-t23: all 20 "verified" codes from the 2026-12-07 night end in the goal, checked by eye. 17 are seen in plain sight. 3 have hidden goals, all one layout (catch under a funnel or spiral, goal rail at (-3,5)), judged from the see-through marble. No disagreement with the reader.
  - The app draws a marble hidden behind a piece as a dark see-through ball, and a trail hidden behind a piece as a faint see-through stripe. That is how a hidden finish can be checked by eye.
  - Four codes were verified through earlier frames, not three: MZUAK96LU6, YYXPAKYOVJ, TV7WBR7QUI and XM353ZDJNJ. In MZUAK96LU6 and XM353ZDJNJ the frame-9 "growth" is the marble vanishing at its resting place, not the trail arriving. It was in the right place both times. But a hidden marble that stopped short of the goal and then vanished within the goal's radius would read the same way. A planted hidden miss would test that.
  - YYXPAKYOVJ has no trail drawn from the pad to the cannon or over the curve, only on the last rail. That is why its last frame was unread. Its goal is in plain sight, and the marble is on the basin floor in frame 0.
- **Friction:** my first screen map was wrong until I read `deliver.py` and found the tiles stored as `[y, x]`. The open half expected three earlier-frame codes, and there were four.
- **Next:** a planted hidden miss on the (-3,4)/(-3,5) layout, such as the goal rail turned so the marble stops at its foot, to test whether the earlier-frames rule can be fooled by a vanishing marble. Or label hidden-goal finishes so a builder can tell them from finishes seen in plain sight.
