# s58-t47 — a rail-limit rule that fits every rail measured

**Status:** DONE

**In one paragraph:** The length rule still fits every rail measured, all 39 of them. The cell just isn't 12 small stackers wide. It is between 12.075 and 12.647. Move s58-t21's CELL from 12 to 12.1, change nothing else, and the rule gets all 39 right, tonight's two misses included. No rule that only caps the drop or the slope at a given cell distance can fit. At 2 cells the app draws drop 35 and not 34, and at 3 cells it draws 28 and not 27. The live rails pin the length rule down so tightly that, over every whole drop at 2 to 4 cells, its fitted range disagrees with itself at just two rails: drop 36 over 2 cells and 29 over 3. Both are not drawn if the cell is under about 12.33, and both are drawn if it is over about 12.39, where the rule needs a third number (a rail a little short also fits). The edge board `9JFXHJKODZ` plays those two, beside repeats of the four rails that set the fit's bounds. It is uploaded, not played.

## Open (written before the work)
- **Goal:** Neither the height rule (11 of 15 on tonight's boards) nor s58-t21's length rule (13 of 15; its two misses confirmed real by s58-t43) fits every rail seen live. Find a rule that fits all of them, s55's included, and design the board that would test its edges.
- **Scope:** `scripts/probe_rail_limit.py`, `tests/test_probe_rail_limit.py`.
- **Budget:** 90 minutes; uploads allowed (at most 4), no renders.
- **Done check:**
  1. *Step:* add tonight's 15 outcomes (s58-t29, s58-t43) to the rail table, test candidate rules against every known rail (e.g. the length rule with a band per rail kind, a slope limit, a limit on the drop per cell for 3-cell rails), and build a board where the survivors disagree.
  2. *True after:* the table lists every known rail with each candidate's prediction; at least one candidate fits all, or the report says none does and what the misses share.
  3. *Miss cases:* a rule fitted with one free number per miss; tonight's two misses left out; a board on which the survivors agree.
  4. *Reads:* s58-t21, t29 and t43 reports, `screenshots/rail_limit/boards.json`.
  5. *Check:* the tests pin the table's verdicts for each candidate, and the new board's manifest lists each candidate's prediction per rail.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
  - **First, I checked the second board's readings.** s58-t29's judge read "no trail" for all six tests on `QUQF9P52HG`. A tall pad can hide a trail (s58-t43). So I counted changed pixels at each pad head and basin, frame by frame, the way s58-t43 did. All six pads and basins show 0 in all 12 frames. The control shows 134 to 295 at its pad. So all six are not drawn.
  - **The table now holds 39 live rails:** 22 from s55, 15 from s58-t21's boards, and EC5F4HNDRB's 2. Each candidate's verdict on every rail is in `uv run python -m scripts.probe_rail_limit`. The rails it gets wrong:

    | Candidate | Numbers fitted | Right of 39 | Wrong on (cells, drop) |
    |---|---|---|---|
    | height (the validator) | 0 (5, 7, 8 are the manual's) | 33 | (2, 21), (2, 22) x3, (2, 35), (3, 28) |
    | length, s58-t21's point: CELL 12, STRETCH 1.08 | 2 | 37 | (3, 27), (2, 34) |
    | **length_low: CELL 12.1, STRETCH 1.08** | **2** | **39** | none |
    | **length_high: CELL 12.5, STRETCH 1.01, COMPRESS 0.63** | **3** | **39** | none |
    | provenance | 0 | 35 | (2, 21), (2, 22), (2, 35), (3, 28) |
    | pieces | 0 | 35 | (2, 21), (2, 22), (2, 35), (3, 28) |
    | gap | 1 | 32 | (3, 27), (2, 34), (3, 26), (2, 23), (2, 28), (3, 31), (4, 24) |

  - **A cap on the drop can't work, whatever its numbers.** At 2 cells the app draws 21, 22 and 35, and not 6, 7, 20, 23, 28 or 34. At 3 cells it draws 28, and not 8, 9, 26 or 27. A rule that draws everything up to some drop, or up to some slope, has to get one of each pair wrong. That rules out height, slope, gap, provenance and pieces with no fitting at all. The drawn drops come in windows, which is what a length rule does: as the drop grows, the rail's length passes through a short, a medium and a long rail's length in turn.
  - **The length rule, refit.** It has three numbers: CELL (a cell's width), STRETCH (how much longer than its flat length a rail may be) and COMPRESS (how much shorter). The live rails alone allow CELL from 12.075 to 12.647. COMPRESS rises with CELL, from 0 to about 0.9. STRETCH stays between 0.95 and 1.10. s58-t21 needed an assumption to bound COMPRESS. Tonight's rails bound it, so the assumption is gone.
  - **Why the fit lands there (explain the number).** Five rails set every edge of the fit. (3, 27) not drawn sets CELL's floor, since its length must fall short of a long rail. It also caps COMPRESS. (2, 21) drawn sets COMPRESS's floor. (2, 5) drawn sets STRETCH's floor. (4, 9) and (2, 23) not drawn cap STRETCH. Four of those five were played once. s58-t21 picked CELL 12 because two corpus rails, (3, 27) and (2, 34) in `PIY8D8HQN4`, narrowed its range to 11.97 to 12.42. Those are the same two drops tonight's board refused. So the corpus rails misled the fit, not the rule.
  - **Free numbers against misses.** length_low is s58-t21's point with only CELL moved (STRETCH stays 1.08), and 12.1 was already inside the 11.97 to 13.37 that s58-t21's 24 live rails allowed. So the two misses cost no new number. length_high adds a third. Both points get every rail right. So the data can't yet tell whether rails can be a little short.
  - **Where the fit splits.** Over every whole drop from 0 to 60 at 2, 3 and 4 cells, the fitted range gives one verdict everywhere except at (2, 36) and (3, 29). (2, 36) is not drawn at CELL up to 12.323 and drawn from 12.364. (3, 29) is not drawn up to 12.328 and drawn from 12.393. So those two are the edge tests.
  - **The edge board, `9JFXHJKODZ`** (rail_edge1, sha256 `c01dce8b300a…`): launch pad to goal basin, direction E, one board.
    - (2, 5): the control. Every candidate draws it.
    - (2, 36), (3, 29): the edges. length_low says not drawn, length_high says drawn.
    - (3, 27), (2, 21): repeats of the rails that bound COMPRESS, each played once so far.
    - (2, 34): a repeat of tonight's other miss.
    - (3, 28), (2, 35): drawn neighbours, so a tall pad's drawn rail can be seen beside the misses.

    Every candidate's prediction per rail, and the CELL range for each verdict, are in `screenshots/rail_limit/edge_board.json`, written before any run. Most repeats sit at a different pad than on `5WJPCP7SHX`, so a position quirk would show.
  - **Other shapes I tried, by scratch grid, not committed:**
    - A rail length fixed, with vertical play at the port. No fit: it gives wide windows on steep rails, and the app's are 1 or 2 drops wide.
    - A rail length fixed, with horizontal play. No fit on the grid I tried (CELL 11.5 to 13 by 0.005, extra length and play 0 to 1.5 by 0.01).
    - CELL fixed at 12, with the launch pad's port a little lower than the basin's. It fits only in a sliver: offset -0.19 to -0.17, STRETCH 1.060 to 1.065. It says the same as length_low on the edge board. I read it as a coincidence fit.
    - A band per rail kind (CELL plus two numbers per kind, 7 in all). Not coded. Inferred, not computed: the long rail's band alone decides (2, 36) and (3, 29), and (4, 9) caps it the same way. So it splits on CELL exactly as the shared band does. Seven numbers for 39 rails buys nothing here.
- **What changed:**
  - `scripts/probe_rail_limit.py`:
    - Tonight's 15 rails are in the table (`T21_CODES`, `T21_DRAWN`).
    - The length rule is one typed rule (`LengthRule`) with three points: s58-t21's, low and high.
    - `FITTED` counts each candidate's numbers.
    - `drawn_above_undrawn` holds the no-cap argument.
    - `region` no longer assumes COMPRESS is at most STRETCH. `region_verdict` gives each rail's CELL ranges, and `split_drops` finds the edges.
    - Boards are `Plan`s. s58-t21's keeps its manifest `boards.json`, and the edge board writes `edge_board.json`. `--board` writes the edge board.
    - `--judge` reads both manifests. Beside the trail, it now counts changed pixels at each pad head between before-play and the last frame (s58-t43's method; the last frame so a neighbour's sparkles don't count). It flags a test where the two signals disagree.
  - `tests/test_probe_rail_limit.py`: 23 tests. They pin every candidate's wrong rails, the fitted range, the two split drops, both points' drawn drops, the three boards' sha256, and the manifest. One integration test runs the judge on s58-t29's frames and gets every reading in `T21_DRAWN`.
- **Evidence:**
  - `s58-t47: in scope -- 3 files changed since open commit 7691df6, all declared`
  - `uv run python -m scripts.affected_tests --base 7691df6 --run`: 23 passed. The three integration tests ran (corpus and frames present).
  - `ruff check` on both files: all checks passed.
  - Pad-head counts on `QUQF9P52HG`: six test pads and basins 0 px in all 12 frames. Control pad 134 to 295, basin 709 to 1,459.
  - The judge on `5WJPCP7SHX`: drawn pads 59 to 509 px, undrawn 0. Trail and pad agree on all 15 tests.
  - One upload of the four allowed: `9JFXHJKODZ`. No renders.
- **Decisions made inside the task:**
  - The corpus' far-past rails no longer count as drawn in the fit. Two of them sit at drops the app refused live, so "the editor placed it" is not evidence the app draws it.
  - I named two points, one from each end of the fit, rather than a midpoint. A midpoint would hide the one question the board asks.
  - I left s58-t21's `boards.json` as written. It is the record of what was declared before that run.
  - The judge reads "drawn" from the trail or the pad head. On every played test the two agree.
- **For the record:**
  - `plan.md` #39: the length rule fits all 39 live rails once CELL moves off 12. At CELL 12.1 and STRETCH 1.08 (s58-t21's point with CELL moved), it is right on every one. No drop cap or slope cap can fit: the app draws 35 and not 34 over 2 cells, and 28 and not 27 over 3. The one open number is CELL, 12.075 to 12.647. The edge board `9JFXHJKODZ` (s58-t47) decides which half.
  - Proposed validator change, still held: RAIL_DROP_LIMIT becomes the length check at CELL 12.1, STRETCH 1.08, COMPRESS 0. It draws 0 to 5, 21, 22 and 35 at 2 cells, 0 to 7 and 28 at 3, and 0 to 8 at 4. Hold it until the edge board is played. If (2, 36) and (3, 29) are drawn, use CELL 12.5, STRETCH 1.01, COMPRESS 0.63 instead, which adds 36 and 29.
  - Corpus: both survivors refuse two of the 14 far-past corpus rails, `PIY8D8HQN4` rails 86 (3, 27) and 95 (2, 34). They join double curves at 74 to 107 small stackers up. Either the app saved rails it does not draw, or those pieces' ports sit elsewhere. One look at that course by link would tell.
  - `observations.md` candidate: a fit is only as good as its weakest "drawn". s58-t21 counted two corpus rails as drawn because the app's editor had placed them, and those two set its CELL. They were the two rails the next live board refused.
- **Friction:** none. The worktree guard refused nothing. Scratch scripts ran from the scratchpad, each in its own call.
- **Next:** a live task plays the edge board: `uv run python -m scripts.probe_finish_frames --link 9JFXHJKODZ`, then `uv run python -m scripts.probe_rail_limit --judge`. Declared before that run:
  - (2, 5), (2, 21), (3, 28) and (2, 35) drawn, and (3, 27) and (2, 34) not drawn. Any other reading on these six refutes the length rule at every point in its range.
  - (2, 36) and (3, 29) both not drawn: CELL is at most about 12.33, and length_low stands.
  - Both drawn: CELL is at least about 12.39, and COMPRESS is real (0.4 to 0.9).
  - (2, 36) drawn and (3, 29) not: CELL is 12.364 to 12.393.
  - (3, 29) drawn and (2, 36) not: no CELL in the range does that, so the rule is refuted.
