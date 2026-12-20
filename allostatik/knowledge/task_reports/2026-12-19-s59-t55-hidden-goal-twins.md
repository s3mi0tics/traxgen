# s59-t55 — can a hidden-goal course be verified through a turned twin the camera can see? (a study and boards, no grader change)

**Status:** open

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
