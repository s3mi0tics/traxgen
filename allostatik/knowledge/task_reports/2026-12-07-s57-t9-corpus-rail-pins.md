# s57-t9 — the corpus rail pins after SkyTrax (follows s57-t4, STOPPED)

**Status:** DONE

**In one paragraph:** The larger corpus (700 courses) adds one course to #39: `PIY8D8HQN4`. Of the 60 courses s57-t4 made parseable, it is the only one with a flagged rail (1,191 STRAIGHT rails read in the 60). Its nine flagged rails join the far-past population that s55-t71 found: 16 to 29 small stackers past the limit, between root tiles on baseplates. The declared expectation was wrong. No flagged end is a 2024-2025 piece. The ends are double, triple and big curves, vertical cannons and a multi-junction, all TileKind 57-91. So no exclusion was justified, and none was added. One more of its rails is one past onto a SMALL_LAYER by the old reading, and the level raise (D128) clears it, the seventh such rail. Across all 15,793 rails the validator reads, still nothing sits 1 to 15 past. The three tests now pin the new sets and pass.

## Open (written before the work)

- **Goal:** Read the rails of `PIY8D8HQN4` and of every course that s57-t4 made parseable (60 v5 courses, 640 -> 700), decide what each newly flagged rail is under #39's categories, and update the three pinned corpus tests so the suite is green on the larger corpus.
- **Scope:** tests/test_validator.py, tests/test_probe_corpus_rails.py, scripts/probe_corpus_rails.py
- **Budget:** 2 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* the three tests s57-t4 names pass on the 700-course corpus; every rail newly flagged past its limit is listed in the report with its course, kind, drop, limit and a category (one past / far past / a height semantic the repo misreads / a new piece the height model does not know); #39's "five remain" claim is restated for 700 courses.
  3. *Miss cases:* a pin widened to whatever the corpus now says, with no reading of why each new rail is flagged; a new SkyTrax-era piece (slopes, ids 94+) counted as a past-the-limit rail when the height model simply does not know it; a test made to skip instead of pass.
  4. *Reads:* the corpus `raw/*.course`, s55-t39, t52, t61, t71 and t72 reports (#39's history), the three failing tests.
  5. *Check:* the full suite's summary line with zero failures, and the report's table of newly flagged rails.
- **Outcomes declared before any live run:** none, because there is no live run. Expected: `PIY8D8HQN4`'s flagged rails touch a 2024-2025 piece (a slope or similar) whose height the model does not know, so they are a model gap rather than real one-past rails.

## Close

- **What happened:**
  - Read every rail the validator flags over the 700 parsed courses. 14 are flagged: s55-t71's five, and nine in `PIY8D8HQN4`. No other new course flags anything.
  - `PIY8D8HQN4`: v5 (LIGHT_STONES_2023), generation 12 (ADVENT_2025). 37 layers (36 baseplates, 1 SMALL_LAYER), 256 rails (132 STRAIGHT), 3 pillars, no towers, no walls. It holds 3 ELECTRIC_CANNON (94) and 1 K_3_IN_1_SLOPE (96), but no flagged rail ends on them.
  - The newly flagged rails (length 2 has limit 5, length 3 has limit 7). Every end is a root tile on a baseplate, one tile per cell, and no other node in either cell fits the limit:

    | Rail | Length | Ends (kind, height) | Drop | Limit | Past | Category |
    |---|---|---|---|---|---|---|
    | 53 | 2 | DOUBLE_SMALL_CURVE 32, DOUBLE_SMALL_CURVE 10 | 22 | 5 | 17 | far past |
    | 73 | 3 | TRIPLE_SMALL_CURVE 75, DOUBLE_SMALL_CURVE 47 | 28 | 7 | 21 | far past |
    | 86 | 3 | DOUBLE_BIG_CURVE 74, DOUBLE_SMALL_CURVE 101 | 27 | 7 | 20 | far past |
    | 95 | 2 | DOUBLE_SMALL_CURVE 73, DOUBLE_BIG_CURVE 107 | 34 | 5 | 29 | far past |
    | 97 | 2 | DOUBLE_BIG_CURVE 107, DOUBLE_BIG_CURVE 129 | 22 | 5 | 17 | far past |
    | 108 | 3 | DOUBLE_SMALL_CURVE 0, DOUBLE_BIG_CURVE 28 | 28 | 7 | 21 | far past |
    | 123 | 2 | VERTICAL_CANNON_0 107 (port +21, so 128), VERTICAL_CANNON_240 107 | 21 | 5 | 16 | far past |
    | 146 | 2 | VERTICAL_CANNON_0 65 (port +21, so 86), MULTI_JUNCTION 65 | 21 | 5 | 16 | far past |
    | 161 | 2 | DOUBLE_BIG_CURVE 58, DOUBLE_SMALL_CURVE 36 | 22 | 5 | 17 | far past |

  - Cleared, not flagged: rail 129, 3 cells, a LIFT_SMALL at 13 with its raised port (27) onto a DOUBLE_BIG_CURVE on a SMALL_LAYER at layer_height 6.84 (19, or 20 with D128). 8 down by the old reading, one past; 7 with the raise, at the limit. Category: one past onto a level, the seventh D128 clears.
  - None is "a new piece the height model does not know". I checked the one reading that could hide one: the vertical cannon's top port (exit_y 7.83, +21). Of 49 STRAIGHT rail ends at that exit_y in the corpus, 47 are within the limit; the two past are rails 123 and 146 here. So the port reading holds, and these two sit with the rest.
  - The far-past population had 5 rails and is now 14. Its excesses are 16 (3), 17 (6), 20 (1), 21 (3), 29 (1). Rails 95 and 97 form a chain (73 to 107 to 129), both past, so in this course the gap is not one raised group, as s55-t71 guessed for the five.
  - Updated the pins. `probe_corpus_rails.py` gains `PIY_FAR` and `FAR_PAST = LAST + PIY_FAR`; `--last` now prints all fourteen. `LAST` keeps its s55-t71 meaning.
- **What changed:** `scripts/probe_corpus_rails.py`, `tests/test_probe_corpus_rails.py` (the expected sets, counts and one test renamed to match: `..._clears_the_seven_one_past_rails_...`, `test_corpus_the_far_past_rails_are_the_only_rails_past`), `tests/test_validator.py` (the expected set and docstring), this report.
- **Evidence:**
  - `s57-t9: in scope -- 4 files changed since open commit d285dc0, all declared`
  - The three tests, with the integration marker included: 3 passed.
  - Full suite: `1761 passed, 1 deselected in 538.30s (0:08:58)`, zero failures.
  - `ruff check` on the three files: all checks passed.
  - `uv run python -m scripts.probe_corpus_rails`: `700 courses parsed, 12064 STRAIGHT rails read, 20 past the limit in 9 courses`. With `--last`: `15793 STRAIGHT rails read the validator's way; past the limit, by whole small stackers past it: {16: 3, 17: 6, 20: 1, 21: 3, 29: 1}`.
- **Decisions made inside the task:**
  - No exclusion of courses with TileKind 94+. No flagged end is such a piece, so an exclusion would hide nine real readings to keep an old number.
  - Pin the new rails by name in the probe (`PIY_FAR`), not by widening a count, so a tenth rail fails the test.
  - Keep `LAST` as s55-t71's five and add `FAR_PAST`, so the history stays readable.
  - No change to `validator.py` or `heights.py`: the reading is the same; the corpus grew.
- **For the record:**
  - `plan.md` #39, restated for 700 courses: after the level raise, the validator flags 14 STRAIGHT rails in 5 courses of 15,793 read. All 14 are 16 to 29 past the limit, between root tiles on baseplates (one ANR3TFLSJG end on towers). Nothing sits 1 to 15 past. Nine are in `PIY8D8HQN4`, read since s57-t4. The one-past-onto-a-level rails are seven, all cleared by D128 (`PIY8D8HQN4` rail 129 is the seventh).
  - D128's evidence gains one rail: the raise clears a seventh corpus rail and still flags nothing new (`level+1` score: flagged 13, cleared 7, new 0; the k window is still exactly 1, now set by 7 and 49 rails).
  - The s57-t9 open's expectation (the flags come from 2024-2025 pieces) was refuted: they come from curves, vertical cannons and a multi-junction.
- **Friction:** none.
- **Next:** #39's far-past population is now 14 rails. The cheap test s55-t72 named still settles it: rebuild EC5F4HNDRB without rails 5 and 14 and diff the before frames. `PIY8D8HQN4` is a second candidate with nine rails.
