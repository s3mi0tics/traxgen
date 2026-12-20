# s59-t57 — swap_evidence finds its log quotes in either record shape

**Status:** DONE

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

## Close

- **What happened:** `check_cites` looked for each quote in the one file its cite names. Two cites name `allostatik/log.md`, which the record conversion turns into the folder `allostatik/log/`. `check_cites` now reads a cite's text through `cited_text`: the file when it is there, and for the record's three shared files only, every entry file of the folder when the file is gone.
- **What changed:** `scripts/swap_evidence.py`, `tests/test_swap_evidence.py` (two tests on a temp folder: the folder is read when the file is gone, and only for a record file; the file wins when both are there).
- **Evidence:** on main (files shape): `13 passed`. On the conversion branch with this change copied in (entries shape): `76 passed` over the four record-reading test files, where it was `1 failed, 73 passed` before (measured). `ruff` clean. `task_check`: in scope.
- **Decisions:** the cites still name `allostatik/log.md`, not the entry file `log/s58-retired.md`, so one source works in both shapes and before and after the conversion lands.
- **For the record:** s59-t10 made three scripts work in both record shapes; `swap_evidence` was a fourth, found by running the record-reading tests on the conversion branch.
- **Next:** none.
