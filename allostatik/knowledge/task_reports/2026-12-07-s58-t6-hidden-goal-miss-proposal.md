# s58-t6 — #44 residue: a proposal, with numbers

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Give Colby the evidence for #44's leftover call: should a goal drawn under a level turn a last-frame miss into "cannot tell"?
- **Scope:** `allostatik/knowledge/docs/hidden-goal-miss-proposal.md`, `scripts/eval_hidden_miss.py`, `tests/test_eval_hidden_miss.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* score the rule over s57-t21's labelled runs offline, without changing `trail.py` or `deliver.py` (the grader is Colby's gate, D132).
  2. *True after:* the proposal says which labels the rule changes, whether any labelled miss would be handed out, what happens to `E6YBPSFZ9B`, and what moving `hidden_by` into the library would take; it ends with options and a recommended pick.
  3. *Miss cases:* a count with no command behind it; runs the scorer skipped left out of the totals; the grader changed on main.
  4. *Reads:* the labelled set s57-t21 used, `scripts/occlusion_census.py`, `traxgen/trail.py`.
  5. *Check:* `scripts/eval_hidden_miss.py` reprints every number in the proposal, and its test pins the counts on the labelled set.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
