# s59-t71 — the side-boards probe works under the narrowed step rule (rides with branch s59-t70, for Colby's call)

**Status:** DONE (on branch `s59-t71`, which rides with `s59-t70` for Colby's call; not merged)

**In one paragraph:** The side-boards probe was written against main's refusal of an open side below a pad, and the narrowed rule removes that refusal, so on that rule's branch the probe could not even be imported. It now reads the step from the course itself. Under the narrowed rule it says the same things about the same 18 picks: the shape table, what a marble down each step would do, where each step is, and every line the judge printed for the played night are the same, each shown by an empty diff. Only the probe and its tests changed.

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

## Close

- **What happened:**
  - On this branch the probe module itself could not be imported: it asked `track_graph` for `PAD_ABOVE_OPEN_SIDE`, which the narrowed rule deleted (measured: the import failed at that line before the change).
  - The probe now reads the step from the course. `keys_of` uses `plan_unknowns.step_shapes`, and a new `step_of` gives the launch pad and the lower piece beside it from `_Walk._pad_above`. Neither asks what the rule reads there.
  - `read_as` patches this branch's walk. For "no connection" it turns `_accepts` away at every step below the pad. For a join it makes the step no unmeasured one and removes the pad step, so `_accepts` asks the lower piece's own rule.
  - `Pick.build` no longer asks for main's refusal. A pick holds its one open shape, is valid with the step read as no connection, passes the set check, and passes the camera guards.
  - `step_px` finds the step with `step_of` and counts in the same disc.
  - The module's docstring says which rule it was written under and that it now reads the step from the course.
- **What changed:** `scripts/probe_step_sides.py` (397 lines), `tests/test_probe_step_sides.py`. The other six files in the scope were not edited.
- **Evidence (each measured):**
  - The shape table: `uv run python -m scripts.probe_step_sides` on this branch against main's module under main's checker (imported read-only from the main checkout). `diff` is empty, 32 lines. So every stepping line is as s59-t69's report gave it: 12 would visibly miss, 2 GOAL_BASIN would finish anyway, 4 switches cannot tell.
  - Where the step is: each pick's pad cell, lower cell and the disc's middle, by main's refusal doorway and by `step_of`. `diff` is empty, 18 lines.
  - The judge: `--judge` on this branch over the saved runs against `screenshots/night/20261221-030840/round_02_judge.txt`. `diff` is empty, 91 lines: 36 run lines, 18 pick lines, 5 outcome lines, 32 shape lines. The step-pixel counts are the same: 32 runs at 0, 2 at 7, 2 at 9. All 18 picks are under (a).
  - `uv run pytest tests/test_probe_step_sides.py -n 0`: 87 passed (main's file: 51). The test that held each pick to main's refusal now holds it to this branch: the checker as it stands reads it valid by its route, its shape is in `PAD_STEP_OPEN_PLAYED`, and it holds that one shape. Two new tests run over the 18 picks: one pins every stepping line, one pins where the step is found.
  - s59-t69's join patch, put back in memory on this branch, reads the first pick "would finish anyway"; the new test fails on it.
  - Affected tests: `scripts.affected_tests --base 09b3c4f` lists 84 test files. `pytest` on all 84 with `-n 2`: 2897 passed, none left out.
  - `ruff check` on the two files: all checks passed. `uv run python -m scripts.task_check s59-t71`: `s59-t71: in scope -- 12 files changed since open commit 09b3c4f, all declared` (9 came with the branch; this task changed the probe, its tests and this report)
  - No upload ran. A test gives `publish` the manifest's 18 codes and a made-up upload, which is called 0 times. `screenshots/step_sides/manifest.json` kept its time of 2026-12-21 03:06 and its sha256 (`206dc4c19d2e1855...`) through the work.
- **Decisions made inside the task:**
  - `keys_of` uses `plan_unknowns.step_shapes`, not `pad_steps`. On this branch `pad_steps` asks `_pad_step`, which says nothing for an open side outside the played shapes, so it is not independent of the rule. `step_shapes` is.
  - "The checker reads the pick valid" is a test, not a check in `Pick.build`. What a pick is does not depend on which shapes the rule's table holds.
  - The stepping lines and the steps' places are pinned in the test file as main gave them, so a later change to the walk that moves either one fails a test.
  - `--upload` was not run, even to show it uploads nothing: it rewrites the manifest file whether or not anything is uploaded.
- **For the record:**
  - `scripts/probe_step_sides.py` now reads the step from the course and works under the narrowed rule. It needs `_Walk._pad_above`, `plan_unknowns.launched` and `plan_unknowns.step_shapes`, so it merges with branch `s59-t70`, not before it.
  - Under the narrowed walk, s59-t69's way of reading a join reads no connection: every "a marble down the step" line would have said "would finish anyway". The judge's lines and the step-pixel counts for night 20261221-030840 are unchanged, 91 lines.
  - A candidate observation: a probe that finds its subject through the rule it is testing (a refusal's reason, a verdict's doorway) breaks the day its result changes that rule. Read the subject from the course.
  - Named, not fixed: `--upload` rewrites its manifest even when it uploads nothing. The same holds in `scripts/probe_step_turned.py`.
- **Friction:** The brief said `plan_unknowns.pad_steps` is independent of what the rule reads. On this branch it is not; `step_shapes` is the one that is. The TASK-OPEN scope lists eight files where two are the task's own, because the branch carries earlier tasks' changes; `task_check` cannot tell this task's edits from theirs.
- **Next:** Colby's call on branch `s59-t70`, with this branch on top of it.
