# s59-t43 — the step rule, merge-ready on a branch for Colby's yes

**Status:** DONE

**In one paragraph:** Branch `s59-t43` is main plus s59-t38's step rule, ready to fast-forward main on Colby's yes. The merge kept both sides: s59-t42's reach boards and pad-step report, and s59-t38's rule, its tests and its audit line. All 14 step test boards and their 13 controls read through the checker as the app played them, and each test's expected reading comes from its play. The tower census what-if now stops at `heights 32 and 8`, because the rule reads the old stop, a pad 33 up beside a basin's closed side, as no connection. The counts on the merged branch match s59-t38's. Of the 80 sampled courses the rule reads, 66 now have a shape a board played; 14 in 8 shapes do not, and the doc lists them.

## Open (written before the work)

- **Goal:** Make branch `s59-t43` = main plus `s59-t38`'s step rule, ready to fast-forward on Colby's yes: resolve the conflict with s59-t42's `plan_unknowns` changes (both rewrote `test_search_tally_checks_every_stride_th_course_only`), re-pin `tests/test_tower_census.py`'s what-if test to the walk's new stop (`heights 32 and 8`, as s59-t38 found), set the 16 generalization cases' expected reads from today's plays (night 20261218-143110: 5 closed finished, 3 open refused, controls finished; plus s59-t32's boards), and re-run the audits on the merged result.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`, `tests/test_tower_census.py`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 90 minutes; no renders, no uploads; tests with `-n 1`.
- **Done check:**
  1. *Step:* merge `s59-t38` into this branch; resolve; re-pin; set the cases' reads; run every affected test, `plan_unknowns` (sample), `audit_checker_corpus` and `--generated`.
  2. *True after:* the full affected list passes; every one of the 14 step test boards (6 from s59-t32, 8 from s59-t42) and their controls read through the checker as the app played them; the sample, app-saved and generated counts match s59-t38's (or every difference is explained); s60-unknowns.md says the rule is measured on 14 boards and lists what remains unmeasured (the 14 sampled courses whose shapes no board played).
  3. *Miss cases:* a conflict resolved by dropping either side's test; a case read set from the rule instead of the play; counts carried from s59-t38 instead of re-run.
  4. *Reads:* s59-t38's and s59-t42's reports; `screenshots/night/20261218-131709/round_01_judge.txt`, `round_02_judge.txt`, `screenshots/night/20261218-143110/round_01_judge.txt`, `round_02_judge.txt`, `screenshots/night/20261218-120339/round_04_judge.txt`.
  5. *Check:* affected tests pass with `-n 1`; the three audits' counts quoted.

## Close

- **What happened:**
  - Merged `s59-t38` (68c776a) into this branch. Three files conflicted: `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py` and `allostatik/knowledge/docs/s60-unknowns.md`. Each conflict kept both sides. No test was dropped.
  - The merge broke s59-t42's pad-step reader without a conflict. It skipped a port when `_unmeasured_step` answered None, and the rule makes that answer None for a closed side, so closed steps would have vanished. It now asks the rule's own `_Walk._pad_step`. And the sample's tally counted pad steps only in UNMEASURED courses, of which the rule leaves none, so it now counts them in every sampled course.
  - Re-pinned `tests/test_tower_census.py`'s what-if test to `heights 32 and 8`, with a docstring that says why. Checked in scratch first: the merged what-if stops at 32 and 8; with `_pad_step` lifted it stops at 33 and 3, as before; the one pad step it reads there is a pad 33 up beside a GOAL_BASIN at 3, side closed.
  - Set the 8 reach tests' `Case.reads` from night 20261218-143110 (5 closed finished: VALID; 3 open refused: INVALID). A scratch script (`t43-reads-vs-play.py` in the session scratchpad) parsed the five judge files and compared each of the 27 step-board courses' play, expected reading and checker reading: 14 tests, 13 controls, 0 disagreements.
  - Ran the affected tests, `plan_unknowns`, `audit_checker_corpus` and `audit_checker_corpus --generated` on the merged tree. For a before, ran main (7310076, exported to scratch, `__file__` checked) through `plan_unknowns` and the plain audit.
  - Updated the doc: the step rule section now lists the 14 boards and the 14 sampled courses no board played, by shape; the reach section has the night's judge lines.
- **What changed:** the merge brings s59-t38's `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py` and its report, unchanged. Resolved and changed here: `scripts/plan_unknowns.py` (docstring, the side-by-side plan, `curve_open`'s read with `open_beside`, the 8 reach reads, `pad_steps` through `_pad_step`, the tally's pad steps over every verdict, the report's header); `tests/test_plan_unknowns.py` (imports, the tally test with both sides' assertions plus pad steps in an INVALID course, the every-port test now refused at launch, the report header); `tests/test_tower_census.py` (the pin); `allostatik/knowledge/docs/s60-unknowns.md`.
- **Evidence:**
  - `s59-t43: in scope -- 9 files changed since open commit 7310076, all declared`
  - Affected tests (`scripts.affected_tests --base 7310076`: 78 files), `-n 1`: `2190 passed in 613.80s`.
  - Reads against plays: `14 tests, 13 controls, 0 disagreements`.
  - Mutants of this task's two `plan_unknowns` changes, each run on `tests/test_plan_unknowns.py` and reverted: `pad_steps` keyed on `_unmeasured_step` again, 3 fail (`test_pad_steps_read_each_step_test...`, `..._every_port...`, `test_each_shape_is_held_by_one_test...`); pad steps counted only in UNMEASURED courses, 1 fails (`test_search_tally...`: `assert Counter() == Counter({Shap..., rise=2): 1})`).
  - Tower census pin: on the merged tree the what-if stops at `heights 32 and 8`; with `_pad_step` patched to None, at `heights 33 and 3`, the old pin.
  - `plan_unknowns`, merged: `every 997th checked: 4668; {'VALID': 4635, 'INVALID': 33}`, the same as s59-t38's after (4,635 / 33 / 0). Main: `{'VALID': 4574, 'INVALID': 14, 'UNMEASURED': 80}`. All 34 board courses `pinned: True` and `ready`.
  - Pad steps, merged: `80 courses hold one; by shape (80 in all)`; main's table, read from its 80 UNMEASURED courses, holds the same 21 shapes with the same counts (`diff` empty). 66 courses have a played shape; 14 have none: GOAL_BASIN closed 7 up 3, SWITCH_LEFT closed 2 up 3, GOAL_BASIN closed 4 up 2, SWITCH_RIGHT open 5 up 2, CROSS closed 2 up 1, CROSS open 2 up 1, THREEWAY open 5 up 1, GOAL_RAIL closed 4 up 1.
  - `audit_checker_corpus` (app-saved): `app-saved: s59-t38's rule fires on none`; `diff` against main's output: that line only.
  - `audit_checker_corpus --generated` (about 25 min): `search: s59-t38's rule fires on 70904, changes 70904: UNMEASURED -> INVALID 14868; UNMEASURED -> VALID 56036`, the same as s59-t38's. `labelled: 291 courses`, no s59-t38 line: the rule fires on none. s59-t38 counted 252 labelled runs; the 39 more are, by inference (not checked run by run), runs written to disk since, and the rule fires on none of the 291. `0 changed from 'before s58-t16' to 'as is'`.
