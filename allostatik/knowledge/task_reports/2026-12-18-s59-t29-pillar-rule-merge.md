# s59-t29 — merge the CURVE-on-a-pillar rule after its render (call 6's second half)

**Status:** DONE -- the CURVE-on-a-pillar rule is on main: its render finished as declared, and no search course, labelled run or app-saved verdict moved beyond what s59-t4 measured.

**In one paragraph:** Colby's call 6 held the pillar half of `s58-t16` until one render of a CURVE on a pillar's top cell. Night round 1 (12:03) played it: `VL4BDE5IV2` and its control `4AZJZQAS4C` both finished, each trail ending in its GOAL_BASIN. So `s59-t4-pillar` merged here. A non-drop piece on a pillar's top cell is now read by its own rule; a drop piece there stays refused. The affected tests s59-t4 owed all pass, the app-saved audit gives the same row s59-t4 measured, and no search course or labelled run changes.

## Open (written before the work)

- **Goal:** Merge branch `s59-t4-pillar` (`PILLAR_TOPS_TAKE_NON_DROP_PIECES = True`) now that its render ran: night round 1 (2026-12-18 12:03) read `VL4BDE5IV2` (CURVE on a pillar's top cell) and its control `4AZJZQAS4C` finished, trail in the GOAL_BASIN, as declared. Call 6: the pillar half waits for one render.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`
- **Budget:** 45 minutes; no renders (the night owns the emulator); tests with `-n 1`.
- **Done check:**
  1. *Step:* merge `s59-t4-pillar` onto main in worktree `s59-t29`; run the full affected list (s59-t4 owed it) with `-n 1`; re-run the app-saved audit.
  2. *True after:* main reads a non-drop piece on a pillar's top cell by its piece rule; a drop piece there stays refused; the affected tests pass; the audit matches s59-t4's pillar-branch row (1 VALID / 1 INVALID / 672 on 'small levels').
  3. *Miss cases:* merged on the render alone with the affected list unrun; an audit number quoted from s59-t4 rather than re-run; a labelled run's verdict changes unnoticed.
  4. *Reads:* night round 1's judge output `screenshots/night/20261218-120339/round_01_judge.txt`; s59-t4's report; the merged worktree's test run and audit.
  5. *Check:* the affected tests pass; `audit_checker_corpus` prints the 'small levels' row 1 / 1 / 672, quoted here.

## Close

- **What happened:** Merged `s59-t4-pillar` (dbfc0c8) onto main in this worktree, clean. Ran the full affected list (76 files) with `-n 1` while the night held the emulator, then the app-saved audit and `--generated`.
- **What changed:** `traxgen/track_graph.py` (`PILLAR_TOPS_TAKE_NON_DROP_PIECES = True`), `tests/test_track_graph.py` (s58-t16's CURVE-walked test back), `scripts/audit_checker_corpus.py` and its test (the "pillar tops" what-if rung gone).
- **Evidence:**
  - Night round 1, `screenshots/night/20261218-120339/round_01_judge.txt`: `pillar_curve VL4BDE5IV2: placement active; trail 1 of 1 trails end in a goal; burst finished (2 sparkles); reads as: finished; declared finished` and `level_curve 4AZJZQAS4C: ... burst finished (31 sparkles); reads as: finished; declared finished`.
  - Affected tests: `1994 passed in 591.30s`.
  - App-saved audit: `small levels 1 1 672`; `QCRMPL7P75` VALID; `WG2VGPXIXM` INVALID.
  - `--generated`: `search: 4654469 courses ... labelled: 208 courses ... 0 changed from 'before s58-t16' to 'as is'`.
  - `s59-t29: in scope`.
- **Decisions made inside the task:** Merged on call 6's terms (one render), since the render read exactly as declared. The pillar board's burst was weak (2 sparkles) while its trail ended in the basin; the trail decides (D117), so it counts.
- **For the record:**
  - D-row for call 6's second half: a non-drop piece on a pillar's top cell is read by its piece rule (`PILLAR_TOPS_TAKE_NON_DROP_PIECES = True`), measured by `VL4BDE5IV2` (s59 day night, round 1). A drop piece there stays refused, unmeasured.
  - The audit's ladder loses its "pillar tops" rung.
- **Friction:** None.
- **Next:** None.
