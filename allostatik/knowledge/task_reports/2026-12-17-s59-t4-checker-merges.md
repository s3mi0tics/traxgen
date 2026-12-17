# s59-t4 — the checker reads app-saved baseplates; THREEWAY rails and a SPIRAL 6 above its CATCH

**Status:** DONE

**In one paragraph:** Calls 6 and 7 are built on branch `s59-t4`. The checker reads a baseplate the app saved at -0.2 as the ground. Every piece on a pillar's top cell is still refused, behind a switch, `PILLAR_TOPS_TAKE_NON_DROP_PIECES = False`. A THREEWAY takes a STRAIGHT rail on any side its table opens, and a SPIRAL may sit 6 or 7 above its CATCH. Against main's checker, no search route and no labelled run changes verdict. `QCRMPL7P75` turns VALID on the baseplate half alone. The pillar half waits on branch `s59-t4-pillar`: one commit that flips the switch, for when a CURVE on a pillar top has been played.

## Open (written before the work)

- **Goal:** Carry out Colby's calls 6 and 7 (`knowledge/docs/s59-colby-calls.md`): merge the baseplate half of `s58-t16` (a baseplate saved at -0.2 reads as ground) with the `STANDARD_SQUARE` import fix, holding the CURVE-on-a-pillar-top half until a render, then merge `s58-t42` and `s58-t42-followups`.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`, `tests/test_probe_spiral_height.py`, `tests/test_probe_threeway_rail.py`, `scripts/probe_spiral_height.py`, `scripts/probe_threeway_rail.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* merge `s58-t16`; keep the -0.2 baseplate reading; keep the old refusal of every piece on a pillar's top cell, behind a named constant or flag that the pillar half will flip, with the pillar half's code and tests kept on a branch `s59-t4-pillar`; fix the `STANDARD_SQUARE` import to `traxgen.boards`; merge `s58-t42` then `s58-t42-followups`, resolving the conflict in `tests/test_audit_checker_corpus.py`.
  2. *True after:* `QCRMPL7P75`'s refusal reason changes from the baseplate only if the pillar half is not needed for it (say which); a THREEWAY joins a STRAIGHT rail on any side its table opens; a SPIRAL 6 or 7 above its CATCH is VALID; no search route changes verdict on the sample the branches used.
  3. *Miss cases:* the pillar half merged anyway; the import still names `traxgen.plates`; a followups test left red; the audit's counts quoted from s58 instead of re-run.
  4. *Reads:* `s58-t16`'s and `s58-t42`'s reports, `scripts.audit_checker_corpus`'s output.
  5. *Check:* the affected tests pass, and the report quotes `audit_checker_corpus`'s counts re-run on this branch.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **Call 6, the baseplate half.** Merged `s58-t16` (clean as text). Its two new imports of `STANDARD_SQUARE` now name `traxgen.boards`: one in the audit's `generated_courses`, one in the test helper `_level_route_with`.
  - **Call 6, the pillar half, held.** The pillar-top refusal now reads one switch, `track_graph.PILLAR_TOPS_TAKE_NON_DROP_PIECES`. On this branch it is `False`, so every piece on a pillar's top cell reads UNMEASURED, as on main. s58-t16's test that a CURVE there is walked became a test that it is still refused.
  - **The audit keeps main's "pillar tops" what-if rung.** s58-t16 removed it only because its checker made the rung a no-op. With the pillar half held, the rung is that half's what-if again. The ladder has five rungs here.
  - **Call 7.** Merged `s58-t42` (clean) and `s58-t42-followups`. The followups conflicted with `s58-t16` in `tests/test_audit_checker_corpus.py`. Both sides were true about different changes, so the corpus test keeps both: one verdict moves between the first two rungs (`QCRMPL7P75`), and one course is INVALID, `WG2VGPXIXM` on "pillar tops".
  - **One break the merge notes did not name.** `scripts/tower_census.py` (s58-t61, on main) imports `grounded` and `pillar_tops_allowed` from the audit, and `s58-t16` deleted both. The full affected run caught it as an import error in `tests/test_tower_census.py`. Both helpers are back in the audit, with the same bodies as s58-t66's `92a65d5`. `tower_census.py` is unchanged.
  - **`QCRMPL7P75` does not need the pillar half.** It reads VALID on "as is" with the switch off. Its old refusal was its baseplate, "... is raised and not a level".
  - **Branch `s59-t4-pillar`.** One commit on top of this branch: the switch flipped to `True`, s58-t16's CURVE-walked test back, and the "pillar tops" rung gone, because the checker then reads those courses itself. `pillar_tops_allowed` stays there for `tower_census`. Its tests and audits are under *Evidence*.
