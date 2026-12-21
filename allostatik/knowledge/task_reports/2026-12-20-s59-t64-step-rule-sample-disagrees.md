# s59-t64 — the step-down rule against its played sample: why 12 of 12 'refused' courses played, and 2 of 24 'valid' ones missed (analysis and a corrected rule on a branch, for Colby)

**Status:** DONE (on branch `s59-t64`, for Colby's call; nothing merged or pushed)

**In one paragraph:** The step rule on main says an open side below a raised launch pad makes the app refuse the layout. That is wrong: the app played all 12 such sample courses. The 9 boards the rule came from were refused for another reason. On each, the lower piece was the only thing beside the pad, so the pad had no way out, and a pad with no way out loads no marble at any height. The corrected rule, on this branch, is smaller than the first: a pad sends no marble down to the piece beside it, whichever way that piece's side faces. It reads 96 of 99 played courses as played. The 3 it does not are sample courses whose trail was read ending outside a goal while the app's finish burst fired; in each the raised pad is drawn over the goal or over the trail. Over the search, 14,868 courses move from invalid to valid and nothing moves any other way. The first rule's mistake was the cautious kind. Whether to merge is Colby's call.

## Open (written before the work)

- **Goal:** The step-down rule (s59-t45, on main) says a lower piece whose open side faces a raised launch pad makes the app refuse the layout. 8 hand-built boards were refused, as the rule says. On 2026-12-20 a stride sample of the search played (night 20261220-023305): all 12 courses the rule newly calls INVALID were played by the app (11 finished, 1 missed), and of the 24 it newly calls VALID, 22 were seen to finish and 2 were seen to miss, both with the pad 7 up. Find what separates a refused board from a played sample course, and what the two misses share. Then build, on branch `s59-t64` only, the smallest change to the rule that reads all 22 boards and all 36 sample courses as the app played them, and count what it changes over the search. It merges only on Colby's yes.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `tests/test_probe_step_sample.py`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 3 hours; saved frames and course bytes only; no emulator, no adb, no uploads; single-process niced CPU (a night is running).
- **Done check:**
  1. *Step:* a side-by-side of one refused board and one played sample course of the same lower piece and height: every tile, rail, height and the pad's ports, and the one difference that the app's answer follows; the same for the two misses at 7 up against the sample courses at 7 up that finished; the corrected rule on the branch with tests on the 22 boards' and 36 sample courses' own bytes; the search re-counted old rule against new.
  2. *True after:* the note says in plain words what the first rule got wrong and what the corrected rule is; the branch's checker reads all 58 played courses as the app played them, or says which it cannot and why; the count of search courses whose verdict moves is given by verdict; nothing is merged.
  3. *Miss cases:* a rule fitted to the 58 with a condition no measurement supports; calling the two misses a rail-limit problem without checking the rail's fall and length against `RAIL_MAX_DROP` and the frames; the sample courses' bytes rebuilt from the search instead of read from the uploaded files; a difference claimed without both courses' tiles printed.
  4. *Reads:* `screenshots/night/20261220-023305/round_0*_judge.txt`; `screenshots/step_sample/manifest.json` and its course files; `scripts/plan_unknowns.py` (the 22 step boards, `Case.reads`); `screenshots/finish_frames/<code>/` for each played code; `traxgen/track_graph.py`'s step logic; s59-t38's and s59-t60's reports; `allostatik/knowledge/docs/s60-unknowns.md`, the step rule section.
  5. *Check:* affected tests pass (`-n 2` niced); the 58-course table printed by a command the note names; the search count's command and totals quoted.

## Close

- **What happened:**
  - Printed every tile, rail, plate and pad port of the 22 step board tests and the 36 sample courses, the sample from the uploaded files (each sha256 checked against the manifest). One column separates the refused boards from the played courses: how many ways out the pad has besides the step. It is 0 on all 9 refused boards and 1 on all 49 others.
  - Looked at `before.png` and the last frames. `UNFJB7TCKU` (refused) is a pad, a CURVE below it and a basin, nothing else. `FEUOKUC8CP` (played) has a CURVE at the pad's height beside another port, and the marble leaves that way. In all 12 open sample courses the last frame shows one trail, none from the pad into the lower piece.
  - `PNDV98O5I7`: the marble did not step down. It went round by the pad's other port and the rail into the basin. The burst fired (30 sparkles) and the last frame shows a trail ending in the basin. The pad, 5 up, is drawn over the lower CURVE and hides part of the trail; the reader put the end 97 px from the basin.
  - `PJ3DLR5LS2` and `7JYKF7CBWR`: each rail is 3 cells falling 7, its length's limit and not past it, the same rail as `5YNXU4UOI9` and `K28BJ44OCN`, which were read into their goals. In both, the goal stands one cell east of the pad, and the pad, 7 up, is drawn 21 px and 24 px from the goal's place: it covers it. The burst fired on both (24 and 20 sparkles). The trail reader checks for a hidden goal only on courses with a drop piece, so it read these goals as in view.
  - Changed the rule in `track_graph._Walk`: deleted the launch refusal, and read a step below a pad as no connection for an open side as for a closed one. `_pad_step` keeps its answer, so `audit_checker_corpus`'s lift of the rule still works.
  - Counted main's checker (7772e2f) against the branch's over all 4,654,469 search courses, the record's 20 finishes and the 488 labelled runs on disk.
  - Added `plan_unknowns --played`: one row per played course against the checker, 99 rows.
  - The session was cut off by a usage limit while the full count ran in the background. The count finished on its own. The work resumed from the diff on disk.
- **What changed:**
  - `traxgen/track_graph.py`: the corrected rule (19 lines in, 26 out), the constant `PAD_ABOVE_OPEN_SIDE` gone.
  - `tests/test_track_graph.py`: all 43 step board courses on their played bytes; the 36 sample courses on their uploaded bytes (skipped where the files are not on the machine); each lower piece and side below a pad 2 and 5 up, with and without another way out; the control at one height; other steps still unmeasured.
  - `scripts/plan_unknowns.py`: `--played` (`PlayedRow`, `board_rows`, `sample_rows`, `record_rows`, `played_table`), `launched` and `pad_routes`, and the step plan's text.
  - `tests/test_plan_unknowns.py`: four tests for the table; one reason string.
  - `tests/test_probe_step_sample.py`: the saved open-side row now reads VALID; a hand-turned row stands in for a course the rule turns INVALID.
  - `allostatik/knowledge/docs/s60-unknowns.md`: the new section, a correction note on the s59-t38 section, and the "measured on 22 boards" sentence rewritten.
- **Evidence:**
  - `s59-t64: in scope -- 7 files changed since open commit 6e3a344, all declared` (the six in scope and this report).
  - `uv run python -m scripts.plan_unknowns --played` (85 s): `99 courses: 96 as played, 3 not, 0 with no reading; not as played: PJ3DLR5LS2; not as played: 7JYKF7CBWR; not as played: PNDV98O5I7` and `58 hold a pad step; by the pad's other ways out and the checker's reading: 0, INVALID: 9; 1, VALID: 49`. The 99 are 22 board tests, 21 controls, 36 sample courses and 20 record finishes.
  - The night's judge, holding main's rule to its declared readings: `valid: 22 agree, 2 disagree, 0 cannot tell, of 24` and `invalid: 0 agree, 12 disagree, 0 cannot tell, of 12`.
  - The search, one pass, 1,238 s, scratch script `count_moves.py` (session scratchpad): the branch read all 4,654,469; main read the 70,904 with a pad step and every 97th of the rest (47,253, 0 changed). Moved: 14,868, all INVALID to VALID: CURVE 7,024, CROSS 2,940, THREEWAY 2,548, GOAL_BASIN 856, SWITCH_LEFT 760, SWITCH_RIGHT 740. The 56,036 closed-side courses read VALID on both. Branch totals: VALID 4,636,525, INVALID 17,194, UNMEASURED 750. Its controls ran first and passed: both checkers on the 58 played pad-step courses.
  - The 70,904 and the 56,036 and 14,868 split match s59-t38's count of the same search.
  - `uv run python -m scripts.audit_checker_corpus --generated` on the branch, the lasting command: `search: s59-t38's rule fires on 70904, changes 70904: UNMEASURED -> VALID 70904`, `labelled: 488 courses`, and no rule line for the labelled runs (it fires on none). On main, s59-t38 recorded `UNMEASURED -> INVALID 14868; UNMEASURED -> VALID 56036` from the same command.
  - The open shapes in the whole search are 12 (six lower pieces, pad 2 and 5 up); the sample played one course of each. In every 97th search course (47,984), the 132 with an open side all have the pad's marble leaving into a piece at the pad's height, as in the 12 played; none leaves by a rail from the pad. Of the 605 with a closed side, 470 leave by a piece and 135 by a rail.
  - `MEASURED_FINISHES`: 17 finished read VALID and 3 missed read INVALID, on main and on the branch. Labelled runs on disk: 488, none holds a pad step, 0 read differently on the branch.
  - Mutants of the branch's rule, each killed by the three touched test files: the launch refusal restored (main's behaviour), 44 tests fail; an open side read as a join, 48; an open side read as unmeasured, 53; the pad rule lifted, 74.
  - Affected tests (`scripts.affected_tests --base 6e3a344`, 82 files, `-n 2`, niced): `2589 passed in 310.59s`. The three touched test files alone, `-n 0`: `386 passed`, none skipped: the sample's uploaded files are on this Mac.
  - `ruff check` on the five touched Python files: `All checks passed!`
