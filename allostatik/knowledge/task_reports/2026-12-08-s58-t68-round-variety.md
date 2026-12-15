# s58-t68 — why a rails round placed no rails, and why two rounds drew the same picks

**Status:** STOPPED -- the usage limit ended the agent before any work; the bug is open and first in line for the next session.

**In one paragraph:** The agent had not changed a file when the usage limit stopped it. The two defects s58-t67 found -- a `--rails` round that placed no rails, and a round that replayed an earlier round's picks -- are unexplained and unfixed.

## Open (written before the work)

- **Goal:** s58-t67 found block B's round 3 (`--rails --max-rails 2`) placed no rails, and round 6 (plain) replayed round 3's ten courses exactly, so 5 of 22 hand-outs were repeats. Find why, and make each round draw what its settings ask and differ from earlier rounds of the night.
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`, `traxgen/route_search.py`, `tests/test_route_search.py`, `scripts/night.py`, `tests/test_night.py`.
- **Budget:** 90 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* reproduce both rounds' picks offline with `deliver --dry-run` and the same arguments; find where the rail setting and the sampling seed are lost; fix so a rails round's picks hold rails and a night's rounds draw with distinct seeds (recorded in `night.json`).
  2. *True after:* a dry run of round 3's arguments picks routes with rails; two rounds of one night with the same arguments pick different courses; the same night resumed draws the same picks again.
  3. *Miss cases:* the hand-out rule or labels changed (those are Colby's gate; s58-t67's "never-played codes labelled rejected" goes in the report as a proposal, not a change); variety bought by dropping the cover aim.
  4. *Reads:* `screenshots/deliver/20261208-005637/` and `-013*`/`-014*` round folders, `screenshots/night/20261208-000830/night.json`, the s58-t67 report.
  5. *Check:* tests pin a rails round holding rails, two rounds differing, and a resume repeating; the dry runs are quoted in the report.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** Nothing reached disk; the worktree was clean at the open commit and was removed with its branch.
- **What changed:** Main: this report and the ledger only.
- **Evidence:** `git -C <worktree> status` was clean at c9d03dc before removal.
- **Decisions made inside the task:** None.
- **For the record:** s58-t67's defects stand: block B's round 3 (`--rails --max-rails 2`) placed no rails; round 6 replayed round 3's ten courses, so 5 of 22 hand-outs were repeats; never-played codes were labelled rejected (a proposal for Colby's gate, not a fix).
- **Friction:** The account's weekly usage limit ran out at about 02:30 on 2026-12-08 while the agent was working; the agent failed mid-step and wrote nothing back. Closed by the main session at the s58 close, 2026-12-15, at Colby's word to close s58.
- **Next:** This task's open half, unchanged, as the next session's first task: it blocks a clean unattended night.
