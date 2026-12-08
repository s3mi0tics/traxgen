# s58-t16 — the checker reads app-saved baseplates and pillar tops (branch only)

**Status:** DONE

**In one paragraph:** Both fixes are built on branch `s58-t16`, which is not merged. The checker now reads a baseplate the app saved at -0.2 as the ground, and refuses only drop pieces on a pillar's top cell. No search route and no labelled run changes its verdict: 4,654,469 search courses and 158 labelled runs were checked with the old and new checker side by side. In the app-saved corpus one course changes, `QCRMPL7P75`, from UNMEASURED to VALID, and none becomes INVALID. Merging is Colby's call; the proposal is under *For the record*.

## Open (written before the work)
- **Goal:** Build s58-t10's two proposed checker fixes on a branch, with the corpus audit's numbers before and after, for Colby to approve; under D134 the track rules decide labels, so this is grader work and is not merged tonight.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* (1) `_unmodelled`'s raised-layer check skips baseplate layers (the app saves them at layer_height -0.2, which `heights.py` already reads as 0); (2) the pillar-top refusal narrows to the drop pieces (saved courses put CURVEs on pillar tops in 23% of level tiles; DROP 0 of 153, funnel 0 of 63).
  2. *True after:* the audit's VALID / INVALID / UNMEASURED counts are printed for main and for the branch; every search route and every labelled run keeps its verdict; any course whose verdict changes is listed.
  3. *Miss cases:* a fix that changes a verdict deliver relies on without saying so; a count with no command behind it; the branch merged.
  4. *Reads:* `scripts/audit_checker_corpus.py` on both trees, `tests/test_track_graph.py`, the search's VALID routes.
  5. *Check:* the tests pin both fixes, the audit prints both columns, and the report lists every changed verdict among search routes and labelled runs (expected none).
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **The two fixes, on branch `s58-t16`, not merged.**
    - *Baseplates.* The checker no longer calls an app-saved baseplate (layer_height -0.2) "raised and not a level". It reads -0.2 as the ground, as `heights.py` already did. A baseplate at any height other than 0 or -0.2 still reads UNMEASURED. The corpus has none: 5,052 baseplates at -0.2, one at 0.0 (`FLW4TMLP5V`, traxgen's own).
    - *Pillar tops.* Only a drop piece (DROP, SPIRAL, funnel) on a pillar's top cell is still refused. Any other piece there is walked like any level tile.
  - **The audit, main and branch side by side** (app-saved courses, VALID / INVALID / UNMEASURED):

    | reading | main (399ab00) | branch |
    |---|---|---|
    | the checker as it is | 0 / 0 / 674 | 1 / 0 / 673 |
    | plus unruled pieces stop | 1 / 0 / 673 | 1 / 0 / 673 |
    | plus small levels read as large | 1 / 0 / 673 | 1 / 0 / 673 |

    On main, rows 2 and 3 are its what-if rungs with baseplates read at 0. Main's other two rungs, "baseplates at 0" and "pillar tops", read 1 / 0 / 673 too, the branch's "as is" result. On the branch, row 1 is the "before s58-t16" rung, which reads 0 / 0 / 674 like main's.
  - **One verdict changes in the corpus:** `QCRMPL7P75`, UNMEASURED to VALID. It is the course s58-t10 found: its saved route ends in its basin. No course turns INVALID. The pillar-top fix changes no corpus verdict: every course with a piece on a pillar top is still UNMEASURED for another reason (stacked cells, two tiles in one cell, balconies and the like).
  - **Search routes and labelled runs: no verdict changes.** Checked with 399ab00's `track_graph.py` loaded beside the branch's, course by course:
    - every search candidate at deliver's depth (3 middle pieces, rails with one rail, levels, the standard square): 4,654,469 courses. Main and branch both: 4,564,275 VALID, 12,148 INVALID, 78,046 UNMEASURED. 0 changed.
    - every labelled run (`score_trail_maps.labelled_runs()`): 158 courses. Both: 135 VALID, 5 INVALID, 18 UNMEASURED. 0 changed.
    - Later, `--generated` on the branch: the same 4,654,469 search courses, none refused by the old rules; 170 labelled runs (tonight's live runs added 12), 12 refused by the old baseplate rule. Those 12 are PROBOOK12 and its goal variants (`8I8EVU4NCU`, `I4BA3N5V6Y`, `THIIEUH35Z`, `W8IEN7MG92`), app-saved, and still UNMEASURED: they have balconies. 0 changed.
    - This is what the reasoning predicts. traxgen writes its baseplates at 0.0, and the search never puts a piece on a pillar's top cell (s55-t38), so neither fix can touch a generated course.
- **What changed:**
  - `traxgen/track_graph.py`: `BASEPLATE_HEIGHTS = (0.0, -0.2)`; `_unmodelled` checks baseplates against it and skips the raised-layer check for them; the pillar-top refusal applies to `DROP_ENTRANCES` kinds only. Docstring and comments say why, with s58-t10's numbers.
  - `tests/test_track_graph.py`: 9 tests. Four courses (phase 1 VALID, a dead end INVALID, a level with a drop and catch, a rail that rises) give the same verdict with their baseplates saved at -0.2 through the file's float32 as at 0.0. A baseplate at 0.36 reads UNMEASURED. On the first level route from the search, a CURVE added on a pillar top keeps it VALID; a DROP, SPIRAL or funnel there reads UNMEASURED.
  - `scripts/audit_checker_corpus.py`: the ladder is now "before s58-t16", "as is", "unruled pieces stop", "small levels". The first rung makes the two old refusals, then runs the checker: that is the old checker's verdict. The "baseplates at 0" and "pillar tops" rungs are gone, since the checker now does both. The report prints the courses whose verdict changes between the first two rungs. New `--generated` takes every search candidate at deliver's depth and every labelled run, and lists every course whose verdict changes between the first two rungs. It runs the checker only where an old refusal fires, since elsewhere the two rungs are the same check; that keeps 4.6 million courses to minutes, against 35 for the full check.
  - `tests/test_audit_checker_corpus.py`: updated for the new ladder (4 rungs), plus tests for the old-refusal rung, the generated report, and that the corpus changes only `QCRMPL7P75`.
- **Evidence:**
  - `task_check`: `s58-t16: in scope -- 5 files changed since open commit 399ab00, all declared`.
  - `uv run pytest tests/test_track_graph.py tests/test_audit_checker_corpus.py -n 0 -q`: 157 passed in 9.41 s.
  - `uv run pytest -q -n 3`: 2056 passed in 188.83 s.
  - `uv run ruff check` on the four files: all checks passed.
  - The new tests can fail: run against 399ab00's `track_graph.py`, the 6 that pin the fixes fail and the 3 drop-piece ones pass.
  - The "before s58-t16" rung gives 399ab00's checker's verdict exactly: compared course by course on 700 corpus files and 158 labelled runs, 0 differ (scratch script that loaded 399ab00's `track_graph.py` beside the branch's).
  - `uv run python -m scripts.audit_checker_corpus`, on 399ab00 and on the branch: the table above.
  - `uv run python -m scripts.audit_checker_corpus --generated` on the branch: `search: 4654469 courses, 'before s58-t16' refuses 0`; `labelled: 170 courses, 'before s58-t16' refuses 12`; `0 changed from 'before s58-t16' to 'as is'`.
  - The both-sides scratch run over the search: 2,103 s, 4,654,469 courses, 0 changed.
- **Decisions made inside the task:**
  - Lifted only what the evidence covers: a baseplate at exactly 0 or -0.2 (to float32 precision), not any baseplate height, and SPIRAL stays refused on a pillar top even though 10 saved courses hold one there.
  - Replaced the audit's two what-if rungs with a "before s58-t16" rung, so one run of the audit prints main's and the branch's numbers. Proved it equal to the old checker before relying on it.
  - Added `--generated` to the audit, so the route and labelled-run comparison has a command in the repo, not only a scratch script. It checks only where an old refusal fires. The full both-sides check, with the real old checker, was run once by a scratch script (35 minutes) and agreed.
  - "Deliver's depth" read as the widest default search: 3 middle pieces with rails (one rail) and levels both on. Plain deliver (no rails, no levels) and `--cover` (depth 2) search subsets of it.
- **For the record:**
  - **Proposal for Colby, yes or no:** merge `s58-t16`, so the track rules read a baseplate the app saves at -0.2 as the ground and refuse only drop pieces on a pillar's top cell. It changes no search route's or labelled run's verdict, and one corpus course (`QCRMPL7P75`) from UNMEASURED to VALID.
  - What a yes costs: a CURVE (or any non-drop piece) on a pillar top is now walked without a render behind it. The evidence is the corpus (CURVE on pillar tops in 23% of level tiles of saved courses) and s55-t37's empty board, which had a DROP there. The search never places a piece on a pillar top, so deliver is not affected either way. One render of a CURVE on a pillar top would make it measured.
  - What it buys: `render_course --course FILE` and the checker stop calling every app-saved course UNMEASURED for its baseplate. Most saved courses are still refused for other reasons (stacked cells 150, two tiles in one cell 142, balconies 114).
- **Friction:**
  - The search at deliver's depth is 4.65 million courses, not the tens of thousands I expected. The both-sides check took 35 minutes, so the task ran past its 90-minute budget. The `--generated` shortcut is the fix for next time.
  - The worktree refuses heredocs, so the old checker was compared by extracting it with `git show` into the scratchpad and loading it beside the new one.
  - A full-suite run was stopped and restarted because the audit changed after it began.
  - The labelled-run count grew from 158 to 170 during the task, as tonight's live runs landed on disk.
- **Next:** Colby's yes or no on the proposal. If yes, merge and rerun `scripts.audit_checker_corpus`. The render that would make the pillar-top half measured: one level course with a CURVE on a pillar's top cell, played.
