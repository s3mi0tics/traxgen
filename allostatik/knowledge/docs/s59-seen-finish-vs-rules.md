# A seen finish against the rules: how often it matters (s59-t47)

**The question for Colby.** Should "verified" need the rules to say VALID even when the goal is in plain view? Today it does not. `trail.label_run` verifies a run whose trail ends in a goal in the last frame without asking the rules. A finish seen only in an earlier frame does need VALID. This note counts how often the two disagree on disk.

**The short answer.** They never disagree on a course we handed out. On disk, 306 runs are verified by the last frame. The rules call 278 of them VALID, 0 INVALID and 28 UNMEASURED. All 28 are measurement boards with several launch pads, or two old balcony courses. No hand-out is among them. (Measured.)

## How this was counted

- I re-ran today's code on every run folder under `screenshots/deliver/` and `screenshots/finish_frames/`. That is `read_run`, `judge_finish`, `check_course` and `label_run`, the same calls `deliver.judge` makes. I trusted no stored label or verdict. (Measured.)
- The code was main at `a97eb35`. `s59-t30` is not merged, so a seen finish under a level still counts as verified here.
- Each course came from its own bytes on disk: the deliver round's `cN.course`, or the file a manifest names. Where a manifest gave a sha256, the file matched it, with 0 mismatches. (Measured.)
- Night rounds are deliver rounds, so they are in the deliver count. The scan ran at 2026-12-18 15:51, while a night was running. Its round `20261218-153247` is included as far as it had got.
- Scratch tools, not committed: `t47-scan.py`, `t47-tally.py`, `t47-finishes.py` and `t47-sheets.py` in the session scratchpad.

## Totals

563 run folders on disk.

- 110 have no course bytes on disk, so they are not counted either way. 24 are runs of the control `KN6F459ZR3`, whose uploaded bytes are not on disk. Its rebuilt course (`generate_minimal`, 177 bytes) reads VALID, but that is a rebuild, not the uploaded bytes. (Inferred.) The other 86 are `finish_frames` runs whose course file no manifest names.
- 37 have no frames after play, so there is nothing to read.
- 416 runs were read and labelled.

| Runs read | Read | Verified, last frame | of those VALID | INVALID | UNMEASURED | Verified, earlier frame | Unverified valid | Rejected |
|---|---|---|---|---|---|---|---|---|
| Deliver candidates (hand-outs, night rounds included) | 267 | 253 | 253 | 0 | 0 | 1 | 8 | 5 |
| Deliver grader (planted misses) | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 33 |
| Labelled corpus in `finish_frames` | 44 | 17 | 9 | 0 | 8 | 0 | 12 | 15 |
| Probe boards in `finish_frames` | 72 | 36 | 16 | 0 | 20 | 0 | 3 | 33 |
| **Total** | **416** | **306** | **278** | **0** | **28** | **1** | **23** | **86** |

(Measured. The rows add up: 306 + 1 + 23 + 86 = 416, and 278 + 0 + 28 = 306.)

- Night-round candidates are 142 of the 267. 137 are verified by the last frame and 1 by an earlier frame, all VALID.
- `MEASURED_FINISHES` and `finish_record` are not in the table. Each of those 20 runs saved one screenshot, with no frame before play, so no trail can be read. They were judged by the burst. The rules agree with the burst on 20 of 20 rebuilt courses (sha256 matched on all 20). So none of them can be a hit. (Measured.)

## The 28 hits

Every hit reads UNMEASURED and none reads INVALID. Nothing on disk is verified while the rules call its course INVALID. The one INVALID case anyone has built is s59-t30's synthetic test: `E6YBPSFZ9B`'s route with its goal rail turned to rotation 0, a dead end. It reads verified from the last frame alone, and it lives only on the unmerged branch `s59-t30`.

The "eye" column is my own look at each run's last frame, not a measurement. In all 28, every trail I can see ends in or on a goal, so the trail reader and the eye agree.

