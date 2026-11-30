# s54-t3 — interrogate the generate-from-search diff

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** adversaries try to break `0e92692..473d5fd` (s54-t1 and t2), and only findings proven by a run survive (pstack `interrogate`, plus this project's panel lenses: epistemics, mutation, design).
- **Scope:** none. This task changes no file in this checkout. Adversaries work in their own worktrees, and fixes become a later task.
- **Budget:** one workflow: 4 adversaries and a verify pass per finding.
- **Done check:**
  1. *Step:* run interrogate over the diff and rerun every reported finding's command.
  2. *True after:* every finding either has a rerun showing a failure that breaks the intent, or is dropped with a reason.
  3. *Miss cases:* a finding kept without a rerun; an adversary whose worktree sat on `0e92692` (the remote default branch) and so reviewed the old code.
  4. *Reads:* the workflow journal; each adversary's reported `git rev-parse HEAD`; each verifier's rerun output.
  5. *Check:* every adversary reports HEAD `473d5fd`, and each kept finding carries a verifier's rerun output that shows the failure.
- **Outcomes declared before any live run:** none, because there is no live run.
