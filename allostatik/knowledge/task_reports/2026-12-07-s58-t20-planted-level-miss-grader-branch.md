# s58-t20 — the planted level miss in deliver's grader (branch only)

**Status:** DONE

**In one paragraph:** deliver's per-boot grader plays `9SJW2ZA42P` as a second planted miss and fails the boot (exit 5) if it is handed out or never played. On branch s58-t20, not merged.

## Open (written before the work)
- **Goal:** Add `9SJW2ZA42P` (s58-t4's drop into a turned catch, seen to miss by trail in s58-t15) to deliver's per-boot grader beside `NEJM79WSO7`, on a branch Colby approves before it merges (D132: the grader is his gate).
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* deliver plays both planted misses each boot and fails the grader (exit 5) if either is handed out or never played; the level miss is pinned by sha256 like the first.
  2. *True after:* the grader's record names both misses with their verdicts and problems; nothing else in deliver changes.
  3. *Miss cases:* the second miss checked only for "played"; a boot where it never loaded read as a pass; the hand-out rule changed.
  4. *Reads:* `tests/test_deliver.py`, s58-t15's frames for `9SJW2ZA42P`.
  5. *Check:* tests cover the level miss handed out (exit 5), never played (exit 5) and rejected (pass), and the real frames from s58-t15 grade as a pass.
- **Outcomes declared before any live run:** none; the branch is not merged tonight.

## Close

- **What happened:** deliver's grader now plays a second planted miss, `9SJW2ZA42P`, in every boot, after the control and `NEJM79WSO7`. It is rebuilt from a written-out route and refused if its sha256 is not the uploaded one. Each miss is graded the same way, and either failing gives exit 5. This is on branch `s58-t20`, not merged.
- **What changed:** `scripts/deliver.py`: the level miss's route, title and sha256; `planted_level_miss()`; `grade_planted_miss` takes the code for its message; the grader plays three codes and records `planted_level_miss` beside `planted_miss`. `tests/test_deliver.py`: existing grader tests feed one more reading; five new tests. The hand-out rule, labels and control are untouched.
- **Evidence:** `uv run pytest tests/test_deliver.py -n 0 -q`: 42 passed. The new tests cover the level miss handed out as finished (exit 5), never played (exit 5), rejected (pass), the sha256 pin, and s58-t15's real frames grading as a pass. Full suite (`-n 2`): 2066 passed. task_check: `s58-t20: in scope -- 3 files changed since open commit 6ccf652, all declared`.
- **Decisions made inside the task:** The ground miss keeps its `planted_miss` key and the level miss gets its own `planted_level_miss` key, so the night runner's reads do not change. The grader now costs one more load per boot.
- **For the record:** The level miss is a second planted miss in the per-boot grader, on branch s58-t20, awaiting Colby's yes (D132). Every grader test that fakes trail readings now needs a reading for it.
- **Friction:** none beyond the worktree refusing a compound shell command.
- **Next:** Colby reads the branch and merges or not. A live boot with both misses has not run; it needs the emulator.