| Code (runs) | Board | Rules say UNMEASURED because | Trail reading | Eye reading of the last frame |
|---|---|---|---|---|
| `54J4LEUUKW` (1) | probe, `rail_landings/landings1` | 6 starters, measured with one | 5 of 5 trails in a goal | Five trails, each into a goal basin. One pad shows no trail. |
| `5H4CGGT7HI` (1) | probe, `rail_board/lengths1` | 6 starters | 6 of 6 | Six trails, each into a goal basin. |
| `5TL7F4FEKC` (3) | probe, `race/control` | 3 starters | 3 of 3, all three runs | Three trails, each onto a goal rail, the same in all three runs. |
| `6ZX7WEFRTJ` (1) | labelled finished, s54-t7 | 6 starters | 3 of 3 | Three short trails, each into the goal basin beside its pad. Three pads show no trail. |
| `7PZ7G2ISR4` (3) | probe, `race/race_rails` | 3 starters | 3 of 3, all three runs | Three trails, each onto a goal rail. |
| `95LZ9N3ISO` (1) | labelled finished, s54-t7, `trail_cases/two_near` | 2 starters | 2 of 2 | Two trails, each onto a goal rail. |
| `H37OZRVUQO` (3) | probe, `race/race_b` | 3 starters | 3 of 3, all three runs | Three trails, each onto a goal rail. |
| `L4WY6HNPG3` (1) | probe, `rail_board/lengths2` | 3 starters | 3 of 3 | Three trails, each from its pad into a goal basin. |
| `OGIVHBFRK7` (2) | labelled finished, s54-t7 | 3 starters (two marbles each) | 4 of 4 in run 1, 6 of 6 in run 2 | Six trails in both runs, each onto a goal rail. In run 1 the reader found only 4 of them. |
| `POQTWM7PCN` (3) | probe, `race/race_a` | 3 starters | 3 of 3, all three runs | Three trails, each onto a goal rail. |
| `PROBOOK12` (1) | labelled finished, s54-t7 | course has balconies | 1 of 1 | One long trail round the wall loop, ending on the goal rail. |
| `QUQF9P52HG` (1) | probe, `rail_limit/rail_limit2` | 7 starters | 1 of 1 | One trail, from the ground pad into its goal basin. The six pads on tall towers show no trail and no rail. |
| `RODC9VKI8M` (2) | probe, `threeway_rail/threeway_rail1` | 6 starters | 6 of 6, both runs | Six trails, each into a goal basin. |
| `T8BHWZYO9R` (2) | labelled finished (first run), probe (run 1), `trail_cases/two_far` | 2 starters | 2 of 2, both runs | Two trails, each onto a goal rail. |
| `THIIEUH35Z` (1) | labelled finished, s54-t7, `button_test/A` | course has balconies | 1 of 1 | The same board as `PROBOOK12`. One trail, ending on the goal rail. |
| `TKLKNFJGT3` (1) | labelled finished, s54-t7 | 6 starters | 4 of 4 | Four short trails, each onto a goal rail. Two pads show no trail. |
| `YDKAQDKQ4J` (1) | probe, `rail_board/directions1` | 5 starters | 5 of 5 | Five trails, each into a goal basin. |

17 courses, 28 runs: 8 in the labelled corpus (all labelled finished) and 20 on probe boards. None has a goal under a level, so `s59-t30` would not change any of them. (Measured.)

`QUQF9P52HG` is the case that shows the gap. Seven pads, and only one marble visibly ran. The reader reads a pad with no trail as a pad that loaded no marble, so it does not count against the run. The run reads verified on 1 of 1 trails. The rules decline it, and so would the proposed rule. `54J4LEUUKW`, `6ZX7WEFRTJ` and `TKLKNFJGT3` show the same pattern with fewer silent pads. All four are boards with several pads, which deliver never hands out.

## What changing the rule would move

The change is one condition in `label_run`: verify a seen finish only when the rules say VALID, whichever frame saw it. A hit then falls through to the rules check and is rejected.

- **Hand-outs: nothing.** All 253 hand-out runs verified by the last frame read VALID. (Measured.) Deliver plays only routes `check_course` calls VALID, because `route_search._is_valid` keeps no other route (`traxgen/route_search.py`, line 577). So a hand-out becomes a hit only if the rules change between when the course is picked and when it is judged. (Inferred.) Four candidates from `20261201-035316` read UNMEASURED today: two for a DROP above a pillar, two for a rail end at a CATCH. So the rules moved under them after they were picked. (Inferred.) Their play button was inactive, so they are rejected either way. (Measured.)
- **The labelled scorer: 8 real finishes would become rejected.** On `eval_hidden_miss --all`'s 142 runs, today's finished row is 114 verified / 13 unverified valid / 0 rejected. That matches s59-t30's "before". With the change it would be 106 / 13 / 8, and no miss would move. (Inferred: the scan's labels, put through `label_run`'s code path.) The 8 are `6ZX7WEFRTJ`, `95LZ9N3ISO`, `OGIVHBFRK7` (both runs), `PROBOOK12`, `T8BHWZYO9R`, `THIIEUH35Z` and `TKLKNFJGT3`. Each did finish, and the eye agrees.
- **Probe boards: no effect in practice.** The 20 probe runs would label rejected. But only `deliver.py`, `eval_hidden_miss.py` and `render_course.py` call `label_run`, and the probes judge themselves. (Measured with grep.) A hand-run `render_course --detect-finish --course` on a board with several pads would read rejected instead of verified. (Inferred.)
- **What it buys.** It closes a door no hand-out has walked through. A course the rules call INVALID could not be verified just by being seen. The only such course so far is s59-t30's synthetic one. (Measured: 0 on disk.) It also keeps "verified" off the multi-pad boards where some pads ran no marble, like `QUQF9P52HG`. (Measured, on probe boards only.)
- **What it costs.** Today it costs nothing on hand-outs. It costs 8 runs in the labelled set, which go from verified to rejected although they finished. The tests that pin those counts would need updating. I did not check which tests those are. (Guess.)

## Seen on the way (not this question)

Five hand-outs from s58's first night were stored as verified and handed out: `GMLEHTJNTT`, `MZUAK96LU6` and `VJ4CM76ARU` (round `20261207-224309`), and `TV7WBR7QUI` and `XM353ZDJNJ` (round `20261207-231939`). Today's code reads them as unverified valid, because their goal is drawn under the raised part of the route. The rules call all five VALID. This is s59's goal-hidden change working as meant, not a disagreement with the rules. (Measured.)
