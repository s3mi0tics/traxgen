# s59-t15 — broken windows named tonight and in s58: stale docs and two census checks

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Fix the small wrong things s58 and tonight's tasks named but left: the README's night stop rules, `deliver --help` on `--levels`, `tower_census`'s launch-refusal text and drop gap, and stale docstrings on the switch guard and the frame-stability tolerance.
- **Scope:** `README.md`, `scripts/deliver.py`, `scripts/tower_census.py`, `tests/test_tower_census.py`, `scripts/probe_two_marbles.py`, `traxgen/route_search.py`, `tests/test_frame_stability.py`
- **Budget:** 60 minutes, no renders, no uploads; tests at `-n 1`.
- **Done check:**
  1. *Step:* (a) README's `night` section: Colby's swap rule and the second-wait stop replace the 5 GB swap stop; (b) `deliver --help` for `--levels`: courses can go out unverified valid under D134 (s58-t35); (c) `tower_census`: its launch-refusal text matches the narrowed switch guard's wording (s59-t5), and its drop-gap check reads `LEVEL_DROP_GAPS` (s59-t4); (d) `probe_two_marbles` and `route_search` docstrings describe the narrowed guard; (e) `tests/test_frame_stability.py` docstrings stop calling the tolerance unmeasured (s58-t12).
  2. *True after:* each named text matches the code it describes; `tower_census`'s tests pass and one pins each census fix.
  3. *Miss cases:* a behaviour changed under cover of a doc fix; the census's counts changed without the report saying why.
  4. *Reads:* s59-t1, t4, t5, t11 reports; s58-t12, t35 reports; the code each text describes.
  5. *Check:* the tests of the touched files pass at `-n 1`, and the report quotes the census's output before and after.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