- **What changed:** `traxgen/track_graph.py` (s58-t16's baseplate reading, s58-t42's two rules, the switch). `tests/test_track_graph.py` (s58-t16's and s58-t42's tests; the CURVE test pins today's refusal). `scripts/audit_checker_corpus.py` (s58-t16's ladder and `--generated`; the "pillar tops" rung, `pillar_tops_allowed` and `grounded` kept; the import fix). `tests/test_audit_checker_corpus.py` (five rungs; the conflict resolved; two test names made true again). `tests/test_probe_spiral_height.py` and `tests/test_probe_threeway_rail.py` (s58-t42-followups, unchanged). The s58-t16 and s58-t42 reports, from their branches.
- **Evidence:**
  - `task_check`: `s59-t4: in scope -- 8 files changed since open commit 4be3f3d, all declared`.
  - Tests, in two runs, because a third was stopped:
    - All 72 files `scripts.affected_tests --base 4be3f3d` lists, `-n 2`, at `dc328f7`: 1762 passed, 81 skipped, 1 error. The error was `tests/test_tower_census.py`, at import, for `grounded`.
    - After the fix, at `8dc6bc9`: `tests/test_audit_checker_corpus.py tests/test_tower_census.py`, 21 passed. `tests/test_tower_census.py` alone: 9 passed, its corpus agreement test included.
    - Only those two test files import the audit or the census (grep), so the two runs cover every affected file on the final code.
    - A rerun of all 72 at `8dc6bc9` was stopped by Claude Code at about 47% because the Mac was low on memory (swap 13.9 of 17.4 GB). It showed no failure marks. It was not restarted.
  - `ruff check` on every touched file: all checks passed.
  - `uv run python -m scripts.audit_checker_corpus` on this branch:
    - 808 files: 700 parsed (25 duplicates of 14 courses), 31 SkyTrax, 77 refused (v2). 675 courses checked: 674 app-saved, 1 traxgen's (`FLW4TMLP5V`).
    - App-saved, VALID / INVALID / UNMEASURED: "before s58-t16" 0 / 0 / 674; "as is" 1 / 0 / 673; "unruled pieces stop" 1 / 0 / 673; "small levels" 1 / 0 / 673; "pillar tops" 1 / 1 / 672.
    - "'before s58-t16' to 'as is', 1 changed: QCRMPL7P75 UNMEASURED -> VALID". INVALID only on "pillar tops": `WG2VGPXIXM`, "dead end: SWITCH_LEFT has no way in here".
    - Rail ends: 24,470 in 632 courses, 0 on a closed side. THREEWAY: 1,262 open, 0 closed.
  - `--generated` on this branch (code from the worktree, labelled frames read from the main checkout): `search: 4654469 courses, 'before s58-t16' refuses 0`; `labelled: 208 courses, 'before s58-t16' refuses 12`; `0 changed from 'before s58-t16' to 'as is'`.
  - Main's checker (`4be3f3d`) beside this branch's, course by course (scratch script, 1,385 s):
    - Labelled runs: 208, 0 changed (VALID 185, INVALID 5, UNMEASURED 18).
    - Search at deliver's depth, s58-t42's sample: every route holding a THREEWAY and a rail, or a SPIRAL, 1,531,040, plus every 499th of the rest, 6,265. 0 changed (VALID 1,508,302, INVALID 4,347, UNMEASURED 24,656). The two sample sizes equal s58-t42's.
  - Branch `s59-t4-pillar`:
    - The 14 test files that mention pillars, plus `tests/test_tower_census.py` and `tests/test_probe_threeway_rail.py`, serially: 672 passed, 4 skipped (frames not on disk). The full affected list was not run on this branch, for memory; the merge task owes it.
    - The audit: "small levels" 1 / 1 / 672, the same as this branch's "pillar tops" row. Same VALID course, same INVALID course, same 13 courses past the gates. Three courses differ only in their first refusal. The old rung removed their pillars outright, which also lifted "pillars that hold no level"; the checker keeps that refusal.
    - `--generated`: `search: 4654469 courses, 'before s58-t16' refuses 0`; `labelled: 208 courses, 'before s58-t16' refuses 12`; `0 changed from 'before s58-t16' to 'as is'`.
