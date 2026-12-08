# s58-t8 — #45 piece-timing replay plan

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Pick already-delivered codes so piece kinds vary on their own, and print the exact replay command, so a live batch can measure how long each piece takes (#45; race mode needs it).
- **Scope:** `scripts/piece_timing.py`, `tests/test_piece_timing.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* add `--plan` to `scripts/piece_timing.py`: from every handed-out code on disk with its course, choose about 10 to 12 so each kind's count varies independently of the total piece count, and print the `probe_finish_frames --link ... --runs 3` command.
  2. *True after:* `--plan` prints the codes, why each was chosen, and how well the chosen set separates the kinds (the conditioning of the fit).
  3. *Miss cases:* codes chosen without their course files; a set where two kinds always appear together, so their times cannot be told apart; the funnel left out though it exists.
  4. *Reads:* the deliver manifests under `screenshots/deliver/` and `scripts/piece_timing.py`'s fit.
  5. *Check:* the test pins the selection on a fixture, and the real run prints a set whose kind columns are not collinear.
- **Outcomes declared before any live run:** none here; the replay is a later live task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
