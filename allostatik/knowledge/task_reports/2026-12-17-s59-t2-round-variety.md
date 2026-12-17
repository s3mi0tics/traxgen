# s59-t2 — why a rails round placed no rails, and why two rounds drew the same picks (s58-t68, again)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** s58-t67 found block B's round 3 (`--rails --max-rails 2`) placed no rails, and round 6 (plain) replayed round 3's ten courses exactly, so 5 of 22 hand-outs were repeats; find why, and make each round draw what its settings ask and differ from earlier rounds of the night (s58-t68's open half, which never ran).
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`, `traxgen/route_search.py`, `tests/test_route_search.py`, `scripts/night.py`, `tests/test_night.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* reproduce both rounds' picks offline with `deliver --dry-run` and the same arguments; find where the rail setting and the sampling seed are lost; fix so a rails round's picks hold rails and a night's rounds draw with distinct seeds, recorded in `night.json`.
  2. *True after:* a dry run of round 3's arguments picks routes with rails; two rounds of one night with the same arguments pick different courses; the same night resumed draws the same picks again.
  3. *Miss cases:* the hand-out rule or labels changed (Colby's gate: s58-t67's "never-played codes labelled rejected" goes in the report as a proposal, with its diff, not merged); variety bought by dropping the cover aim; a resumed night draws new picks.
  4. *Reads:* `screenshots/deliver/` and `screenshots/night/20261208-000830/night.json` from the s58 night, s58-t67's and s58-t68's reports.
  5. *Check:* tests pin a rails round holding rails, two rounds differing and a resume repeating; the report quotes both dry runs.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
