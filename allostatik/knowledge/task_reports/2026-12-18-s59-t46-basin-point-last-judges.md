# s59-t46 — the last four judges and score_trail_maps read basins where they are drawn

**Status:** open

## Open (written before the work)

- **Goal:** Close s59-t41's two leftovers: `scripts/rail_board.py`, `scripts/rail_landings.py`, `scripts/height_pieces.py` and `scripts/probe_rail_limit.py` pass their basins to `trail.read` (or call `trail.piece_point`) so basins are read where they are drawn; `scripts/score_trail_maps.py` drops its copy of `BASIN_SCREEN`'s numbers and uses `trail.piece_point`.
- **Scope:** `scripts/rail_board.py`, `tests/test_rail_board.py`, `scripts/rail_landings.py`, `tests/test_rail_landings.py`, `scripts/height_pieces.py`, `tests/test_height_pieces.py`, `scripts/probe_rail_limit.py`, `tests/test_probe_rail_limit.py`, `scripts/score_trail_maps.py`, `tests/test_score_trail_maps.py`
- **Budget:** 60 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* each judge passes basins the way s59-t41's in-scope judges do; score_trail_maps uses `piece_point`; re-run each judge on its saved runs before and after (before = the open commit exported with `git archive`), and `score_trail_maps`.
  2. *True after:* no copy of BASIN_SCREEN's numbers outside `traxgen/trail.py` (`grep` shows it); each judge's verdicts before/after listed, every change explained.
  3. *Miss cases:* a judge left on the ring point; a verdict change not listed.
  4. *Reads:* s59-t41's report, For the record (a) and (b); `traxgen/trail.py` `piece_point`, `TrailLayout.goal_point`.
  5. *Check:* affected tests pass with `-n 1`; the before/after diffs quoted.