- **Decisions made inside the task:**
  - The switch is a module constant, not a parameter. `check_course` is its one reader, and the pillar branch flips one line.
  - `before_fixes` keeps both old refusals. Here its pillar one repeats the checker's own, so the pillar branch needs no change to it.
  - The "pillar tops" rung stays on this branch and goes on the pillar branch. That keeps s58-t42's `WG2VGPXIXM` finding on the rung `s58-t42-followups` named.
  - Two test names had turned false and were renamed: `test_before_fixes_makes_the_checker_s_two_old_refusals` and `test_the_corpus_holds_one_invalid_what_if_and_no_rail_on_a_closed_side`.
  - The pillar branch was built from this branch's code-final commit, then rebased onto this report's commit, so it merges after `s59-t4` in one step.
- **For the record:**
  - **D124 gains a line:** a STRAIGHT rail joins a THREEWAY by any side its table opens (`RODC9VKI8M`, `VNDQ7FUKNG`; s58-t29, s58-t42; merged s59-t4).
  - **D125 gains a line:** a SPIRAL drops into a CATCH 6 below too (`8O8UQ8QA4R`, `984PBD5KZV`; s58-t29, s58-t42; merged s59-t4). The DROP and the funnel stay at 7.
  - **Call 6's row:** the checker reads a baseplate the app saved at -0.2 as the ground (s58-t16, merged s59-t4). The pillar-top half waits on branch `s59-t4-pillar` until a CURVE on a pillar's top cell finishes in a render. Merging it then is one commit: name the render's code in `PILLAR_TOPS_TAKE_NON_DROP_PIECES`'s comment and in the CURVE test's docstring.
  - App-saved courses the checker calls VALID: 0 of 674 on main, 1 of 674 here (`QCRMPL7P75`).
  - **A broken window outside this scope:** `scripts/tower_census.py` copies the checker's refusals by hand. Its `_cells` still says a drop piece must be exactly `LEVEL_DROP_GAP` (7) above its CATCH, where the checker now reads `LEVEL_DROP_GAPS` (a SPIRAL at 6 too). No corpus course depends on it today: the census agreement test passes. A task that owns the census should read `LEVEL_DROP_GAPS`, and stop importing `grounded` and `pillar_tops_allowed` once the pillar half is merged.
- **Friction:**
  - `scripts.score_trail_maps.labelled_runs` reads paths relative to the working directory. Run from a worktree, which has no `screenshots/`, `--generated` would count fewer labelled runs without saying so. A scratch wrapper read them from the main checkout.
  - The s58 merge notes named the `STANDARD_SQUARE` import but not `tower_census`'s import of the two deleted helpers. `scripts.affected_tests` found it.
  - Memory: the third full test run was stopped by the system, and the pillar branch's tests ran serially.
- **Next:**
  - The CURVE-on-a-pillar-top render (call 6). Then merge `s59-t4-pillar`.
  - Replay both s58-t29 boards on the s59 night (call 7).
  - `tower_census`'s gap rule, as above.
