# s58-t48 — two marbles through one switch: a prototype (branch only)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** With #31 answered (a marble entering by side 2 flips the lever, s58-t43) and D106 (a launch pad releases its marbles together), prototype #27's state search: a checker that tracks each switch's lever as marbles pass and calls a course VALID only if every order of arrival ends in goals. Kept in its own module and unmerged: the track rules are Colby's gate (D134).
- **Scope:** `traxgen/switch_state.py`, `tests/test_switch_state.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* a walk over (doorway, every lever's position), marbles taken in every arrival order, using `track_graph`'s piece rules and D103/D104's switch rule extended by #31.
  2. *True after:* the prototype reproduces s48-t4's measured two-marble switch boards and s58-t13's boards, and reports how many of the search's UNMEASURED switch routes it can decide.
  3. *Miss cases:* arrival order fixed to one guess; a lever state shared between switches; a measured board it gets wrong left out of the report.
  4. *Reads:* D103, D104, D106, #27 and #31 in the record, s48-t4 and s58-t13/t43 reports and their boards, `traxgen/track_graph.py`.
  5. *Check:* the tests pin the measured boards' verdicts, and the report gives the count of search routes it moves out of UNMEASURED.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
