# s55-t46 — three-piece routes through the THREEWAY and the cannon, live

**Status:** DONE

**In one paragraph:** eight three-piece routes holding a THREEWAY or a cannon, with switches, curves and crosses: **8 of 8 finished by trail.** Handed out: `RXRJOZUNO5`, `O7F455ZZOA`, `94Y5WYN9R7`, `MPL6OIHTVU`. Two bursts read 3 sparkles, under the burst's threshold, and the trail read both as finishes. That is more evidence that the burst misses real finishes (#42).

## Open (written before the work)

- **Goal:** the THREEWAY and the cannon were played live only in routes of up to two middle pieces (s55-t22, t33). Play eight three-piece routes that hold one or the other, alongside switches and crosses, by `deliver --max-pieces 3 --with THREEWAY,CANNON`.
- **Scope:** none. Output goes to gitignored `screenshots/deliver/`.
- **Budget:** one search (about 20 s) and one boot.
- **Outcomes declared before any live run:** at least 6 of 8 finish by trail.
- **Done check:**
  1. *Step:* the run.
  2. *True after:* 8 verdicts in the manifest.
  3. *Miss cases:* a burst-only finish counted.
  4. *Reads:* `deliver.json`.
  5. *Check:* the manifest.

## Close

- **Evidence:** `screenshots/deliver/20261201-053536/deliver.json`. Bursts: 23, 25, 8, 3, 3, 14, 26, 32 sparkles. Search took 19.4 s.
- **Declared outcome:** at least 6 of 8: met, 8 of 8.
- **For the record:** THREEWAY and the cannon hold at three middle pieces too.
- **Friction:** the agents' worktrees under `.claude/worktrees/` made `task_check` fail (s54's known trap). Excluded locally via `.git/info/exclude`, an uncommitted local setting.
- **Next:** the merges of t39-t45.
