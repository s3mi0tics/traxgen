# s58-t50 — race_result reads any race manifest

**Status:** DONE

**In one paragraph:** `race_result` takes `--manifest PATH`, so the race-search boards can be read after the live run. The default is unchanged and the old tests pass.

## Open (written before the work)

- **Goal:** `race_result` reads only `screenshots/race/race.json`, so it cannot read s58-t44's race-search boards; give it `--manifest PATH` so tonight's live race run can be read.
- **Scope:** `scripts/race_result.py`, `tests/test_race_result.py`.
- **Budget:** 30 minutes, no renders.
- **Done check:**
  1. *Step:* add `--manifest`, defaulting to today's path, and read rows the way `board_lanes` already lays them out.
  2. *True after:* `race_result --manifest screenshots/race_search/race_search.json` prints each board, or says it has not been played and how to play it.
  3. *Miss cases:* the default path changed; a row field read under a different name in the new manifest; s58-t29's readings changed.
  4. *Reads:* `screenshots/race_search/race_search.json`, `screenshots/race/race.json`, the tests.
  5. *Check:* a test reads a race-search row through `--manifest`, and the existing tests still pass unchanged.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** `race_result` now takes `--manifest PATH`. Without it, it reads `race/race.json` as before. A race-search row has the same fields `board_lanes` reads, so no row code changed.
- **What changed:** `scripts/race_result.py` (the flag, a usage line, and the hash message now names the manifest it came from); `tests/test_race_result.py` (three new tests).
- **Evidence:** `uv run python -m scripts.task_check s58-t50` said: `s58-t50: in scope -- 2 files changed since open commit 3db79e9, all declared`. `affected_tests`: 76 passed, old tests unchanged. Ruff clean. Real run: `uv run python -m scripts.race_result --manifest screenshots/race_search/race_search.json` printed all four boards, each with "no runs on disk yet; play it with: ... --link --runs 3 <code>".
- **Decisions made inside the task:** A race-search board has no solo runs, so the solo line says "unread (no solo run on disk)" for each route; I left that as is.
- **For the record:** `race_result --manifest screenshots/race_search/race_search.json` reads s58-t44's boards. After tonight's play, the codes are 3E67PCMAGD, K3OVXQHUT2, ALUF2MWTKB and the control SA2MGV89RR.
- **Friction:** The worktree refuses heredocs, so the tests went in with the Edit tool.
- **Next:** After the live run, read the boards with the command above.
