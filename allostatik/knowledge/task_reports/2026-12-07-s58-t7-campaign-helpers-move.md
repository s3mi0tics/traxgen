# s58-t7 — item 16: campaign helpers into emulator.py, test_graph off scripts/

**Status:** DONE

**In one paragraph:** `start_campaign` and the arrival-record helper now live only in `scripts/emulator.py`. Every caller uses them there, and `tests/test_graph.py` no longer imports from `scripts/`.

## Open (written before the work)
- **Goal:** Move `start_campaign` and `_arrival_record` into `scripts/emulator.py`, and stop `tests/test_graph.py` importing from `scripts/` (plan item 16's leftovers).
- **Scope:** `scripts/emulator.py`, `scripts/render_course.py`, `scripts/sweep_starter_rotation.py`, `scripts/probe_half_hole.py`, `scripts/probe_plate_boundary.py`, `scripts/probe_plate_membership.py`, `scripts/probe_share_link.py`, `scripts/sweep_goal_rotation.py`, `scripts/sweep_parity_model.py`, `tests/test_graph.py`, `tests/test_sweep_starter_rotation.py`, `tests/test_probe_plate_boundary.py`, `tests/test_emulator_session.py`, `tests/test_render_course_script.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* move the two helpers, update every caller in one go, and move test_graph's script-dependent tests next to the scripts they test.
  2. *True after:* the helpers are defined only in `scripts/emulator.py`; `grep -n "from scripts" tests/test_graph.py` prints nothing; the moved tests still run.
  3. *Miss cases:* a caller left importing the old name; a test deleted rather than moved; a shim left behind in the old place.
  4. *Reads:* `grep` over `scripts/` and `tests/`, and the full suite.
  5. *Check:* the grep for each old definition finds only `scripts/emulator.py`, the test count is unchanged or higher, and the full suite passes.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** Moved the two helpers, updated all callers, deleted the old definitions with no shim. Moved 15 script-dependent tests out of `test_graph.py`: 12 to `tests/test_sweep_starter_rotation.py`, 3 to `tests/test_probe_plate_boundary.py`.
- **What changed:** `scripts/emulator.py` gained `start_campaign` and `menu_arrival_record`. `sweep_starter_rotation.py` and `render_course.py` lost their copies (they were two copies of the same function). Imports updated in the probe and sweep scripts. The four `start_campaign` tests stayed in `test_sweep_starter_rotation.py` and now import from `scripts.emulator`.
- **Evidence:** Test count 1918 collected before and after. Full suite: 1855 passed, 63 skipped. `grep "from scripts" tests/test_graph.py` prints nothing. `ruff check .` passes. task_check line: `s58-t7: in scope -- 13 files changed since open commit 127e39d, all declared`
- **Decisions made inside the task:** The two arrival-record functions were identical in shape, so there is one public `menu_arrival_record`. Small test helpers (`EDGE`, `_start_goal_violations`) are copied into the sweep test file, because the remaining graph tests still use them.
- **For the record:** Plan item 16's leftovers `start_campaign`, `_arrival_record` and `test_graph` importing `scripts/` are done. `start_campaign`'s four tests could move to `test_emulator_session.py` later.
- **Friction:** None.
- **Next:** Item 16's remaining bits: campaigns on `by_link=True`, `tap_time` and `frame_times` in `RenderResult`.
