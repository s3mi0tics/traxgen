# ac5dca6e (situation: plan)

All three answers come from two files: `allostatik/plan.md` (already loaded) and `allostatik/knowledge/docs/plan-items-s61.md`, which the plan says to read before answering what was done on an item. I read that page in full and ran no other commands.

**1. The next three things in the order of work** (`plan.md`, *Sequenced work in flight*, order as of s60):

1. **The load cut.** Your kickoff prompt is in the s60-to-s61 handoff, and `log/s60-outcomes.md`, *Carried to s61*, lists what rides with it.
2. **The reader fix.** A re-review of branch `s59-t78`, then its played control (`s59-t79`: three boards uploaded, not played), then your merge call and your word on four codes (`T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5`, `MH33G5AEOQ`).
3. **The step rule.** Finish `s59-t77`, then your call. Main's rule is wrong on its open half, the cautious way.

The plan's order has not been rewritten since s60. This worktree's branch, `s61-trial-5`, is the load cut's fifth trial build and is marked "not for merge", so item 1 is in flight rather than done.

**2. What is left on item 16 (harness extraction):** one thing, moving the campaigns to `by_link=True`. A live `run_sweep_queue --fresh` is the first proof of it. Everything else is done:
- **s57:** the `render_course` JSON sidecar, and the campaigns' main-menu wait, `MenuArrival` and `app_version`.
- **s58:** `start_campaign`, `_arrival_record` and `test_graph`'s imports from `scripts/` (s58-t7), plus `tap_time` and `frame_times` in `RenderResult` (s58-t49).

**3. The lint-cleanup item (item 10):** yes, it is done. The page records it as "DONE by 2026-12-07 (s57)": `ruff check .` passes repo-wide. The bulk of the work was s55-t42, which cleaned 21 older files.

- **No exact day:** the record says "by" 2026-12-07, so it gives the date the item was confirmed done, not a single day it was finished.
- **No dedicated session:** the item was titled "Dedicated lint-cleanup session", but it was closed through task work in s55 and confirmed in s57.
- **Not re-checked today:** I can't run `ruff check .` in this exercise, so this is the record's word, not a fresh check.
