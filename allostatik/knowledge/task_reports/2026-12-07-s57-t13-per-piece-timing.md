# s57-t13 — per-piece run timing from frames on disk (toward race mode)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Estimate how long a marble spends in each piece kind, from runs on disk whose frames carry `tap_time` and `frame_times` (s55-t59), by fitting run duration against the pieces each route holds.
- **Scope:** scripts/piece_timing.py,tests/test_piece_timing.py
- **Budget:** 3 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `uv run python -m scripts.piece_timing` prints a per-kind time estimate with an uncertainty and the number of runs behind it, plus the fit's residual; tests on synthetic runs recover known per-piece times.
  3. *Miss cases:* durations taken from runs without `tap_time` (frame spacing then sets the clock, s55-t45); a kind's estimate from fewer runs than parameters reported without saying so; rails and height drops left out of the model so their time lands on the pieces beside them; a multi-pad run's duration counted as one route.
  4. *Reads:* `screenshots/deliver/*/played.json`, `deliver.json` and frames' `frames.json`; `scripts/analyze_run_times.py` and the s55-t45, s55-t65 reports; `traxgen/route_search.py` for rebuilding routes.
  5. *Check:* the script's table over the real runs quoted in the report, with run counts per kind and the leave-one-out prediction error of run duration.
- **Outcomes declared before any live run:** none, because there is no live run. Expected from s55-t65: the funnel adds about 3 s and the spiral about 1 s; a curve or cross well under 1 s.

## Close

_written at close_
