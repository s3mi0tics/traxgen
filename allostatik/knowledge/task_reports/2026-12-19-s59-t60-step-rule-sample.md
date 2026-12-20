# s59-t60 — a sample of the search courses the step-down rule changed, played: does the rule hold on generated courses? (boards and a plan, no checker change)

**Status:** DONE (on branch `s59-t60`; 36 courses uploaded, nothing played; the checker is unchanged)

**In one paragraph:** Every 97th course of the search went through main's checker and the checker from just before the step-down rule. The rule changed 737 of 47,984: 605 turned VALID and 132 turned INVALID, all UNMEASURED before. They fall into 32 shapes (the lower piece, its side to the pad open or closed, the pad's height), and 10 of those shapes were never played on a hand-built board. `scripts/probe_step_sample.py` picked 36 courses spread over every shape, uploaded them, and can judge each play against the rule. `scripts/night_plans/s59-step-sample.json` plays them in two rounds. Nothing is played yet.

## Open (written before the work)

- **Goal:** The step-down rule (s59-t45, merged 2026-12-19) was measured on 22 hand-built boards and changes 70,904 search courses: 56,036 to VALID, 14,868 to INVALID. The night's first four rounds played 32 candidates and none was one of them (measured). Build a probe that samples those courses evenly from the search, uploads about 24 newly VALID and 8 newly INVALID ones, and judges each played course: a newly VALID one is seen to finish, a newly INVALID one is refused with a pale play button. The checker does not change.
- **Scope:** `scripts/probe_step_sample.py`, `tests/test_probe_step_sample.py`, `scripts/night_plans/s59-step-sample.json`
- **Budget:** 90 minutes; no emulator, no adb; uploads only with `--upload`, 36 at most; single-process niced CPU (a night is running).
- **Done check:**
  1. *Step:* the sample is drawn by stride from the search (the same enumeration as the night's deliver rounds at their widest), keeping a course when main's checker and the checker before the rule (0cff52d) disagree; it covers the lower pieces and pad heights the search holds, with counts; `--upload` and `--judge` in the night's probe-round form; a plan with outcomes declared before any play.
  2. *True after:* each uploaded course has its sha256, its lower piece, pad height and side, and its declared reading; the judge reads the play button and the trail with the grader's own functions and says agree, disagree or cannot tell per course.
  3. *Miss cases:* a sample that is the first N found, all one shape; a newly VALID course whose goal is hidden counted as a failure of the rule; the old checker loaded from the wrong commit; a judge that trusts the burst alone.
  4. *Reads:* `traxgen/route_search.py`, `scripts/plan_unknowns.py` (the step boards, `--upload`, `--judge`), the comparison script in the scratchpad (`t51/compare_checkers.py`) for loading an older checker beside main's, `traxgen/trail.py` `read_run` and `label_run`.
  5. *Check:* affected tests pass with `-n 0`; `scripts.night --plan scripts/night_plans/s59-step-sample.json --dry-run` accepts the plan.
- **Outcomes declared before any live run:** declared in the plan before any play. Newly VALID: the play button is white and each trail is seen to end in a goal (verified), or the goal is hidden under a level (no reading: says nothing about the rule). Newly INVALID: the play button is pale and no marble moves. A newly VALID course with a pale button, or seen to miss, says the rule's closed-side half is wrong for that piece and height: the code and shape go to Colby. A newly INVALID course that plays and finishes says the open-side half is wrong there.

## Close

- **What happened:**
  - Wrote `--sample`: one walk of the search at deliver's widest depth, every 97th course read by main's checker and by `track_graph` as commit `0cff52d` holds it, loaded from git beside main's. A course whose status differs is kept. The pass took 286 s, niced, one process.
  - Before it walks, the sample holds the old checker to the 22 played step boards: each must read UNMEASURED there and as the app played it on main. It refuses to run if one does not.
  - Described each changed course with the checker's own step logic (`plan_unknowns.pad_steps`, which asks `_Walk._pad_step`): the lower piece, its side to the pad, the pad's height.
  - Chose 24 newly VALID and 12 newly INVALID courses. The shapes take turns, the commonest first, and a shape's picks are spaced evenly through its courses in walk order.
  - Uploaded the 36 and wrote the manifest and course files to `screenshots/step_sample/`.
  - Wrote `--judge valid` and `--judge invalid`: the play button, the trail, the burst and the label, read with the grader's functions as `deliver.judge` reads them, then agree, disagree or cannot tell per course, and totals.
  - Wrote the plan, two probe rounds, with the outcomes declared in it before any play.
  - The first sampling pass died with the session when the account's usage limit was reached. It had saved nothing, because the sample is written at the end. The second pass is the one reported.
- **What changed:**
  - `scripts/probe_step_sample.py` (new): `--sample`, `--changed`, `--upload`, `--judge`.
  - `tests/test_probe_step_sample.py` (new): 41 tests, none needing `screenshots/`.
  - `scripts/night_plans/s59-step-sample.json` (new): `step-sample-valid` (24 codes) and `step-sample-invalid` (12 codes), 36 plays, no uploads.
- **Evidence:**
  - `--sample`, every 97th of 4,654,469 courses, 47,984 read by both checkers. Before the rule: VALID 47,052, INVALID 188, UNMEASURED 744. Main: VALID 47,657, INVALID 320, UNMEASURED 7. Changed: 737, which is 605 newly VALID and 132 newly INVALID. Same status with another reason: 0. Not buildable from the set: 0.
  - The whole search's counts divided by 97 predict 731 changed, 578 VALID and 153 INVALID. The sample is within about two standard deviations of each, and its 7 still UNMEASURED fit tonight's whole-search count of 750.
  - All 737 are routes with one rail and no level, each with exactly one deciding pad step. The reader can see the goal of every one, so 0 candidates were skipped for a hidden goal.
  - Newly VALID, by shape (sampled, picked): GOAL_BASIN closed 2 up 77, 2. CURVE closed 5 up 67, 2. GOAL_BASIN closed 5 up 63, 2. GOAL_BASIN closed 7 up 57, 2. CURVE closed 2 up 52, 1. GOAL_RAIL closed 5 up 45, 1. GOAL_RAIL closed 2 up 39, 1. GOAL_BASIN closed 4 up 35, 1. SWITCH_LEFT closed 5 up 25, 1. CROSS closed 5 up 24, 1. SWITCH_RIGHT closed 5 up 24, 1. SWITCH_RIGHT closed 2 up 23, 1. SWITCH_LEFT closed 2 up 19, 1. CROSS closed 2 up 13, 1. GOAL_RAIL closed 4 up 11, 1. GOAL_RAIL closed 7 up 11, 1. CANNON closed 2 up 9, 1. CANNON closed 5 up 6, 1. THREEWAY closed 2 up 3, 1. THREEWAY closed 5 up 2, 1.
  - Newly INVALID, by shape (sampled, picked): CURVE open 5 up 31, 1. CURVE open 2 up 28, 1. THREEWAY open 5 up 17, 1. CROSS open 2 up 12, 1. CROSS open 5 up 10, 1. THREEWAY open 2 up 9, 1. GOAL_BASIN open 5 up 6, 1. SWITCH_LEFT open 2 up 5, 1. SWITCH_LEFT open 5 up 5, 1. GOAL_BASIN open 2 up 3, 1. SWITCH_RIGHT open 2 up 3, 1. SWITCH_RIGHT open 5 up 3, 1.
  - `--upload`: 36 rows, 36 codes, 24 declared valid and 12 invalid. Every course file matches its sha256 and main reads each as declared. A second publish from the same sample with an uploader that raises: the same 36 rows, no upload.
  - The judge over real plays, the 22 hand-built step boards on disk, each declared as the rule reads it: `valid: 13 agree, 0 disagree, 0 cannot tell, of 13` and `invalid: 9 agree, 0 disagree, 0 cannot tell, of 9`. The two right-switch runs with 4 sparkles agree by their trails. With every declaration flipped: `valid: 0 agree, 9 disagree` (each a pale button) and `invalid: 0 agree, 13 disagree` (each played and finished).
  - `--judge valid` and `--judge invalid` before any play: every line `no run -> CANNOT TELL`, exit 0.
  - `pytest tests/test_probe_step_sample.py -n 0`: `41 passed`. `ruff check` clean on both files. `scripts.affected_tests` names that one test file.
  - The old-checker control can fail: given main's own checker as the old one, it reports all 22 boards (a test holds this).
  - `uv run python -m scripts.night --plan scripts/night_plans/s59-step-sample.json --until 07:00 --dry-run`: `2 round(s) fit by estimate ... up to 0 of 750 uploads`, exit 0.
  - `task_check`: `s59-t60: in scope -- 4 files changed since open commit b0f81eb, all declared` (the three in scope and this report).
- **Decisions made inside the task:**
  - 12 newly INVALID courses, not 8: the sample holds 12 open-side shapes, and 8 would leave out four, two of them never played on a board. 24 and 12 make 36, the upload limit.
  - A course is changed when its status differs. A same status with another reason is counted and not kept; there were none.
  - The old checker is read from git by its full commit hash at run time, so no copy of it sits in the repo.
  - A newly INVALID course is grouped by its open step, a newly VALID one by its closed steps.
  - A course whose ending no play could read is picked only where its shape holds no other. "No play could read" is a tile under the toolbar, a layout the reader refuses, or a goal `read_run` marks hidden.
  - The judge agrees on a newly VALID course only when its label is verified, and disagrees only on a pale button with no play or a trail seen to miss on a run that played to its end. On a newly INVALID course it agrees only on a pale button with no play, and disagrees when the button is white and play started. Everything else is cannot tell. The burst is printed and never decides.
  - The judge works out from the course's own bytes whether its ending can be read, so a miss on a hidden goal is never a disagreement.
  - `--upload` saves the manifest after each upload and keeps every code the manifest already holds, so a rerun uploads nothing.
  - The rounds' declared outcomes live in the plan file only. The script holds the one-line reading per course.
- **For the record:**
  - The step-down rule over every 97th search course: 737 changed, 605 to VALID and 132 to INVALID, in 32 shapes. 36 of them are uploaded and not yet played. Boards and plan: `scripts/probe_step_sample.py`, `scripts/night_plans/s59-step-sample.json`.
  - 10 of the 32 shapes were never played on a hand-built board. Closed: a CANNON 2 and 5 up, a THREEWAY 2 and 5 up, a CROSS 5 up, a SWITCH_LEFT 5 up, a GOAL_RAIL 7 up. Open: a SWITCH_LEFT 2 and 5 up, a SWITCH_RIGHT 2 up. `s60-unknowns.md` says every shape in the sample is played. That holds for its every-997th sample (80 courses), not for the search.
  - The 36 codes. Valid: `NNYED8RR7Q YQSFNJONIJ JB56G4JXR6 3HZ5PGALGN BVCNXFLSAQ 4C2H72EQLR PJ3DLR5LS2 5YNXU4UOI9 F3HUL76UCF 5FV7CU9M4Y KKHZHGEI2X OF9MY2H3M3 5M7LVZZPOO DPS8SBMYN5 5KG2XJ7WX9 E5WXEP666D 4L43ODVJB8 V8O5A4X7EV C7EJZMZQVO 7JYKF7CBWR V6BRLQQYYJ HECG9JNTUL T935CBKSNV 88OEVMBZ97`. Invalid: `PNDV98O5I7 FEUOKUC8CP EOBV5LC9L8 DFSLMAX4OK CAWDCMAF2D BQ3UQ3ZHB8 K9ELPIWNHR RHU398QGP8 MOIAY6E52D K4J6Q3VABF PBNA56GS3H E2EM8FJWG4`.
  - `environment.md` tools line, for the close to write: `uv run python -m scripts.probe_step_sample --sample FILE` walks the search once, about 5 minutes; `--changed FILE` prints the shapes and the picks; `--changed FILE --upload` uploads them; `--judge valid` or `--judge invalid` reads the plays.
  - Named, not fixed:
    - The judge needs `screenshots/step_sample/manifest.json` and the course files beside it. They are on this Mac only, not in git. Without them a rerun of `--upload` would make 36 new codes and the plan would need them.
    - `--sample` and one test need commit `0cff52d` in the clone's history. A shallow clone fails both.
    - The judge reads the newest run under `screenshots/finish_frames/<code>` and prints its folder in brackets.
    - The sample scratch file (`changed.json`, 504 kB) is in the session scratchpad and will be cleared. `--sample` rebuilds it.
- **Friction:**
  - The brief gives the full pass as about 20 minutes. That is the cost of checking every course. With a stride the walk is the cost, 286 s.
  - The brief says compound shell commands are refused. Here `;`-joined commands and redirects ran, so I used them for logs and kept paths spelled out.
- **Next:** merge `s59-t60`, then play `scripts/night_plans/s59-step-sample.json` after tonight's night ends, from the main checkout, where the manifest is. Any DISAGREE line goes to Colby with its code and shape. The 10 shapes no board played are where a disagreement is most likely.
