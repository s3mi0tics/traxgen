# s58-t25 — night_report.py

**Status:** DONE

**In one paragraph:** `night_report` turns a night's records into one screen: rounds, codes by label (verified first, one per line, each once), coverage, uploads, boots, stop reason and tokens. On tonight it shows 20 codes, all verified.

## Open (written before the work)
- **Goal:** One command that turns a night's records into the morning summary: rounds, codes by label, coverage, uploads, boots, stop reason, and tokens.
- **Scope:** `scripts/night_report.py`, `tests/test_night_report.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* read `screenshots/night/<stamp>/night.json` and its rounds' `deliver.json`, plus any deliver folders named on the command line, run `night_coverage`'s count and `night_tokens` for the window, and print a short plain-text summary.
  2. *True after:* `uv run python -m scripts.night_report <night folder> [--also <deliver folder>...]` prints the summary for tonight.
  3. *Miss cases:* codes counted twice across rounds; a round with no deliver.json crashing it; tokens for the wrong window.
  4. *Reads:* tonight's night and deliver folders, `scripts/night_tokens.py`, `scripts/night_coverage.py`.
  5. *Check:* the test pins the summary on fixture folders, and the real run on tonight's folders prints 20 codes, 20 verified.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I built `scripts/night_report.py`. It reads night.json and the round folders, and prints the morning summary. The real run on tonight's folders prints 20 codes, 20 verified.
- **What changed:** `scripts/night_report.py` and `tests/test_night_report.py` (9 tests).
- **Evidence:** 9 passed; ruff clean; `task_check`: `s58-t25: in scope -- 2 files changed since open commit 6be79de, all declared`. Real run (`uv run python -m scripts.night_report screenshots/night/20261207-231939 --also screenshots/deliver/20261207-224309`):
  ```
  round 1 cover: played, 12 handed out (12 verified), declared 6: met; 12 uploads, 15 min
  also 20261207-224309: 8 handed out, 16 uploads
  codes: 20 (20 verified, 0 unverified valid)   [20 codes, one per line]
  coverage: 24 of 95 placements missing (71 of 95 wanted held)
  uploads: 28 (cap 750)
  boots: 2 (0 dead)
  stopped: swap over 5 GB before a boot: swap used 5.87 GB before the boot
  tokens, 23:19 to 23:35: 215,109 output, 52,848,746 cache read (opus 5.5 and sonnet 5.5)
  ```
- **Decisions made inside the task:** A code listed in two rounds counts once. A round whose recorded folder is gone (tonight's points into a deleted worktree) is read from the same-named folder under `screenshots/deliver`. The token window is the night's start to its stop time (or `until` if still running). Coverage counts only the night's own codes against the search's wanted set; `--no-coverage` skips the 35 s search.
- **For the record:** `night.json` stores each round's folder as an absolute path inside the worktree that ran it, so it goes stale once the worktree is removed.
- **Friction:** None.
- **Next:** Main session merges, then runs the report each morning.
