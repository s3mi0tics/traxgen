# s58-t46 — which build palettes can the search serve?

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** The user story's input is "pieces I want to build with", not the whole set. Survey many random sub-palettes of the PRO Vertical Starter-Set offline and report which ones the search can build VALID routes from, how many, and what the empty ones lack.
- **Scope:** `scripts/palette_survey.py`, `tests/test_palette_survey.py`.
- **Budget:** 90 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* draw palettes the way `scripts/night.py`'s random palette does (and a few hand-picked small ones), run the search at deliver's depth on each, count VALID routes, and group the empty palettes by what they lack.
  2. *True after:* a table of palettes with route counts, the share that yield nothing, and the smallest palettes that still yield a course.
  3. *Miss cases:* palettes drawn differently from the night runner's; a palette called empty because the search timed out; counts without the depth they were searched at.
  4. *Reads:* `scripts/night.py` (`random_palette`), `traxgen/route_search.py`, `scripts/deliver.py`'s defaults.
  5. *Check:* the script reprints the table from a seed; its test pins two palettes' counts.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
