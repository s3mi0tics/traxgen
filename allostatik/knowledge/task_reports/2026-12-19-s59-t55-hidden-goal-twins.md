# s59-t55 — can a hidden-goal course be verified through a turned twin the camera can see? (a study and boards, no grader change)

**Status:** DONE (on branch `s59-t55`; 37 twins uploaded, nothing played; the proposal in the note is Colby's to decide)

**In one paragraph:** Every goal-hidden course on disk (25 of 25) and every one in a sample of the search's level routes (1,883 of 1,883) has a twin whose goal the trail reader can see. A twin is the same course turned on the board by a multiple of 60 degrees and slid to where it fits. Turns of 120, 180 and 240 degrees always worked, and a slide alone never did. Whether the app plays a twin as it plays the original is not known. `scripts/probe_twins.py` holds 37 pairs in four boards, their twins are uploaded, and `scripts/night_plans/s59-twins.json` plays known courses beside their twins before any bucket twin. The grader and the checker are unchanged.

## Open (written before the work)

- **Goal:** Follow Colby's two ideas for the goal-hidden bucket (call 5: 'verify those courses by moving the course where we can see it'; 2026-12-19: 'multiple layered runs to verify'). Offline: for the bucket courses on disk and a sample of deliver's `--levels` search, count how many goal-hidden courses have a twin (the same course turned on the board, the checker reading the same route) whose goal the trail reader can see. Build the boards that measure whether a turn changes what the app plays: visible, verified courses beside their turned twins, and the bucket courses' visible twins. Nothing in the grader changes; the result is a proposal for Colby.
- **Scope:** `scripts/probe_twins.py`, `tests/test_probe_twins.py`, `allostatik/knowledge/docs/s59-hidden-goal-twins.md`, `scripts/night_plans/s59-twins.json`
- **Budget:** 3 hours; no emulator, no adb; uploads only with `--upload` once the boards are fixed; single-process and niced CPU work once a night is running.
- **Done check:**
  1. *Step:* a function that turns a course on the standard square (which turns keep it on the plates is measured, not assumed) and proves the twin is the same course to the checker (same verdict, same route up to the turn); counts over the bucket courses and a search sample; `probe_twins` builds boards with `--upload` and reads them with `--judge`, in the night's probe-round form; a night plan with declared outcomes.
  2. *True after:* the note says, with counts, how many hidden-goal courses a turn makes visible, and which do not; the boards and their declared outcomes exist before any play; the reader and grader are unchanged.
  3. *Miss cases:* a twin that is a different course (a piece or rail not turned, a height lost); 'visible' judged by anything but the reader's own `goals_under_level`/`goal_hidden`; controls missing, so a twin that fails cannot be told from a turn that changes the physics; a count taken from stored labels.
  4. *Reads:* `traxgen/trail.py` (`goals_under_level`, `read_run`, `label_run`); s59-t3's and s59-t30's reports; `scripts/label_corrections.py`; the bucket runs under `screenshots/`; `scripts/plan_unknowns.py` and `scripts/night_plans/` for the probe-round form.
  5. *Check:* affected tests pass with `-n 1`; the note's counts are printed by a command it names; `scripts.night --plan scripts/night_plans/s59-twins.json --dry-run` accepts the plan.
- **Outcomes declared before any live run:** declared in the night plan by the task before any play: each control pair (a visible verified course and its turned twin) finishes both ways; a twin that does not finish where its original did says a turn changes what the app plays, and twins cannot verify anything.

## Close

- **What happened:**
  - Wrote the turn (`turn_course`): every tile to its turned cell and addressed again on the plate that owns it, every rotation and rail side turned, the level moved as one piece with its pillars, heights kept.
  - Proved a twin is the same course two ways. `same_course` holds the checker to the same status, decided at the same doorway, with every piece rule asked the same questions and giving the same answers, turned. And `turn_course` on a built course equals what `route_search.course_of` builds from the turned route (flat, rails, levels, 40 or more comparisons in one test).
  - First reading of "legal turns", which was wrong: only a turn that lays the whole board on itself. That leaves one turn, the half turn about the board's middle, and it gave 24 of 25 on disk and 79% in the search, the rest lost under the toolbar. A test that expected a 60-degree turn to be refused showed the mistake: the plates stay put, so a course needs only its own cells to land on legal cells. `moves` now tries every angle and every slide per course.
  - Counted with the reader's own test (`trail.layout_and_hidden`, `trail.goals_under_level`), never a stored label. A test holds `hidden_goals` to `read_run`'s `goal_hidden` flag for the original and the twin of each of the 37 pairs.
  - A mirror is no move: by the checker's tables the set has no mirror image of a CURVE or a CATCH, and a switch's mirror image is the other switch (`chiral_kinds`). Skipped.
  - Built four boards of pairs, uploaded the 37 twins, pinned their codes, and wrote the night plan from the boards (`night_plan`), with outcomes declared in the plan before any play.
  - Wrote the note for Colby, `allostatik/knowledge/docs/s59-hidden-goal-twins.md`.
- **What changed:**
  - `scripts/probe_twins.py` (new): the turn, the two proofs' checker half, the counts, the lower-layer count, the pairs and boards, `--upload`, `--judge`.
  - `tests/test_probe_twins.py` (new): 150 tests, none needing `screenshots/`.
  - `scripts/night_plans/s59-twins.json` (new): four probe rounds, 46 plays, no uploads.
  - `allostatik/knowledge/docs/s59-hidden-goal-twins.md` (new).
- **Evidence:**
  - `uv run python -m scripts.probe_twins`, on disk at about 22:15 on 2026-12-19 with a night adding runs: 306 courses with a judged run, the reader reads 304, goal hidden on 25 (7 under a level's plate, 18 under the raised route), 22 of them VALID by the rules. A visible twin at some angle: 25 of 25. By angle: 0 at 0 degrees, 13 at 60, 25 at 120, 25 at 180, 25 at 240, 17 at 300.
  - `uv run python -m scripts.probe_twins --search 7`: 73,896 level routes walked at deliver's depth, 10,557 checked, all VALID. Goal hidden on 1,883 (928 under a level's plate, 955 under the raised route). A visible twin at some angle: 1,883 of 1,883. By angle: 0 at 0 degrees, 1,108 at 60, 1,883 at 120, 180 and 240 each, 1,060 at 300.
  - The lower layer alone is a VALID course in view for 25 of 25 on disk and 1,883 of 1,883 in the sample. The 25 include the 3 height boards known to miss, so this check passes known misses.
  - `pytest tests/test_probe_twins.py -n 1`: `150 passed`. `ruff check` clean on both files. `scripts.affected_tests --base 56fe320` names that one test file.
  - A broken turn fails: with rail sides left unturned in `turn_course`, `34 failed, 116 passed`, the builder comparison and the rail pairs among them. Restored from a byte-for-byte backup, `150 passed` again.
  - `uv run python -m scripts.probe_twins --boards`: 37 of 37 twins build to their pinned sha256, legal and in view, each with a code.
  - `uv run python -m scripts.night --plan scripts/night_plans/s59-twins.json --until 23:59 --dry-run`: `4 round(s) fit by estimate ... up to 0 of 750 uploads`.
  - `task_check`: `s59-t55: in scope -- 5 files changed since open commit 56fe320, all declared`.
- **Decisions made inside the task:**
  - A twin is any turn and slide that lands every cell the course touches (tiles, pillars, the level's plate, cells under rails) on a cell the search itself builds on. That is the search's own placement rule, so a twin never sits where no played course has.
  - Every twin of a hidden course on the boards is the 120-degree one: the level keeps its three corners and the pad keeps its port directions, so it changes least.
  - The controls replay each original in the same round as its twin, so a bad boot voids a pair and does not read as a difference.
  - The level controls get two twins each, 120 and 180 degrees, because 180 puts the level on corners no run has played.
  - deliver's planted level miss `9SJW2ZA42P` is a control with a twin at 240 degrees, so the controls hold a miss as well as finishes. `NEJM79WSO7` is not used: the reader calls it cannot tell, not missed.
  - The originals' bytes are pinned in the script (zlib, base85), so the twins build and the tests run from any checkout.
  - The 13 hidden-goal height boards are on a board of their own: they are the only hidden-goal courses whose endings are known (10 finishes, 3 misses).
  - The lower layer alone is counted and not built.
- **For the record:**
  - `plan.md` #44, Colby's idea "verify by moving the course": measured offline, every goal-hidden course on disk (25) and in a sample of the search (1,883) has a visible twin at 120, 180 and 240 degrees; a slide alone never helps. Not yet played. Boards and plan: `scripts/probe_twins.py`, `scripts/night_plans/s59-twins.json`. Note: `knowledge/docs/s59-hidden-goal-twins.md`.
  - The search's level routes: 73,896 at deliver's depth; about 18% have a hidden goal by the reader's test (1,883 of every 7th).
  - Two bucket courses the task's list did not name are on disk: `XTXHVSYP2F` and `ASIDD278PF`.
  - New unknowns the boards measure: a launch pad at rotations 1 to 5 in a searched route, and a level on its SW, E and NW corners.
  - `environment.md` tools line, for the close to write: `uv run python -m scripts.probe_twins [--search STRIDE | --boards | --upload | --judge BOARD]`; `--search 7` takes a few minutes. `--search 1`, every level route, was stopped unfinished after 5 minutes of CPU, to leave the Mac to the running night.
  - Named, not fixed:
    - The judge reads the newest run under `screenshots/finish_frames/<code>`. `9SJW2ZA42P` already has one there, so a replay that wrote no new folder would show the old run. The run's folder name is printed in brackets.
    - No control is a level fed by a rail: no such course on disk is verified by trail. 5 of the 12 bucket courses and 9 of the 13 height boards have that shape.
    - deliver could turn a hidden-goal candidate before uploading it (the note's proposal 2). That would change `scripts/deliver.py`.
- **Friction:**
  - The brief's "turns that keep every plate legal" reads two ways. I took the stricter one first and lost one design round to it.
  - Tool calls are fast: the whole task took about 35 minutes by the Mac's clock against a 3-hour budget. I cut one control (a planted miss) for time, then put it back once I read the clock.
- **Next:** play `scripts/night_plans/s59-twins.json` once tonight's night (`s59-overnight.json`, until 07:00) is over, the two control rounds first; then Colby's call on the note's proposal.
