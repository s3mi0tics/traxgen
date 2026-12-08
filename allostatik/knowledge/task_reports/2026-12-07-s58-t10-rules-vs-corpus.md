# s58-t10 — the track rules against real courses

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Run `check_course` over the app-saved corpus and list every course the rules call INVALID, since people save courses that work and each one is a place a rule may be wrong (#102).
- **Scope:** `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`.
- **Budget:** 90 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* parse every corpus course (`~/Claude/Projects/traxgen-corpus/raw/`, read-only), run `check_course`, and count VALID, INVALID and UNMEASURED, with the reason for each INVALID and the most common UNMEASURED reasons.
  2. *True after:* the report lists the counts, every INVALID course with its dead end, and a read of whether each INVALID looks like a rule error, a broken saved course, or a piece interaction the rules do not cover.
  3. *Miss cases:* courses that fail to parse dropped from the totals; duplicates counted twice (14 GUIDs recur); an INVALID explained without looking at the course.
  4. *Reads:* the corpus files, `traxgen/track_graph.py`.
  5. *Check:* the script prints the totals with the parse failures and duplicates counted separately, and its test pins the verdicts on two committed fixtures.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