- **Decisions made inside the task:**
  - The corrected rule removes a condition and adds none. A refused board reads INVALID by the rule that already covered a pad with no connection.
  - `_pad_step` still answers open or closed, though the walk reads both alike: `scripts/audit_checker_corpus.py` (outside the scope) lifts the rule through it, and the reports group steps by it.
  - The three courses the trail read as misses stay VALID in the checker. The checker judges the course, not what the camera can see; a hidden goal is the reader's to mark.
  - The table calls a sample course finished or missed by its trail, as the judge does, so the three show as disagreements and are not explained away in the table.
  - The table command went into `scripts/plan_unknowns.py`, the one script in scope, because the done check asks for a command the note can name.
  - `tests/test_probe_step_sample.py` keeps testing the probe with a course the checker truly reads INVALID, made by hand, since the search builds none under the corrected rule.
  - The full count ran main's checker only where the two can differ, plus a 1-in-97 control, to keep to one process.
- **For the record:**
  - `decisions.md`, on Colby's yes: a launch pad above the piece beside its port, joined by no rail, loads no marble there, open side or closed. It replaces the open half of the s59-t45 rule ("the app refuses the layout"). Evidence: 12 search courses with an open side, each played once on 2026-12-20, all played by the app (`screenshots/step_sample`, night `20261220-023305`); 13 boards and 24 search courses with a closed side. The 9 refused boards were pads with no other way out.
  - `plan.md` item 2, on Colby's yes: of the 4,654,469 search courses, 14,868 move from INVALID to VALID; branch totals VALID 4,636,525, INVALID 17,194, UNMEASURED 750.
  - A defect in the trail reader, for its own task: `trail.layout_and_hidden` asks whether a goal is hidden only on courses with a drop piece. A goal one cell east of a pad 7 up is covered by the pad and read as in view, and a pad 5 up can hide part of a trail. Seen on `PJ3DLR5LS2`, `7JYKF7CBWR` and `PNDV98O5I7`. About 5,800 valid search courses have a goal under 31 px from a higher piece's place (60 of every 97th; the cut is a guess). It errs the cautious way: deliver labels the finish rejected.
  - Three boards that would settle those three readings, checked and not uploaded: each course turned half round, in `s60-unknowns.md` under *The boards that would settle it*.
  - Candidate observation: a test board whose one unknown is also the pad's only connection cannot tell "the app refuses this" from "no marble loads". The open step boards' controls changed a height. A control that gave the pad a second way out would have caught it.
  - The brief counted the step boards as 8 refused and 14 finished. They are 9 and 13.
  - Named, not fixed (outside the scope):
    - `scripts/probe_step_sample.py`'s docstring and its declared reading for an INVALID pick state the first rule. Under the corrected rule its `--sample` finds no newly INVALID course in the search.
    - `scripts/night_plans/s59-step-sample.json` and the step boards' `declared` texts state what the first rule predicted. They are records of what was declared before the plays.
    - Six labelled runs read VALID by both checkers and labelled a miss, none with a pad step: `E6YBPSFZ9B` (known, s58-t6), `T4345FD3PA`, and four from the night of 2026-12-20 (`K2VFHAFPEO`, `3OF3VHZCM5`, `MH33G5AEOQ`, `UYKOZ983K9`).
    - `traxgen/trail.py`'s `label_run` docstring says the app "refuses the layout" on s59's step-down boards. It refused a pad with no way out.
