# s54-t6 — the trail reader on harder cases

**Status:** STOPPED -- needs Colby: the trail reader calls a real miss a finish. A marble that stops against the foot of a wrongly turned goal rail ends 11-15 px from the goal cell's centre, closer than real finishes (28-44 px), and D117 lets the trail decide. Should the trail keep deciding on GOAL_RAIL goals once it also reads which way the rail points (s54-t7 is testing that offline now), or should a trail-finish need the burst to agree until then?

**In one paragraph:** five courses stressed the trail reader. Four came out right: a five-piece route, two pads far apart, and two pads two cells apart, each with every trail read in its goal at 27.9 to 43.6 px, so the near-pad worry did not fire at two cells. But the negative control failed. `miss` (`NEJM79WSO7`, s54-t5's first course with only its goal rail turned one step) read `finished (by trail)` on two runs, 12.1 and 11.2 px from the goal, while the burst saw nothing (0 sparkles, no burst, both runs). The frames show why: the marble stops against the foot of the turned rail, inside the goal's cell, and never climbs it. `one_misses` read the same route in goal at 15.3 px, and its board-wide burst came from the other route's real finish. The trail reader judges a goal rail by distance from the cell centre, and that cannot tell "on the rail" from "stopped at its foot". This is a false finish in D117's deciding check.

## Open (written before the work)

- **Goal:** s53's order step (2). Five courses on the standard square stress what the trail reader (D117) can and cannot read, and each is rendered and judged against an outcome declared here. The first case is a negative control, because no live run has yet shown the trail reader say "not finished".
- **Scope:** `scripts/probe_trail_cases.py` (new), `tests/test_probe_trail_cases.py` (new). The courses and the manifest go to `screenshots/trail_cases/`, which is gitignored.
- **Budget:** one delegated build (pstack Feature: one owner in its own worktree, reviewed by me), then 5 `--fresh` renders, one at a time, with swap checked before each and none above 5 GB.
- **The cases, and the outcome declared for each:**
  1. `miss`: s54-t5's `s-1` route (`63XPQEQE6K`) with only its GOAL_RAIL turned to a rotation the checker calls INVALID. Expect: play button active; the trail ends outside the goal; `finish: not finished (by trail: 1 of 1 trails end outside a goal)`.
  2. `long`: the first course `generate --search --max-pieces 5` hands out (five middle pieces). Expect: finished by trail.
  3. `two_far`: two VALID one-pad routes on disjoint cells, pads at least four cells apart, each with its own goal. Expect: `2 of 2 trails end in a goal`.
  4. `two_near`: two VALID one-pad routes whose pads are exactly two cells apart, the routes leaving in different directions. No outcome declared: s52-t4 says pads closer than about two cells can claim each other's trails, and this case measures where that limit is. The ground truth is the burst plus my own reading of the last frame.
  5. `one_misses`: case 3 with one goal turned as in case 1. Expect: `not finished (by trail: 1 of 2 trails end outside a goal)`.
- **Done check:**
  1. *Step:* build the five courses (offline tests), upload, render each with `--detect-finish --course`.
  2. *True after:* we know whether the trail reader says not finished on a real miss, reads two trails on one board, and where the near-pad limit sits.
  3. *Miss cases:*
     - The miss case's trail is never read, because no trail was found and the burst decides instead.
     - A case is rendered from bytes other than the built file's.
     - A failed render is counted as a verdict.
  4. *Reads:* each render's `finish:`, trail-end and burst lines; each course's sha256 against the manifest; the last frame of the cases with no declared outcome.
  5. *Check:* every declared outcome is compared line by line with what the render printed, and a mismatch is reported as a mismatch.
- **Outcomes declared before any live run:** as listed under the cases.

## Close

- **What happened:**
  - An Opus agent built the five cases in its own worktree (branch `s54-trail-cases`, `f8ca535`). I reviewed it and took it in whole.
  - The two-pad cases are held to `TWO_PAD_SET`, the starter set plus one STARTER and one GOAL_RAIL, because the set has one of each. A test pins that the budget messages are their only errors.
  - Uploaded: `miss` NEJM79WSO7, `long` CM6U8242HX, `two_far` T8BHWZYO9R, `two_near` 95LZ9N3ISO, `one_misses` WLTPUBTGFJ.
  - The `render_course --fresh` campaign (one boot per case): `miss` and `one_misses` rendered. `long`, `two_far` and `two_near` each failed both attempts in their boot: the launcher was in front after a 90 s main-menu wait, then the `monkey` launch timed out (#21, #80).
  - A `probe_finish_frames --link` run then played the miss and those three in ONE boot, all four, with frames saved. Swap 3.8 GB, load 4.2.
  - Each run's saved frames were judged with `trail.judge_trail` and its course file.
- **What changed:** `scripts/probe_trail_cases.py`, `tests/test_probe_trail_cases.py`.
- **Evidence:**
  - `s54-t6: in scope`, 17 tests passed.
  - Declared against measured:

    | case | declared | trail verdict | trail ends | burst | match |
    |---|---|---|---|---|---|
    | miss, run 1 | not finished | finished | 12.1 px | not_finished, 0 sparkles | **no** |
    | miss, run 2 (probe) | not finished | finished | 11.2 px | not_finished, 0 sparkles | **no** |
    | long | finished | finished | 32.5 px | finished, 8 sparkles | yes |
    | two_far | 2 of 2 | 2 of 2 | 27.9 / 37.1 px | finished, 68 | yes |
    | two_near | none declared | 2 of 2 | 37.5 / 43.6 px | finished, 15 | (no cross-claim at 2 cells) |
    | one_misses | 1 of 2 outside | 2 of 2 in goal | 15.3 / 36.2 px | finished, 6 (board-wide) | **no** |

  - The frames, cropped: `screenshots/trail_cases/miss_grid.png` (before play, then three frames after: the trail ends against the turned rail's foot) and `two_far_pair.png` (both trails run up their rails).
- **Decisions made inside the task:**
  - Took the agent's `TWO_PAD_SET`.
  - Re-ran the four cases through `probe_finish_frames`, which saves frames and plays several codes per boot, rather than retrying `render_course --fresh`, which saves none.
  - Stopped here rather than changing `trail.py`, because the result overturns how D117's check reads a goal rail.
- **For the record:**
  - `decisions.md`, D117 amendment owed: on GOAL_RAIL, the trail's distance from the cell centre is not a finish. It gives a false finish when the marble stops at the foot of a turned rail.
  - `observations.md`: a check decided on runs that all finished (every in-goal end on record was a finish) had never been shown a miss that ends inside the goal's cell. Same family as #64 and #74: a calibration set with no negative case.
  - #21: on 2026-11-30, `--fresh` per case gave 3 dead boots of 5 at 3.3 GB swap, while one `probe_finish_frames` boot played 4 of 4.
  - The near-pad limit did not fire at 2 cells apart.
- **Friction:** `render_course` keeps no frames after play, so a surprising verdict cannot be looked at without another run. Item 16's sidecar work should keep `before.png` and the last frame.
- **Next:** s54-t7, an offline test of goal-rail rules that read the rail's direction, against every labelled run on disk. It doesn't change `trail.py`; it gives Colby's answer evidence.
