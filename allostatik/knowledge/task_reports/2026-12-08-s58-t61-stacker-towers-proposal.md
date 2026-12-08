# s58-t61 — stacker towers in the checker: what it would take

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** s58-t10 found the checker cannot read 674 app-saved courses, and the largest single refusal is tiles on stacker-tower cells (152 courses), then a level above occupied baseplate cells (142) and balconies (115). Work out what measuring and modelling stacker towers would take, so Colby can decide whether the next measured pieces should be the corpus's, beyond his own set (#35, vision's "Beyond the starter set").
- **Scope:** `allostatik/knowledge/docs/stacker-towers-in-the-checker.md`, `scripts/tower_census.py`, `tests/test_tower_census.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* count, over the corpus, how towers are used (heights, what stands on top, how often a route passes over one), say which rules the checker would need and which of them are already measured (D123, D128), and propose the cheapest board that would measure the rest.
  2. *True after:* the doc names how many more corpus courses would become checkable per rule added, and what each rule needs measured.
  3. *Miss cases:* a count with no command behind it; a rule assumed rather than measured; courses blocked by two refusals counted as unblocked by one.
  4. *Reads:* s58-t10's report and `scripts/audit_checker_corpus.py`, the corpus, `traxgen/track_graph.py`, `traxgen/heights.py`.
  5. *Check:* `scripts/tower_census.py` reprints every count in the doc; its test pins one fixture.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
