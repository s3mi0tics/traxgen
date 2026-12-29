# s61-t1 — the load cut, tried on a copy

**Status:** DONE

**In one paragraph:** Rows A to I of the load cut were built on a copy as word-for-word moves, read by two fresh readers and tested in fresh sessions against main. The copy took four builds. On the fourth, the five project files load 67,816 bytes against main's 136,081, a fresh session's first call is about 47,460 tokens against 73,218, and every row passes the pass mark, with one mark against rows A and B that turned out to be the marking list's own stale line. Nothing has landed on main: each row waits for Colby's yes by name.

## Open (written before the work)

- **Goal:** Build rows A to I of the s61 load cut on a copy, and find out whether fresh sessions do as well on the copy as on main.
- **Scope:** `allostatik/knowledge/docs/s61-load-cut/` (the pass mark, the situations, the scripts, the results, the list of what the playbook did not say). The copy itself is branch `s61-trial`, in a worktree outside the repo; it is never merged by this task.
- **Budget:** one usage window; at most four fresh sessions at a time; two tries of each situation on each copy.
- **Done check:**
  1. *Step:* the trial and its test.
  2. *True after:* branch `s61-trial` holds rows A to I as moves; a sentence check ran over old and new; each situation ran on both copies; a blind grader scored them against the pass mark saved before the first run; a fresh reader answered "what worked before and works worse now?".
  3. *Miss cases:* the pass mark was written or changed after a run; a moved sentence stands nowhere in the copy; the grader knew which copy it read; a situation told the session where to look; the fresh reader was the one who built the copy.
  4. *Reads:* the commit that adds `s61-load-cut/pass-mark.md`, against the times in `results/`; `sentence-check.txt`; the saved transcripts; the grader's verdicts with their quotes.
  5. *Check:* `git log` shows `pass-mark.md` committed before any file in `results/` exists, `sentence-check.txt` names every sentence that left with no home (none unlisted), and each row's verdict quotes a transcript.
- **Outcomes declared before any live run:** in `s61-load-cut/pass-mark.md`.

## Close

- **What happened:** The pass mark and eight situations were committed first (`3daa797`, 21:12). The first run of 32 sessions was void, for two faults of the lead's: the copies held the answer key, and they sat under the temp folder, where Claude Code loads no project instructions. The copies were rebuilt beside the repo from `9b76433`. A fresh reader read the first build and reported 14 findings; the second build answered them. The clean run failed rows I, E and C: 5 of 6 new-copy sessions expected a trail reading the control cannot give, because four lines that said so had left view through the tool lists and the plan's history. The third build put the fact on the render page and passed its re-test. A second reader read the third build and found four more facts filed away from their moment, a false sentence of the lead's, and a stop rule cut short. The fourth build fixed those and passed a full run.
- **What changed:** only `allostatik/knowledge/docs/s61-load-cut/` on main. The copy is branch `s61-trial-clean` (the name in the scope line, `s61-trial`, was the first build's and was deleted), in a worktree at `~/Claude/Projects/traxgen-s61-m2`, with the old copy at `~/Claude/Projects/traxgen-s61-k7`. Both worktrees are removed at the landing or the close.
- **Evidence:** `s61-t1: in scope -- 142 files changed since open commit 709cc52, all declared`. `pass-mark.md` has one commit, `3daa797`, before any run. `sentence-check.txt`: 482 lines checked, 0 missing, 7 kept lines matching their page. `results/RESULT.md` gives each row's mark; each verdict file quotes its answers. Runs counted: 70 sessions on clean copies, none tainted.
- **Decisions made inside the task:**
  - The trial ran on copies beside the repo, not in the scratch folder, after a probe showed the scratch copies loaded no project text.
  - A situation whose premise was false (`task`) was replaced by `task2` with the same marking list, and the swap is in `results/NOTE-after-the-clean-run.md`.
  - Extra tries were run as evidence beside the mark, never to undo a fail.
  - The page for a render states one new fact and quotes two old ones; a claim about the `label:` line was left out because the lead had not run it.
  - Testing stopped after the fourth build's full run passed.
- **For the record:**
  - A decision, on Colby's yes: which rows land, and the new `start` figure.
  - An observation: a fact can leave view through rows that are not about it; the line check and the pointers passed while sessions did worse, and only the test with a wrong-statement rule saw it.
  - An observation: a headless session under the temp folder loads no project instructions, and a worktree inside the repo loads the repo's too.
  - `plan.md`: item 16's "Left" is stale (campaigns already pass `by_link=True`, s59-t20, t21; what is left is the first live sweep on links). The *Named, not fixed (s58)* line about `tests/test_frame_stability.py` is stale too. Item 7 is finished on both halves and not struck through.
  - `environment.md` or `tools.md`: the test's own tools, `run_test.py`, `grade_join.py`, `sentence_check.py`, `apply_moves.py` and `rows_report.py`, all under `knowledge/docs/s61-load-cut/`.
- **Friction:**
  - The task routine says only the session close writes `plan.md` and `environment.md`. A load cut edits both, so its landing cannot be a task. The trial had to be a branch that is never merged.
  - The scope line named a branch (`s61-trial`) that was later rebuilt under another name. A scope line holds files, and a branch name in it went stale within the hour.
  - The lead spent a quarter of a usage window on a void run because no probe checked that a copy loads its own start.
- **Next:** Colby's yes or no, row by row. Then a small code task (the three new pages join `CLOSE_ONLY` and `ENTRIES_CANONICAL`, and the kept-copies check joins the close's check), and the move script run on main as the close's first write.
