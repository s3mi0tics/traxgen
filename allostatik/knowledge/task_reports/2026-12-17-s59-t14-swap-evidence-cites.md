# s59-t14 — swap_evidence cites two quotes that s58's close moved from plan.md to log.md

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `tests/test_swap_evidence.py::test_every_cited_quote_is_in_its_file` has failed on main since the s58 close (c363da4) moved `plan.md`'s old state into `log.md`; point the two citations at `allostatik/log.md`, where both quotes now are.
- **Scope:** `scripts/swap_evidence.py`
- **Budget:** 10 minutes.
- **Done check:**
  1. *Step:* change the two citations' file from `allostatik/plan.md` to `allostatik/log.md`.
  2. *True after:* the test passes; each quote occurs once in `log.md`.
  3. *Miss cases:* a quote edited to match instead of the file name; the test weakened.
  4. *Reads:* `grep -c` of each quote in `log.md` and `plan.md`.
  5. *Check:* `pytest tests/test_swap_evidence.py` passes.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
