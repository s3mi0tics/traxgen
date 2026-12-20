# s59-t57 — swap_evidence finds its log quotes in either record shape

**Status:** open

## Open (written before the work)

- **Goal:** `scripts/swap_evidence.py` cites two quotes in `allostatik/log.md`. After the record conversion that file is the folder `allostatik/log/`, and `tests/test_swap_evidence.py::test_every_cited_quote_is_in_its_file` fails (measured on the conversion branch: 1 failed, 73 passed over the four record-reading test files). Make `check_cites` read a record file from its folder when the file is gone, so the script works in both shapes, as s59-t10 did for the other three scripts.
- **Scope:** `scripts/swap_evidence.py`, `tests/test_swap_evidence.py`
- **Budget:** 30 minutes; no renders, no adb; tests single-process beside the running night.
- **Done check:**
  1. *Step:* `check_cites` resolves `allostatik/log.md`, `decisions.md` or `observations.md` to the entry files of its folder when the old file is absent; a test for each shape on a temp folder.
  2. *True after:* `test_swap_evidence.py` passes on today's main (files shape) and on the conversion branch (entries shape); a quote in neither is still reported missing.
  3. *Miss cases:* a fallback that matches any file anywhere; a missing quote hidden because the folder exists; the files shape reading the folder when the old file is present.
  4. *Reads:* `scripts/swap_evidence.py` `check_cites`; the conversion branch `s59-conversion`; `workflow.md` Part 1, *The record's two shapes*.
  5. *Check:* `pytest -n 0 tests/test_swap_evidence.py` on main and on the conversion branch with this change applied.
