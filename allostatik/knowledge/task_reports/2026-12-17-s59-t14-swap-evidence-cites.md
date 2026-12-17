# s59-t14 — swap_evidence cites two quotes that s58's close moved from plan.md to log.md

**Status:** DONE

**In one paragraph:** The full suite's one failure was older than s59: s58's close moved the text two swap-evidence citations quote from `plan.md` to `log.md`, so the citation check failed. Both citations now name `log.md`; the quotes are unchanged.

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

- **What happened:** The full suite on main after every s59 merge: `1 failed, 2411 passed`; the failure named two quotes missing from `plan.md`. Each occurs once in `log.md` and was already absent from `plan.md` at c363da4.
- **What changed:** `scripts/swap_evidence.py`, two file names.
- **Evidence:** `s59-t14: in scope`; `tests/test_swap_evidence.py`: 11 passed.
- **Decisions made inside the task:** None.
- **For the record:** A close that moves text between canonical files can break a test that cites it; s58's close did, unseen until s59 ran the whole suite.
- **Friction:** None.
- **Next:** None.
