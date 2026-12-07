# s57-t18 — deliver aims its picks at the placements coverage says are missing

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `deliver --cover` reads `night_coverage`'s missing placements and spends its candidates on routes that hold them, so a limits night's coverage finish line (D132) is reachable without a human choosing `--with` flags.
- **Scope:** scripts/deliver.py,tests/test_deliver.py,scripts/night_coverage.py,tests/test_night_coverage.py,traxgen/route_search.py,tests/test_route_search.py
- **Budget:** 3 hours, no renders, no uploads.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `night_coverage` exposes the missing set as data; `deliver --cover --count N` (offline with `--no-upload` or a dry-run mode if one exists, else via tests) picks routes such that each pick covers at least one missing placement while any remain reachable, and falls back to today's spread sampling when none do; a dry run over today's screenshots/deliver picks routes covering every one of the 20 missing placements the search can reach, or names the ones it cannot.
  3. *Miss cases:* picks that cover a missing placement in the search's model but are refused later by `trail_readable` (so they cannot be handed out); the funnel still never picked because the search orders it last; today's default behaviour changed when `--cover` is absent; coverage read from played-but-not-handed-out rows.
  4. *Reads:* `scripts/night_coverage.py` and the s57-t3 report, `scripts/deliver.py`, `route_search.sample_routes` (D130), the real `screenshots/deliver/`.
  5. *Check:* tests for: covering picks, fallback, default unchanged (same picks with and without the code path when `--cover` is off, by hash); and the dry run's list of picks against the 20 missing placements, quoted.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