- **Decisions made inside the task:**
  - `pad_steps` reads the rule's `_pad_step` instead of its own copy of the conditions: on the merged branch the rule is the checker's, and the report should show what it reads.
  - The sample's pad-step tally counts every checked course, whatever its verdict. Counting UNMEASURED courses only would print nothing once the rule is in.
  - The every-port test keeps its course and its intent; it now asserts the launch refusal on the open CURVE and both steps read.
  - The tally test keeps s59-t38's course list and adds s59-t42's pad assertions on it: one pad step, in step2, which reads INVALID.
  - The plan's text names all five step boards and what is left, including the unplayed shapes.
  - The merge is its own commit (65fbe1a), so the resolution can be read apart from the doc and this report.
- **For the record:**
  - `decisions.md`, on Colby's yes to merge: the step rule (s59-t38's wording) is measured on 14 boards, played 2026-12-18 once each: refused `UZZS7P4JUP`, `G8N55XYU7J`, `UNFJB7TCKU`, `A4Y7IGZ9TA`, `Z63IVUZ72I`, `CCAUOMFJ2F`; finished `FAMAHTUWHZ`, `JEQ3HSZ7WB`, `MEQGF78C5P`, `W7TBQ9GM7M`, `XI2C68LFDJ`, `6DYRBP6KTV`, `UI3EYKFXGP`, `PNY899VFEK`; every control finished. Generalized to every lower piece and height.
  - `plan.md` item 2: the pad step is measured; what it reaches unplayed in the sample is 14 of 80 courses in 8 shapes (the doc's table). Left as before: any other piece above its neighbour, and a pad below one.
  - The two switch tests finished by trail with 4 sparkles each, under the burst's 6: another case where the trail, not the burst, decides (D117).
- **Friction:**
  - The done check says "the 16 generalization cases' expected reads"; only the 8 tests carry `reads`, the 8 controls read VALID by having no refusal. The task set the 8 and checked all 16.
  - s59-t42's report flagged the `test_search_tally...` conflict but not the silent break: `pad_steps` keyed on `_unmeasured_step`, which s59-t38 changes, and git merged that without a conflict. s59-t42's own tests catch it once merged (the mutants below).
- **Next:** Colby's yes to fast-forward main to `s59-t43`. Then, if he wants the rest measured, boards for the 8 unplayed shapes, commonest first: a closed basin 7 up and a closed left switch 2 up (3 courses each).
