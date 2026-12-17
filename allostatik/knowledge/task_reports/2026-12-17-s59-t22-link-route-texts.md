# s59-t22 — two texts still say the campaigns load by typed code

**Status:** DONE

**In one paragraph:** Two docstrings still described the typed route for campaigns after s59-t20 and t21 moved every campaign to share links; both now say what the code does.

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

- **What happened:** `render_course`'s docstring now says every campaign passes `by_link` and the library default waits for a live sweep (D094); `run_sweep_queue`'s says no disclaimer tap is made.
- **What changed:** `traxgen/android.py`, `scripts/run_sweep_queue.py`, docstrings only.
- **Evidence:** `s59-t22: in scope`; `ruff check`: All checks passed.
- **Decisions made inside the task:** None.
- **For the record:** D094's text still says the campaigns keep the typed route; the close should add that none does since s59-t21, and that the first live sweep on links is its trigger.
- **Friction:** None.
- **Next:** The first live sweep on links.
