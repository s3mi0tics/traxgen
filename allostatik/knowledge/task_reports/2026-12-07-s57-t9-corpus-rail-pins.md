# s57-t9 — the corpus rail pins after SkyTrax (follows s57-t4, STOPPED)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Read the rails of `PIY8D8HQN4` and of every course that s57-t4 made parseable (60 v5 courses, 640 -> 700), decide what each newly flagged rail is under #39's categories, and update the three pinned corpus tests so the suite is green on the larger corpus.
- **Scope:** tests/test_validator.py, tests/test_probe_corpus_rails.py, scripts/probe_corpus_rails.py
- **Budget:** 2 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* the three tests s57-t4 names pass on the 700-course corpus; every rail newly flagged past its limit is listed in the report with its course, kind, drop, limit and a category (one past / far past / a height semantic the repo misreads / a new piece the height model does not know); #39's "five remain" claim is restated for 700 courses.
  3. *Miss cases:* a pin widened to whatever the corpus now says, with no reading of why each new rail is flagged; a new SkyTrax-era piece (slopes, ids 94+) counted as a past-the-limit rail when the height model simply does not know it; a test made to skip instead of pass.
  4. *Reads:* the corpus `raw/*.course`, s55-t39, t52, t61, t71 and t72 reports (#39's history), the three failing tests.
  5. *Check:* the full suite's summary line with zero failures, and the report's table of newly flagged rails.
- **Outcomes declared before any live run:** none, because there is no live run. Expected: `PIY8D8HQN4`'s flagged rails touch a 2024-2025 piece (a slope or similar) whose height the model does not know, so they are a model gap rather than real one-past rails.

## Close

_written at close_
