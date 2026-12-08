# s58-t55 — what waits for Colby: one page

**Status:** DONE

**In one paragraph:** The page is `allostatik/knowledge/docs/s58-decisions-for-colby.md`. It holds ten decisions, ordered by how much they matter to an unattended night, each with what a yes changes, its cost, its numbers and their reports, and a pick with its price. All six unmerged branches are in it. Writing it turned up two things the branch reports do not say. Merging `s58-t20` alone makes the night runner file a real level-miss alarm as a dead boot. Merging `s58-t16` brings back two imports of `STANDARD_SQUARE` from `traxgen.plates`, which no longer has it.

## Open (written before the work)
- **Goal:** One page Colby can decide from in the morning: every unmerged branch and every open question tonight raised, each with what it changes, what it costs, the evidence, and a recommended yes or no.
- **Scope:** `allostatik/knowledge/docs/s58-decisions-for-colby.md`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* read every s58 task report and the branches `s58-t16`, `s58-t20`, `s58-t42` (+ `s58-t42-followups`), `s58-t45`, `s58-t48`; list each decision in plain words.
  2. *True after:* each item says what changes if he says yes, what it costs, the numbers behind it with the report that holds them, and a pick; the swap-rule options (s58-t24) and #44 (s58-t6) are included.
  3. *Miss cases:* an unmerged branch left off; a number not traceable to a report; a pick with no price.
  4. *Reads:* `allostatik/knowledge/task_reports/2026-12-0[78]-s58-*.md`, `git branch --list 's58-*'`, `git log main..<branch>`.
  5. *Check:* every branch not merged into main appears, and every number names its report.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - I read every s58 report on main (t1 to t54), D132 and D134, the two proposal docs (`swap-rule-evidence.md`, `hidden-goal-miss-proposal.md`), and the closed reports and diff stats of the six branches `git branch --no-merged main --list 's58-*'` lists: `s58-t16`, `s58-t20`, `s58-t42`, `s58-t42-followups`, `s58-t45`, `s58-t48`.
  - I read block B's live record at 01:05 and 01:10: round 1 dead at 5.76 GB swap, round 2 dead at 7.28 GB, round 3 clean at 6.86 GB with 8 codes handed out, all verified.
  - I ran three checks the decisions depend on, read-only:
    1. `git merge-tree --write-tree --name-only main <branch>` for each branch. All six merge into main as text. `s58-t16` and `s58-t42-followups` conflict with each other in `tests/test_audit_checker_corpus.py`.
    2. `git grep` on the main plus `s58-t16` merged tree: `scripts/audit_checker_corpus.py:428` and `tests/test_track_graph.py:974` import `STANDARD_SQUARE` from `traxgen.plates`.
    3. A scratch script (`e6_under_t45.py` in the session scratchpad) scored `E6YBPSFZ9B` under s58-t6's three rules with main's `trail.py` and with `s58-t45`'s. Options 2 and 3 verify it under both, at frame 1, 120 of 132 new pixels in the goal.
  - I read `night.py`'s `grader_alarm` and `read_deliver` beside `s58-t20`'s `deliver.py` diff. `grader_alarm` reads only `control` and `planted_miss`, so a failed `planted_level_miss` alone gives `DEAD_BOOT`.
  - With block B's three boots added to s58-t24's 27, `scripts.swap_evidence.fisher_p` gives p = 0.28 at the 5 GB line (8 dead of 16 above, 4 of 14 below). It reproduces s58-t24's 0.44 on the 27.
- **What changed:** `allostatik/knowledge/docs/s58-decisions-for-colby.md` (new) and this report.
- **Evidence:** `s58-t55: in scope -- 2 files changed since open commit ee32289, all declared`. Every number on the page names a task report, block B's `night.json` or log, or one of the three checks above.
- **Decisions made inside the task:**
  - Order: the swap stop first, since it decides whether a night runs at all. Then the grader, the labels (s58-t45, #47, #44), the rules that change nothing deliver hands out today (s58-t16, s58-t42), the switch guard, race mode and #46.
  - #47 is moot on main tonight and live again if `s58-t45` merges. The page says so in section 4 rather than calling it closed.
  - I put s58-t2's reading of D132 (dead boot against grader alarm) under the grader section, because the `s58-t20` gap is the same question.
  - I corrected s58-t24's price for option 2. Its 10 to 30 minutes came from probe boots. Tonight's dead deliver rounds took 20 to 28 minutes each, so three cost about 1 to 1.5 hours.
  - `s58-t56` and `s58-t58` had no commits when the page was written, so they are listed as still building, not as decisions.
- **For the record:**
  - `s58-t20` must merge with a change to `night.py`'s `grader_alarm` that also reads `planted_level_miss`. Without it, a level miss handed out is filed as a dead boot: no code goes out, but the night stops after three rounds instead of one, and the report says "dead boots".
  - Merging `s58-t16` needs the s58-t41 fix again: its new `scripts/audit_checker_corpus.py:428` and `tests/test_track_graph.py:974` import `STANDARD_SQUARE` from `traxgen.plates`.
  - Merge `s58-t16` before `s58-t42-followups`. They conflict in `tests/test_audit_checker_corpus.py`.
  - Block B under the 10 GB exception: two dead boots at 5.76 and 7.28 GB with 61 and 65% memory free (adb timeouts on force-stop and launch), then a clean boot at 6.86 GB that handed out 8 of 8 verified. The 5 to 10 GB band now holds 4 boots and 3 dead. These rows belong in `scripts/swap_evidence.py`'s table.
  - s58-t6's option 2 and `s58-t45` do not undo each other on `E6YBPSFZ9B`.
- **Friction:** none. The block B log changed while the page was written, so section 1 names the time it was read.
- **Next:** Colby decides from the page. Each yes is one merge task. Sections 2 and 6 each carry a fix the merge must include.
