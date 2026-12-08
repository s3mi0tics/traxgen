# s58-t43 — the boards no judge reads: #31, #46, and two rail-limit misses, by eye

**Status:** DONE

**In one paragraph:** All three questions have a reading from the frames. #31: yes, a marble that enters a switch by side 2 flips the lever. On both boards the second marble left by the other branch, the first marble got there first, and the far-pad-only controls left by the first marble's branch. #46: the small level reads like the large one. On both, the pad 12 rail is drawn and its marble lands in the basin, and the pad 13 rail is not drawn and its pad loads no marble. So a small level's tiles stand 1 higher too, as D128 says for a large level (one board). The two rail-limit misses are real: neither rail is drawn. Drop 27 over 3 cells shows no rail where its drop-28 neighbour's rail is visible. Drop 34 over 2 cells can't be judged from `before.png`, because its drop-35 neighbour's rail, which was drawn, is just as hidden behind its tower. But neither pad ever moved or left a trail. So the length rule is wrong on these two rails. It is not a hidden trail.

## Open (written before the work)
- **Goal:** Read by eye the frames s58-t29 left unjudged: #31's switch boards (`YLEIFEK4QW`, `MDMUDDFDQT`), #46's small-level board (`5OX8JSAB65`), and the rail-limit rails at drops 27 (3 cells) and 34 (2 cells) on `5WJPCP7SHX`, which drew no trail where the length rule predicted one.
- **Scope:** this report only.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* for each board, compare `before.png` and the last frame with the manifest's two declared readings (`screenshots/switch_side2/boards.json`, `screenshots/small_level/board.json`, `screenshots/rail_limit/boards.json`) and say which reading the frames show.
  2. *True after:* #31 and #46 each have a reading or "cannot tell" with the reason; each of the two rail-limit misses is drawn-but-hidden or not drawn.
  3. *Miss cases:* a reading chosen that neither declaration named; a rail called not drawn when a tall pad hides it; the judge's own output used instead of the frames.
  4. *Reads:* the frames under `screenshots/finish_frames/<code>/`, the manifests.
  5. *Check:* every reading names the frame and the cell it was judged on.
- **Outcomes declared before any live run:** none; the boards' readings were declared by s58-t13 and s58-t21 before they played.

## Close

