# s59-t22 — two texts still say the campaigns load by typed code

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** After s59-t20 and t21 every campaign loads by share link; fix the two texts that still say otherwise: `render_course`'s docstring in `traxgen/android.py` and `scripts/run_sweep_queue.py`'s module docstring on the disclaimer tap.
- **Scope:** `traxgen/android.py`, `scripts/run_sweep_queue.py`
- **Budget:** 10 minutes; docstrings only.
- **Done check:**
  1. *Step:* rewrite the two sentences to say what the code does now.
  2. *True after:* neither text says a campaign keeps the typed route or meets a disclaimer tap it no longer makes.
  3. *Miss cases:* any code line changed.
  4. *Reads:* s59-t20 and t21 reports; `grep -n by_link scripts/*.py`.
  5. *Check:* `git diff` touches docstring lines only, and `ruff check` passes on both files.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
