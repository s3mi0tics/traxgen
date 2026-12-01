# s55-t63 — A live showcase of s55-t55's kind-spread picks at depth 3.

**Status:** DONE

**In one paragraph:** with s55-t55's kind-spread sampler, `deliver --max-pieces 3` picked 8 routes across curves, crosses, switches with a THREEWAY, and switches with a cannon. **8 of 8 finished by trail.** Handed out: `OA59BR6E6Y`, `5RQ7ODFG6K`, `6AER7OQ9RW`, `ZER2H2P77W`. Three bursts were weak (5, 1 and 2 sparkles; one said not finished): the trail again caught finishes the burst missed. This run is also the first with s55-t59's recorded tap and frame times.

## Open (written before the work)

- **Goal:** `deliver --count 4 --candidates 8 --max-pieces 3` with picks spread over pads and kinds.
- **Scope:** none.
- **Budget:** one boot.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* 8 verdicts.
  3. *Miss cases:* a claim without evidence; a file outside scope touched; for live runs, a burst-only finish counted.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** at least 6 of 8 finish by trail (s55-t55's suggestion).

## Close

- **Evidence:** `screenshots/deliver/20261201-061625/deliver.json`. Bursts: 33, 5, 1, 28, 14, 33, 27, 2 (not_finished).
- **Declared outcome:** at least 6 of 8: met, 8 of 8.
- **For the record:** deliver's picks now vary in kind (D122 amendment, s55-t55).
- **Scope check:** `s55-t63: OUT OF SCOPE -- 2 of 5 changed files are not this task's: tests/test_trail.py, traxgen/trail.py`. Both arrived through the merge of s55-t60, which landed after this task's open commit; they are in t60's declared scope and passed t60's own check in its worktree. This task changed no file outside the ledger and its report. `task_check` counts everything changed since a task's open commit, merges included, so a task opened before a parallel task's merge cannot pass it. Closed with that explanation rather than hidden (#89, candidate).