- **What happened:** I looked at each board's `before.png`, its run frames and its last frame. I cropped at full size around the named cells and placed them with `STANDARD_SQUARE_SCREEN` plus `trail.RAISE_PX` for height (all four boards sit on the standard square). Where seeing wasn't enough, I counted changed pixels against `before.png` in a box 90 px wide around each pad head and basin, frame by frame (a pixel counts as changed if it moved more than 30 grey levels). I wrote each reading below before looking at any judge output, and I ran no judge.
  - **#31, `YLEIFEK4QW` (SWITCH_LEFT at (-2, 2)).** In `after_00`, the near marble (red) is already past the switch, heading out by side 4, and the far marble (green) is still in the crosses. So the order is right. In `after_10`, red leaves by side 4 toward (-1, 1), and green leaves by side 0 into the watch cell (-2, 3), then rolls off onto the plate (a lost-marble hexagon shows in `after_06`). Control at (4, -1): one blue marble goes out by side 4 and leaves no trail into (4, 0). **Reading: flip.**
  - **#31, `MDMUDDFDQT` (SWITCH_RIGHT at (-2, 2)).** In `after_00`, red is past the switch going out by side 0 and green is still in the crosses. In `after_11`, red leaves by side 0 into (-2, 3), and green leaves by side 4 into the watch cell (-1, 1). Control at (4, -1): one blue marble goes out by side 0 into (4, 0), with no trail into (5, -2). **Reading: flip.**
  - Weaker signs that agree: on both controls, the lever looks swung in the frames after the lone marble passes (`before` against `after_04`). In both pairs it looks swung after the first marble and back after the second. The trails are the evidence, the lever only supports them.
  - **#46, `5OX8JSAB65`.** `before.png` shows both levels.
    - Large pad 12 at (-3, 4): a rail is drawn over (-2, 3), and a red marble lands in the basin at (-1, 2).
    - Small pad 12 at (3, 1): a rail is drawn over (4, 0), and a green marble lands in the basin at (5, -1).
    - Large pad 13 at (-3, -2) and small pad 13 at (4, -4): no rail shows over (-3, -1) or (4, -3). At this angle the pad sits close in front of its basin on screen, so seeing no rail is not enough by itself. The pads decide it: 0 changed pixels at both pad-13 heads and both of their basins in all 11 frames. The pad-12 heads change by 102 and 115 px while their marbles run. Seen this way, the only changes in the whole frame are the two pad-12 trails.
    - **Reading: yes, the small level reads like the large one** (the large level is the control, and it matches D128's raise of 1).
  - **Rail limit, `5WJPCP7SHX`, drop 27 over 3 cells (pad (1, 1), basin (1, 4)).** In `before.png`, the drop-28 neighbour (pad (4, -6)) has the same layout, and its rail shows as a dark diagonal between the tower and the basin. The drop-27 test shows no rail there. In the run, its pad head and basin have 0 changed pixels in all 12 frames. The drop-28 pad box shows 355 from `after_00` on, with a red trail into its basin. **Not drawn.**
  - **Rail limit, `5WJPCP7SHX`, drop 34 over 2 cells (pad (4, 0), basin (4, 2)).** `before.png` cannot tell. The drop-35 neighbour (pad (7, -6)) looks the same as this test at 2x zoom. Its rail drops almost straight down behind its tower, and that rail was drawn: from `after_00` on, its pad head changes and a green trail shows through the tower (479 changed px at the pad). The drop-34 pad head has 0 changed pixels in all 12 frames. Its basin also has 0, except in `after_06`, where 768 px come from the drop-28 goal's sparkles spilling into the box (checked on the crop). No trail shows anywhere near it. **Not drawn, read from the pad, not from `before.png`.**
  - The board's own controls agree. The drop-5 rail is drawn (trail into its basin). The drop-6 pad has 0 changed pixels at its head and basin in every frame, the same as the two misses.
  - The finish burst agrees too. In `after_06` it comes as five separate sparkle clusters, each a little above one of the five goals whose pad released a marble (drops 5, 21, 22, 28, 35). Nothing shows above the drop-27 or drop-34 goal.
- **What changed:** this report only. Scratch scripts and crops are in `/private/tmp/claude-501/s58-t43/`, outside the repo.
- **Evidence:**
  - Frames read: `screenshots/finish_frames/{YLEIFEK4QW,MDMUDDFDQT,5OX8JSAB65,5WJPCP7SHX}/` (one run each, 2026-12-07 23:48 to 23:56, no `run_N` folders).
  - Each reading above names the frame and the cell it was judged on.
  - `task_check`: `s58-t43: in scope -- 1 files changed since open commit 1963dbc, all declared`
- **Decisions made inside the task:**
  - "Not drawn" is read from the pad, not from the missing rail. A pad with no rail loads no marble (s55-t11). On these boards, every pad that released a marble changed its head and left a trail. A rail can be hidden behind a tall pad. A marble's trail shows even through a tower, as it did at drop 35.
  - For drop 34, I said `before.png` cannot tell rather than calling it from that frame. The drawn drop-35 rail looks the same there.
  - I did not run `probe_rail_limit --judge` or any other judge. The kickoff and s58-t29's report already named the judge's rail-limit result, and the frames agree with it.
- **For the record:**
  - `plan.md` #31: **answered (s58-t43): yes.** A marble entering a switch by side 2 flips the lever, on SWITCH_LEFT (`YLEIFEK4QW`) and SWITCH_RIGHT (`MDMUDDFDQT`), one run each. Near marble first, far marble by the other branch, and both far-only controls by the first branch. So every pass measured so far flips the lever. #27's state search can treat a pass as a flip on any entry side that lets a marble through.
  - `plan.md` #46: **height half answered (s58-t43).** A SMALL_LAYER stands its tiles 1 higher, as a LARGE_LAYER does (D128). One board, `5OX8JSAB65`: pad 12 drawn and landed in the basin on both levels, pad 13 not drawn and no marble on both. Whether a small level counts against `transparent_levels` is still Colby's inventory call.
  - `plan.md` #39: s58-t21's length rule is wrong on 2 of the 15 board rails. On `5WJPCP7SHX`, drop 27 over 3 cells and drop 34 over 2 cells are not drawn (they are not hidden trails). Both sit nearest an exact long-rail length (+0.13 and +0.06), while the drawn long rails sit +0.88 (drop 28) and +1.00 (drop 35) over. A guess, not measured: the long rail's window may start above +0.13, or CELL may not be exactly 12. The corpus has one rail at each of those two pairs, so the claim that the rule explains all 14 corpus far-past rails drops to 12, unless those two differ in some way this board does not test. The validator change s58-t21 proposed stays on hold.
  - `observations.md` candidate: when a rail drops steeply behind a tall pad, `before.png` shows a drawn rail and a missing one the same way. Judge drawn or not from whether the pad released a marble. Pixel change at the pad head, frame by frame, is a cheap, clean test: 0 against 59 to 544 on these boards.
  - #66, a note: on `5WJPCP7SHX` the burst came as one cluster per finishing goal (`after_06`), not as one celebration over the middle of the board as on s46's ring board. Why the two boards differ is open.
- **Friction:** none. Scratch scripts ran with `uv run --no-project --with pillow`, each in its own call.
- **Next:** refit #39's rule with the two misses in: a long-rail window that leaves out +0.06 and +0.13, or a different quantity. The cheap test is the existing live rails plus these two. Then #31's answer goes into the checker's switch rule. D104's guard on marble order stays.