- **Colby's choice:**
  1. Merge the corrected rule (branch `s59-t64`). 14,868 more search courses read VALID and deliver may hand them out (measured count). It rests on 12 plays, one per open shape in the search, each played once, all played by the app (measured), 11 with the trail read into the goal (measured) and one finished by its burst with the trail part hidden (inferred). The risk: a shape that misbehaves in a way one play did not show.
  2. Keep main's rule. It is wrong on 12 of 12 played courses (measured), in the safe direction: it withholds those 14,868 courses, 0.3% of the search, and prints a false reason for them. Nothing it calls VALID was seen to miss in clear view (measured: 22 of 24 seen to finish; the other 2 inferred finished).
  3. Revert the step rule to before s59-t45. All 70,904 pad-step courses read UNMEASURED again (measured count), the 56,036 with a closed side too, which 37 plays support. Nothing found here argues for it.
  - My pick is 1 (a judgement, not a measurement). The pad-7-up pair does not bear on the choice: main and the branch both read those two VALID.
- **Could not verify:**
  - That `PJ3DLR5LS2`, `7JYKF7CBWR` and `PNDV98O5I7` finished. The trail reader says they missed. The burst says finished, and the frames show the pad drawn over the goal or the trail. No trail was read into those goals. The three turned boards would settle it; they are checked offline and not uploaded.
  - Anything a second play would show. Every board and sample course was played once.
  - The "by eye" readings are mine, from cropped frames, not a reading of the harness.
  - The closed shapes of the whole search. The every-97th sample holds 20, each played; the full pass counted open shapes only.
  - Main's totals over the whole search are derived, not counted: main read the 70,904 pad-step courses and a 1-in-97 control of the rest.
  - The 31 px cut for a goal hidden behind a raised piece is a guess between 24 px (lost) and 52 px (read).
- **Friction:**
  - The brief's third question assumed the pad-7-up misses were about the rail. The frames answered it faster than the rail arithmetic did.
  - The scope has no home for a counting script, so the count's script lives in the scratchpad and the note points at `audit_checker_corpus --generated` for a rerun.
- **Next:** Colby's call on the merge. Then a task for the trail reader's hidden goal behind a raised pad, which uploads and plays the three turned boards as its first step.
