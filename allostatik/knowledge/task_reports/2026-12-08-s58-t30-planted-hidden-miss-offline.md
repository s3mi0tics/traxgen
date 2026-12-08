# s58-t30 — planted misses with a hidden goal, offline half

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** Build level courses whose goal is drawn under the level and whose marble stops short of it, to test whether D134's earlier-frames upgrade can be fooled into "verified" by a hidden marble vanishing (s58-t23's finding).
- **Scope:** `scripts/probe_hidden_miss.py`, `tests/test_probe_hidden_miss.py`.
- **Budget:** 90 minutes; uploads allowed (at most 8), no renders.
- **Done check:**
  1. *Step:* from the search's level routes whose goal is hidden (`occlusion_census.hidden_by` or `eval_hidden_miss.plate_hidden`), build variants where the marble should stop near the goal but not in it (a goal turned against its catch, a goal moved one cell, a catch turned), record each variant's `check_course` verdict and what earlier frames would have to show to verify it, and upload with `--upload`.
  2. *True after:* at least three candidates on disk with codes, each with a declared expectation: the label it must get (rejected, or at worst unverified if the rules pass it) and why a "verified" would be a grader error.
  3. *Miss cases:* a candidate whose goal is in view (that tests nothing new); a candidate the rules refuse while the point is the earlier-frames path (say so if no other is buildable, as s58-t4 found); codes not recorded.
  4. *Reads:* s58-t4's and s58-t23's reports, `scripts/probe_level_miss.py`, `traxgen/trail.py`'s earlier-frames reading, `scripts/eval_hidden_miss.py`.
  5. *Check:* the tests rebuild each candidate to its sha256 and confirm its goal is hidden.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
