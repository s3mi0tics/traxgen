# s61-t1 — the load cut, tried on a copy

**Status:** OPEN

**In one paragraph:** _written at close_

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

_written at close_
