# s59-t71 — the side-boards probe works under the narrowed step rule (rides with branch s59-t70, for Colby's call)

**Status:** open

## Open (written before the work)

- **Goal:** On branch s59-t70 the narrowed step rule removes main's refusal of an open side below a pad, and scripts/probe_step_sides.py (s59-t69, on main) is written against that refusal: its test module cannot be imported there, its read_as reads a step through the old walk, and its step-pixel count finds the step from the refusal's doorway. On branch s59-t71, cut from s59-t70, make the probe and its tests say the same things about the same 18 picks under the narrowed rule, so the branch Colby is asked to merge is green.
- **Scope:** `scripts/probe_step_sides.py`, `tests/test_probe_step_sides.py`, `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `tests/test_probe_step_sample.py`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 60 minutes; saved frames and course bytes only; no emulator, no uploads; one niced process at a time
- **Done check:**
  1. *Step:* change only scripts/probe_step_sides.py and tests/test_probe_step_sides.py (the other six files are in scope only because this branch carries the earlier tasks' changes; leave them as they are); the probe finds each pick's open step from the course itself, reads a step as a join or as no connection through the walk as this branch has it, and judges the saved runs as before
  2. *True after:* tests/test_probe_step_sides.py imports and passes with -n 0; the shape table and every pick's stepping line (would visibly miss, would finish anyway, cannot tell) print as s59-t69's report gave them; --judge over the saved runs of night 20261221-030840 prints the same verdict lines and the same step-pixel counts as round_02_judge.txt, line for line; every pick reads VALID by the branch's checker; the full affected-tests list passes with no file left out
  3. *Miss cases:* a stepping line that changed because read_as now reads a join as no connection; a step-pixel count that changed because the step is found somewhere else; a test weakened to pass (an assert on main's refusal deleted with nothing in its place); the judge's output compared by eye and not by diff
  4. *Reads:* scripts/probe_step_sides.py and its tests as main holds them; branch s59-t70's traxgen/track_graph.py; screenshots/step_sides/manifest.json and the saved runs of night 20261221-030840 with its round_02_judge.txt; s59-t69's report for the table
  5. *Check:* a diff of --judge's output on this branch against round_02_judge.txt (empty, or each differing line explained); the count of tests passed in the probe's test file against main's 51; the affected-tests total; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run
