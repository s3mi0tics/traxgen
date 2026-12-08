# s58-t58 — the validator's rail limit by length (branch only)

**Status:** DONE (branch `s58-t58`, not merged; it waits for Colby and the edge board)

**In one paragraph:** The validator now judges a STRAIGHT rail by its length, not its drop. The rule lives in `traxgen/heights.py` as `STRAIGHT_RAIL`, at CELL 12.1 and STRETCH 1.08, and the validator imports it. It gives the app's verdict on all 39 rails seen live, against 33 for the old drop limit. Over the corpus it flags 2 rails instead of 14. It changes no route the search can make and no labelled run. One test outside this task's scope still pins the old rule and now fails. So the branch needs a small companion change before it can merge, given below.

## Open (written before the work)
- **Goal:** Put s58-t47's length rule (fits all 39 live rails; CELL between 12.075 and 12.647) into the validator's STRAIGHT-rail check on a branch, with the edge board's two outcomes left to set CELL, for Colby: it changes which rails the search may place.
- **Scope:** `traxgen/validator.py`, `tests/test_validator.py`, `traxgen/heights.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* replace the drop-limit check for STRAIGHT rails with the length rule (CELL and STRETCH as named constants, citing s58-t47), keeping the rail-kind bands.
  2. *True after:* all 39 live rails get their measured verdict; the corpus count of flagged rails and the search's route count are reported before and after.
  3. *Miss cases:* the old limit still applied somewhere; CELL set past the measured range; the branch merged.
  4. *Reads:* s58-t21, t29, t43, t47 reports, `scripts/probe_rail_limit.py`'s rail table, the corpus.
  5. *Check:* a test walks the 39-rail table through the validator, and the report has the before/after counts.
- **Outcomes declared before any live run:** none; the edge board `9JFXHJKODZ` will pin CELL when played.

## Close

- **What happened:**
  - I moved the length rule's core from `scripts/probe_rail_limit.py` into `traxgen/heights.py`. It is a small typed rule, `LengthRule(cell, stretch, compress)`, with `port_length`, `nearest` and `draws`. The validator's point is `STRAIGHT_RAIL`, built from three named constants: `RAIL_CELL` 12.1, `RAIL_STRETCH` 1.08, `RAIL_COMPRESS` 0. That is s58-t47's `length_low`. The comment beside them says what the edge board decides.
  - RAIL_DROP_LIMIT now asks `STRAIGHT_RAIL.draws(cells, drop)`. It still reads rail ends the same way and still skips rails that are not 2, 3 or 4 cells apart. The three bands, one per rail kind, stay: a rail fits a short, medium or long rail, or it errs. The message names the rail it came nearest and by how much.
  - What the validator now accepts, by cells apart: 2 cells, drops 0 to 5, 21, 22 and 35. 3 cells, 0 to 7 and 28. 4 cells, 0 to 8. A test pins these lists.
  - **Before and after, measured:**

    | What | Before (drop limit) | After (length rule) |
    |---|---|---|
    | 39 live rails right | 33 | 39 |
    | Corpus STRAIGHT rails flagged (700 courses) | 14, in 5 courses | 2: `PIY8D8HQN4` rails 86 (3, 27) and 95 (2, 34) |
    | Labelled runs whose course changes validity | 160 read | 0 change; none had a RAIL_DROP_LIMIT error before either |
    | Search routes, deliver's depth 3 with one rail | 4,474,543 of 4,580,573 candidates | the same (see below) |
    | Courses under `screenshots/` that change | 279 read | 4: the two corpus rebuilds and the two rail-limit boards |

  - **Why the route count can't move.** I read every rail in every search candidate the validator's way: 4,580,573 candidates at depth 3 with one rail, and 20,028,659 at depth 3 with two rails and levels. Every rail drops 0, 1, 2 or 5 over 2 cells, 0, 4, 6 or 7 over 3, or 0, 5 or 8 over 4. All are whole drops within the old limits, and both rules draw every one. So no candidate changes its verdict. The before count also found 0 RAIL_DROP_LIMIT errors among the 4,490,379 candidates the checker calls VALID. I stopped the full count of the second setting (about two hours) because the pair reading already covers it.
  - The rule clears 12 corpus rails: EC5F4HNDRB's two (drawn live) and ten more in `PIY8D8HQN4` (seven), `9AEECDMMIK`, `KLISZQMOG4` and `ANR3TFLSJG`. All 12 drop 21 or 22 over 2 cells, or 28 over 3. The two it still flags are the two drops the app refused live on `5WJPCP7SHX`.
- **What changed:**
  - `traxgen/heights.py`: `LengthRule`, `RAIL_CELL`, `RAIL_STRETCH`, `RAIL_COMPRESS`, `RAIL_SPANS`, `STRAIGHT_RAIL`.
  - `traxgen/validator.py`: RAIL_DROP_LIMIT uses `STRAIGHT_RAIL`; `_RAIL_MAX_RISE` is gone.
  - `tests/test_validator.py`: the 39-rail walk through the validator (integration); the drawn-drop lists; the four steep rails `5WJPCP7SHX` drew and the two it didn't; a check that the probe's `LENGTH_LOW` names the same numbers; the corpus test now expects the 2 rails.
- **Evidence:**
  - `s58-t58: in scope -- 4 files changed since open commit ee32289, all declared`
  - `uv run python -m scripts.affected_tests --base ee32289 --run`: 2 failed, 1937 passed in 190 s. Both failures are `tests/test_probe_rail_limit.py::test_each_board_errs_only_where_the_height_rule_says`, which pins the old rule (see Next). The script takes no `-n` flag, so it ran with the default workers.
  - `tests/test_validator.py` after the last edit: 185 passed.
  - Mutation: with `RAIL_CELL` set back to 12.0, the 39-rail test names the (3, 27) rail on `5WJPCP7SHX`, the corpus test misses both `PIY8D8HQN4` rails, and the drawn-list and probe-match tests fail.
  - `ruff check` on the three files: all checks passed.
  - No renders, no uploads, no emulator.
- **Decisions made inside the task:**
  - The rule lives in `heights.py` as a typed rule plus named constants, so the edge board's answer is a change to three numbers.
  - The rule's name in the validator stays `Rule.RAIL_DROP_LIMIT`. Renaming it touches tests and scripts outside this scope. It is now a slight misnomer.
  - `track_graph.RAIL_MAX_DROP` keeps the old limits, as s58-t21 advised: whether a marble rides a steep rail is unmeasured. So the search places nothing new.
  - The straight-rail budget still counts a rail's kind by its cell distance (D111). I left it, see For the record.
  - I didn't edit `scripts/probe_rail_limit.py`. It still holds its own copy of the rule. A test catches the two copies drifting apart until the probe imports this one.
- **For the record:**
  - `decisions.md`, when this merges: D123's last sentence becomes "Validator RAIL_DROP_LIMIT: a STRAIGHT rail whose port length fits no short, medium or long rail is an ERROR (heights.STRAIGHT_RAIL, s58-t47, s58-t58)". The old limits stay in the checker.
  - `plan.md` #39: the validator's length rule is on branch `s58-t58`, unmerged. Corpus flags drop from 14 to 2. No route or labelled run changes.
  - Still open from s58-t21, for D111: a STRAIGHT rail's kind is the band its length fits, not its cell distance. EC5F4HNDRB's rails are medium rails over 2 cells, and the budget counts them as short. It matters only for steep rails, which the search never places. Fixing it amends D111, so it is Colby's call.
  - The rule draws fractional drops up to about 5.2, 7.3 and 8.9 at 2, 3 and 4 cells. Only whole drops were played. The search makes none.
  - Stale text outside scope: `scripts/probe_corpus_rails.py`'s docstring says RAIL_DROP_LIMIT flags 8 corpus courses. `docs/refs/rail-specs.md` gives the drop limits as the rule.
- **Friction:** none. The worktree guard refused nothing. Scratch scripts ran from the scratchpad, each in its own call.
- **Next:**
  - **Companion change, needed before merge** (a task with `scripts/probe_rail_limit.py` and `tests/test_probe_rail_limit.py` in scope):
    - In `tests/test_probe_rail_limit.py`, `test_each_board_errs_only_where_the_height_rule_says` becomes `..._where_the_length_rule_says`, with `over = [t for t, _ in tests if not STRAIGHT_RAIL.draws(t.length, t.drop)]` (`from traxgen.heights import STRAIGHT_RAIL`).
    - In `scripts/probe_rail_limit.py`, its three length points become `traxgen.heights.LengthRule`s, called as `rule.draws(rail.cells, rail.drop)`, and `nearest_span` calls `LengthRule.nearest`.
  - Then play the edge board `9JFXHJKODZ`. If (2, 36) and (3, 29) are drawn, set `RAIL_CELL` 12.5, `RAIL_STRETCH` 1.01, `RAIL_COMPRESS` 0.63, and add 36 and 29 to the test's lists.
  - **Proposal:** merge after the companion change and the edge board. Yes.
