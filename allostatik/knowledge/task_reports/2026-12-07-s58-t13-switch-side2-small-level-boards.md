# s58-t13 — measurement boards for #31 and #46, offline half

**Status:** DONE

**In one paragraph:** Three boards are built, uploaded and waiting for a live run. For #31, two boards, one per switch kind: `YLEIFEK4QW` (SWITCH_LEFT) and `MDMUDDFDQT` (SWITCH_RIGHT). On each, two marbles enter the switch by side 2, one after the other, through a THREEWAY that merges their routes. If side 2 flips the lever, the second marble leaves by the other branch, and a trail runs into a named cell beside the switch. If not, nothing does. Each board also has a control: the far pad alone, which must leave by the first marble's branch. For #46, one board, `5OX8JSAB65`: a large level and a small level side by side, both at 2.16, each with two basins fed by short rails from pads 12 and 13 up. Where a level's tiles stand decides which rails the app draws. At +1 (D128) pad 12 is drawn and pad 13 is not; at +0 neither is; at +2 both are. The large level is the control. The small level answers the question if its two rails read like the large level's, and its manifest names the rail cell where each other answer differs. Whether a small level counts against `transparent_levels` is an inventory question the app cannot answer.

## Open (written before the work)
- **Goal:** Build two boards for live runs: one where a second marble follows a first through a switch entered by side 2 (#31), and one with a small level, which the app draws though Colby's set has none (#46, D131).
- **Scope:** `scripts/probe_switch_side2.py`, `tests/test_probe_switch_side2.py`, `scripts/probe_small_level.py`, `tests/test_probe_small_level.py`.
- **Budget:** 90 minutes; uploads allowed (at most 8), no renders.
- **Done check:**
  1. *Step:* build each board from measured pieces, write it with a manifest (what each run should show if the answer is yes, and if no) under `screenshots/`, and upload with `--upload`.
  2. *True after:* each board has a code, a sha256, and declared readings for both answers, so the live run can only be read one way.
  3. *Miss cases:* a board where both answers produce the same frames; a small level placed where the app draws nothing (#43); a declared reading written after the run.
  4. *Reads:* the manifests, the course files, `scripts/probe_switch_flip.py` (s48's board), `scripts/height_pieces.py` (s55's level boards).
  5. *Check:* the tests rebuild each board to its sha256, and the manifest's two readings differ in a named cell.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
  - **#31, the switch.** Only one cell touches a switch's side 2, so two marbles can only reach it in turn if something merges their routes there. The THREEWAY does: in by 1, 2 or 3, out by 5 (D124). Its side 5 faces the switch's side 2. The near pad feeds its side 2. The far pad sits behind three X-intersections on its side 3, so its marble arrives second, as on s48-t4's board. A walk through the measured tables (D099, D124) puts both marbles into the switch by side 2, the near one after 2 cells and the far one after 5.
  - Four tests did not fit on one board with two clear cells past each branch. So the boards split by kind, each with its pair and its control. Each board answers #31 alone.
  - Declared readings, left board `YLEIFEK4QW`, switch at (-2, 2): the near marble leaves by side 4. Flip: the far marble leaves by side 0, a trail into (-2, 3). No flip: it leaves by side 4 too, no trail into (-2, 3). Control at (4, -1): one marble, out by side 4.
  - Right board `MDMUDDFDQT`, switch at (-2, 2): the near marble leaves by side 0. Flip: the far marble by side 4, a trail into (-1, 1). No flip: by side 0, no trail into (-1, 1). Control at (4, -1): out by side 0.
  - Not an answer: a second marble that stops in the switch, a control that leaves by the other branch, or the far marble reaching the switch first (mid-run frames show the order).
  - **#46, the small level.** The corpus on disk, as the parser reads it, has 752 small levels in 201 courses. Their pillars stand on three alternating neighbour cells, NE, W and SE in 460 of them, the same directions as the large level's corners. The board uses that triple and puts no tile on a pillar cell (#43).
  - Both levels at layer height 6 small stackers (2.16). Each has a basin on its E edge fed from a pad 12 up, and one on its NW edge fed from a pad 13 up, each by a 2-cell rail (s55-t52's repro shape). A short rail is drawn within a fall of 5 (D123).
  - Declared readings, `5OX8JSAB65`: large pad 12 (-3, 4) drawn over (-2, 3), a marble into the basin at (-1, 2); large pad 13 (-3, -2) not drawn over (-3, -1), no marble. Yes (small like large): small pad 12 (3, 1) drawn over (4, 0), a marble into (5, -1); small pad 13 (4, -4) not drawn over (4, -3), no marble. No, lower (+0): no rail over (4, 0). No, higher (+2 or more): a rail over (4, -3).
  - Read it from `before.png` first (which rails are drawn), then from which pads loaded a marble. The trail reader puts the small basin at +1, the value under test, so its in-goal distance is not the evidence.
  - Uploads: 3 of the 8 allowed. No renders, no device.
- **What changed:** `scripts/probe_switch_side2.py`, `tests/test_probe_switch_side2.py`, `scripts/probe_small_level.py`, `tests/test_probe_small_level.py` (all new). Out of git: `screenshots/switch_side2/{left,right}.course`, `boards.json`; `screenshots/small_level/board.course`, `board.json`.
- **Evidence:**
  - Codes in the manifests: left `YLEIFEK4QW` (sha256 `8161b758...`), right `MDMUDDFDQT` (`2f317177...`), small level `5OX8JSAB65` (`2a8edc11...`). The tests pin these hashes and rebuild each board to them.
  - The new tests: 16 passed, serially. They check that each pair's two readings differ in its watch cell, that each control's do not, that the small level's rails give a different drawn set at +0, +1 and +2, and that the large level's read D128.
  - Validator, as designed: the switch boards are goal-less and app-only (only INVENTORY_BUDGET_TILES and MISSING_STARTER_OR_GOAL). The level board flags exactly the two pad-13 rails (RAIL_DROP_LIMIT, 13 to 7) and the second level against a one-level set.
  - The trail reader takes the level board with no goal hidden.
  - ruff: clean on the four files.
  - Full suite, once, `-n 3`: 1967 passed in 197.92 s.
  - `task_check`: `s58-t13: in scope -- 5 files changed since open commit 272d6a1, all declared`.
- **Decisions made inside the task:**
  - #31 uses a THREEWAY to merge two routes into side 2. A side-2 entry can only be tested by a second marble through the same side.
  - Two boards, not one: a search found four tests only at spacing 2 with one clear exit cell, too close for one trail per test.
  - Far-pad-only controls, so a far marble that leaves by the other branch on its own cannot pass for a flip.
  - #46 tests the rail limit, not s55-t28's rising rail. A bounced marble's trail ends 23 to 29 px from its basin (`trail.py`), and on a board with several routes the burst cannot say which one finished. A rail drawn or not is seen before play.
  - Pads 12 and 13, so +0, +1 and +2 each draw a different pair of rails.
  - Basins on the levels, not drop pieces: no CATCH, no goal hidden under a level.
- **For the record:**
  - `plan.md` #31: boards `YLEIFEK4QW` and `MDMUDDFDQT` are built, with readings declared in `screenshots/switch_side2/boards.json`. The live run is still owed.
  - `plan.md` #46: the app can answer the height half, not the inventory half. Board `5OX8JSAB65`, readings in `screenshots/small_level/board.json`. Its large pad 13 is also a first: a rail one past its limit onto a level piece, predicted not drawn.
  - `plan.md` #43, a corpus fact: app-saved courses often put a tile on a pillar's top cell, 1,368 of 2,256 small-level pillar tops and 2,324 of 4,916 large-level ones. So a pillar-top tile alone may not be what drew s55-t37's board empty. The checker's UNMEASURED for it stays right.
  - Corpus: small-level pillars always stand on three alternating neighbours, (-1, 1), (0, -1), (1, 0) in 460 of 752 and the other three in 292.
- **Friction:**
  - The worktree refuses compound shell commands, so scratch scripts in the scratchpad add the worktree to `sys.path` themselves.
  - The first switch layout tried four tests on one board and found no room.
- **Next:** the live half. Play all three in one boot with `uv run python -m scripts.probe_finish_frames --link YLEIFEK4QW MDMUDDFDQT 5OX8JSAB65`, then read each run's `before.png`, mid-run frames and last frame against the manifests.
