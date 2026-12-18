# s59-t29 — merge the CURVE-on-a-pillar rule after its render (call 6's second half)

**Status:** open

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
