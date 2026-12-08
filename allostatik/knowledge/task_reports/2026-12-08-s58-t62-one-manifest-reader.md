# s58-t62 — one manifest reader: piece_timing's wrapper moves home

**Status:** DONE

**In one paragraph:** `course_index` in `analyze_run_times` now reads every manifest shape, boards, pairs and single objects included, and `piece_timing` calls it directly. The wrapper is gone. Both scripts now see the same 243 courses.

## Open (written before the work)
- **Goal:** s58-t57 wrapped `analyze_run_times.course_index` inside `piece_timing` to read board, pair and single-object manifests, because the reader's home was out of its scope. Move that reading into `course_index` itself and delete the wrapper, so every caller reads every manifest shape.
- **Scope:** `scripts/analyze_run_times.py`, `scripts/piece_timing.py`, `tests/test_analyze_run_times.py`, `tests/test_piece_timing.py`.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* the extra shapes and the sha256 check live in `course_index`; `piece_timing` calls it directly.
  2. *True after:* runs found with a known course are the same 216 as after s58-t57; `analyze_run_times` finds them too.
  3. *Miss cases:* the wrapper left under another name; a count that moves without saying why.
  4. *Reads:* `affected_tests`, both scripts' output before and after.
  5. *Check:* the affected tests pass and the run counts match before and after.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I moved `_board_entries` into `analyze_run_times` and made `course_index` read it as a third pass, after the listed manifests and the rebuilt routes. That keeps the old order, so the first course found for a code still stands. I deleted the wrapper and its unused imports from `piece_timing`, and moved its test next to `course_index`'s other test.
- **What changed:** `scripts/analyze_run_times.py`, `scripts/piece_timing.py`, `tests/test_analyze_run_times.py`, `tests/test_piece_timing.py`.
- **Evidence:** In one process on the same data, the new index is byte-for-byte the old `piece_timing` index: 243 courses, 257 of 322 saved runs with a known course. The old `analyze_run_times` found 233 courses and 247 runs, so it now finds 10 more of each; that is the extra it gains. Plain before and after output moved a little more, because other tasks saved new runs to `screenshots/` meanwhile (318 to 322 runs saved); I did not use those diffs. Tests: 95 passed. Ruff: clean. task_check: s58-t62: in scope -- 5 files changed since open commit f120b4f, all declared.
- **Decisions made inside the task:** Kept the three-pass order (listed, routes, boards) rather than one merged pass, because a merged pass could change which course wins for a code and the counts must match.
- **For the record:** `analyze_run_times` now reads boards, pairs and single-object manifests (+10 courses, +10 runs with a known course). Its printed tables will shift slightly for that reason.
- **Friction:** `screenshots/` is live data, so before and after runs in separate moments are not comparable; compare in one process.
- **Next:** none.
