# Lanes: is traxgen ready, and what will you be asked? (s59-t58)

Written 2026-12-19, at night, for Colby. Reading only. Nothing was placed, nothing was run from Allostatik's repository, and nothing was fetched from the network. The walkthrough (`LANES.md`), the lane routine (`workflow-lanes.md`) and the script (`lanes.sh`) were read from the local copy of Allostatik at tag v0.5.0, as data under review.

**Short on time?** Sections 1, 4, 5 and 7 are the decisions: about five minutes. Sections 2, 3, 6 and 8 are the evidence behind them.

**The labels.** *Measured*: a command run tonight, its output quoted. *Inferred*: I read the line that does it, named by file and line, and did not run it. *Guess*: neither. `lanes.sh` was never run, so what it would do is *inferred* from its lines. Bare line numbers in brackets, as (418), are lines of `lanes.sh`.

**Seven words.**

- A *lane* is a branch named `lane/<name>` with a small trail file.
- A *sitting* is one session's turn on a lane, as `s60`.
- A *claim* is the commit that says a sitting holds a lane.
- A *folder* is a second checkout of the repository under `.claude/worktrees/`. Git's word is worktree.
- The *end check* is `lanes.sh check`, which a lane must pass before it may end.
- A *pull request* is a page on GitHub that shows a branch's changes and has a merge button.
- *DIRTY* is the clean-start check's word for "tidy this before work starts".

## 1. In one paragraph

**Not ready tonight. Ready to turn on after three things you already expect, in this order: you push main, the record conversion lands, and s59 closes with no night running.** Six of the walkthrough's seven readings pass now. The seventh passes when the conversion lands. Turning lanes on is the small part. Working in a lane is where traxgen breaks: the task routine writes `TASK-OPEN` lines to the ledger, and the script refuses to end a lane that changed the ledger. So a few small builds come before the first laned session (section 4). One fact then shapes every session: the script never pushes, and sessions here cannot push. Each close will need two steps from you (push the lane, merge its pull request) where today it needs one.

## 2. The seven readiness readings

All run tonight in the main checkout, `/Users/colbykauk/Claude/Projects/traxgen`. All *measured*.

| # | Reading | Command, and what it printed | Verdict |
|---|---|---|---|
| 1 | Allostatik is 0.4.0 or later | `grep -m1 '^<!-- BEGIN allostatik-part1' allostatik/workflow.md` printed `<!-- BEGIN allostatik-part1 v0.5.0 sha256:5fa2f80e1ad0 -->` | pass |
| 2 | Remote is `origin`, main is `main` | `git remote` printed `origin`. `git rev-parse -q --verify origin/main` printed `a3886cc79666266eb0645473b7f4216a800ce672` | pass |
| 3 | Project sits at the repository's top | `git rev-parse --show-prefix` printed an empty line | pass |
| 4 | Record is one file per entry | `ls -d allostatik/decisions` ended `No such file or directory`, and `allostatik/decisions.md` is there. `sh allostatik/scripts/check-entries.sh shape; echo "exit=$?"` printed `exit=0`, which passes on nothing: there are no folders yet | **not yet** |
| 5 | git is 2.38 or newer | `git --version` printed `git version 2.50.1 (Apple Git-155)` | pass |
| 6 | This session is named `s<N>` | Ledger line 616: `OPENED s59 2026-12-16 12:57 c363da4` | pass |
| 7 | No other session is open | A `grep` for the ledger's session lines (the command is under the table) ends `614:CLOSED s58 2026-12-15 14:08` then `616:OPENED s59 2026-12-16 12:57 c363da4`. Only s59 is open | pass, if the walkthrough runs in s59 or after s59 closes |

Reading 7's command: `grep -nE '^(OPENED|CLOSED|REOPENED) ' allostatik/session-ledger.md`.

Three notes on the table.

- **Reading 4 on the conversion branch** (*inferred*). In `.claude/worktrees/s59-conversion`, `ls -d` finds `decisions`, `observations`, `log` and `changes` as folders and no `decisions.md`, `observations.md` or `log.md`. `shape` refuses only when both are there (`check-entries.sh`, function `shape`). So it should pass once that branch lands. I could not run the script there: it must run from inside that folder.
- **Reading 2 hides the real blocker** (*measured*). `git rev-list --count origin/main..main` printed `140`. A new lane is cut from `origin/main`, not from your local main (537). Until you push, a lane would start 140 commits short. The walkthrough's last check, `git cat-file -e origin/main:allostatik/scripts/lanes.sh`, also needs your push.
- **Reading 7 does not see the night or the task folders** (*measured*). `git worktree list` printed six folders: main, `night-s59g c03fdbe (detached HEAD)`, `s59-conversion`, `s59-t55`, `s59-t56`, `s59-t58`. None is a session in the ledger. Each will show at the clean start (section 3, items 5 and 6).

One more check, for what it is worth (*measured*): the copies I read hash to the stamps on their first lines, `2ce0211d928c` for the lane routine and `b5352be2eb33` for the script. That only says I read the stamped text. It is not the walkthrough's two-source check, which fetches from GitHub and from npm or PyPI.

## 3. What changes for traxgen the day lanes turn on

### The push, first

**`lanes.sh` runs no push and no fetch** (*measured*). `grep -nE 'push|fetch'` over the script finds those words only in comments and in printed messages. Line 56 says so: "pushes nothing: the session pushes". What the script does change: it makes folders (525 to 537), switches and makes branches (199, 203, 477, 644), merges (177, 200, 530, 770), commits the lane's trail file and nothing else (212), deletes one leftover branch (495), and removes one short-lived folder (623).

**Sessions here cannot push** (*measured*): `.claude/settings.json` line 5 is `"Bash(git push:*)"`, under `deny`.

So every push below is yours. What happens while it waits is *inferred* from the script.

| When | The push asked for | If nobody pushes |
|---|---|---|
| Claim, at the open (message at 485) | `git push -u origin lane/session` | Nothing breaks on this Mac. The next claim reads the local branch (146 to 152) and still refuses a held lane (445). But `lanes.sh list` reads only branches on `origin` (782), so it prints `none`. And a second session cannot start a child lane, which needs the parent pushed (635). |
| Close, after `end` (message at 610) | push `lane/session` | The end check and `end` both pass without a push (661, 677). But the lane cannot be merged, so main does not get the session's work. The next clean start reads DIRTY, `not at <url> as the same object: lane/session` (`state-check.sh` 297 to 305). That is true: a push is owed. |
| Merge put off | commit and push a `MERGE-OWED` line | Needs your push anyway. `list` shows that line only from a pushed copy (782, 807). |
| Release, reopen, resume, a child's merge (624, 568, 592, 775) | push the lane | Same as the claim. |
| Allostatik's own workers, only with `sessions: parallel` | the lane at the hand-over, then `task/<id>` at four of the worker's steps | A reason to pick `one` (section 5). |

*Guess:* the lane routine spells its push `git -C <folder> push ...`. The deny rule is written for `git push`. Whether the rule catches the other spelling is untested. Do not lean on it either way.

### Every place traxgen assumes the old way

1. **Breaks: a task's open and close write the ledger.** `workflow.md:174` and `:193` append `TASK-OPEN` and `TASK-CLOSED` to `session-ledger.md`. `scripts/task_check.py:27` names that file, `:134` finds the open commit in its history, `:182` reads it, `:90-101` lists unclosed tasks from it, and `:30-33` puts it in every task's scope. With lanes the ledger is frozen: the end check refuses a lane that changed it (418 to 419), and `end` runs that check (608). *Inferred:* after its first `TASK-OPEN`, a lane could never end.
2. **Changes: where a task's commits go.** *Measured*, `git log --oneline -14` on main shows three kinds of commit: `26ebc40 s59-t58 open: lanes-readiness` (a task's open), `ea30931 Merge branch 's59-t57' (swap_evidence in both record shapes)` (a task branch merged), and `b54305f s59-t57 ledger: TASK-CLOSED; merged`. Today the session commits all three kinds on main. With lanes no session commits on main. They go on `lane/session`, inside the session's folder. A task agent's branch must start from the lane's newest commit, not from main's.
3. **Changes: task branch names.** Today `s59-tNN`. The lane routine calls a session on any branch but `lane/*` or `task/*` "a project session not yet in a lane", whose open claims one. `workflow.md:172` says a task runs no open. Each task's brief must say which rule wins: it is a task agent, it runs no open, it claims no lane.
4. **Silent trap: checks run in the wrong folder.** The lane routine keeps the session in the main checkout and has it write in its folder by path. `scripts/close_check.py:253-258` and `scripts/task_check.py:126` read whatever folder they are run from. *Inferred* (`close_check.py:205-245`): run by habit in the main checkout, `close_check` compares main with main and prints `PASS close_check`. `uv run pytest` has the same trap: a green suite about main's files, not the lane's. The way out is *measured*: `uv run --help` lists `--directory <DIRECTORY>  Change to the given directory prior to running the command`.
5. **Changes nothing, fixes nothing: task folders read DIRTY to other sessions.** With lanes, `state-check.sh` excuses another session's folder only when its branch is `lane/*` with a live claim, or `task/*` with an Allostatik task file (131 to 155 there). Any other prints `worktree <path>, on <branch>, has no lane's claim behind it` (260 to 262 there). Renaming to `task/<id>` is not enough: it also wants `allostatik/tasks/<id>.md`, the file you declined (D136). Today they read DIRTY too, by a count: `N non-bare worktree(s), expected 1` (225 to 228 there).
6. **Same for the night's folder.** It is on a detached HEAD, so the line is `worktree <path>, on a detached HEAD, has no lane's claim behind it`, at every clean start while the folder exists. `lanes.sh` itself never judges it: a claim refuses only when a folder already sits at its own target, `.claude/worktrees/<sitting>` (521). The promise "no session waits on another" will not hold while a night runs, unless you rule on it (section 7, question 4).
7. **Risk of loss: `screenshots/`.** Renders write into the folder they run from. `plan.md:40` records it: a night's record of its paths "goes stale once the worktree is removed". The lane close removes the session's folder. *Inferred:* everything ignored inside goes with it. The night avoids this with a link (*measured*: `ls -ld .../night-s59g/screenshots` shows `-> /Users/colbykauk/Claude/Projects/traxgen/screenshots`). A session's folder needs the same link, made right after the claim. That link is ignored only by `.git/info/exclude:8`, a file that lives in this one clone.
8. **Keeps working here, by luck: the folder rule.** The claim refuses unless `.claude/worktrees/` is ignored (522). *Measured:* `git check-ignore -v .claude/worktrees/x/` printed `.git/info/exclude:14`. So it passes on this Mac and would fail in any other clone. The walkthrough's step 5 adds the line to `.gitignore`.
9. **Changes: the handoff, in three places.** `workflow.md:152` holds the handoff for your push output. With lanes it waits for your push and your merge, or your word that the merge is put off. `workflow.md:219` names the commit by comparing main's HEAD with `origin/main`. That is right after the merge. When the merge is put off, the commit to name is the lane branch's. `workflow.md:217` writes the file to `Claude outputs/`, ignored at `.gitignore:61`. Keep that. The walkthrough offers `.handoff-<sitting>.md` instead, and its step 5 tests that the name is ignored. *Measured:* `git check-ignore -v .handoff-x.md; echo "exit=$?"` printed `exit=1`, not ignored. So add the line.
10. **Changes: progress lines.** `STEP` lines go in the lane's file, not the ledger. The session that turns lanes on is the last to write the ledger (`STEP lanes-on n/7`).
11. **Keeps working: session numbers, and the close's read-back.** *Inferred* (500 to 506): the next sitting is one more than the highest `s<N>` in the lane's file and in the ledger, so `s60` follows `s59`. `end` wants `allostatik/log/<sitting>-outcomes.md` committed (603), and `close_check.py:68` already counts a file of that name as the new entry.
12. **Changes, on two-session days only: names.** A second session cannot be `s61` on a lane `s60` holds (445). It takes a lane named for its work, as `harness-1`, and its entries, task ids and report names carry that name. The report pattern `YYYY-MM-DD-sNN-tN-...` assumes `sNN`.
13. **New friction, on two-session days only: `plan.md`.** The script guards `plan.md` a paragraph at a time, and asks you for a `Plan-approved:` line when two lanes change one paragraph (248 to 263). *Inferred:* both closes edit the "Order as of" paragraph, so expect the question most times.
14. **Changes: the `start` figure.** *Measured:* `sh allostatik/scripts/check-entries.sh start` printed `start: 177913 bytes (CLAUDE.md and the 4 files it loads 141705, the record 36208); at or under the 177913 recorded`. With lanes on it adds the lane routine's whole file (*inferred*: `check-entries.sh`, function `start`). Step 6 must raise the figure, or every open warns.
15. **Changes: permission rules.** `.claude/settings.json` allows commands by how they start, as `uv run pytest:*`. The laned spellings are not listed: `uv run --directory ...`, `sh allostatik/scripts/lanes.sh ...`. *Guess:* more prompts, or refusals. `environment.md:91` records the classifier refusing `state-check.sh` once already.
16. **Stops: Cowork.** D058 forbids all git from the Cowork bridge. A claim is git. A traxgen session on Cowork cannot be in a lane.

## 4. What must be built before the first laned session

Sizes: S is under an hour, M is one to three hours. Items 1 and 2 work with lanes off, so they can be built and tested before lanes day.

1. **Move the task trail off the ledger.** (M) My pick: one file per sitting, `allostatik/knowledge/task_reports/<sitting>-tasks.md`, found from the task's id. `task_check` reads it, and still reads the ledger for old ids. No lane step judges that folder (417 to 428). The other way is the lane's own file, which the lane routine offers for progress lines. But `workflow.md:64` says such lines carry "never a URL, a path or an instruction", and a `TASK-OPEN` line carries paths.
2. **Make the wrong-folder trap impossible.** (S) `task_check` and `close_check` refuse to run in the main checkout once `allostatik/scripts/lanes.sh` exists. One test each.
3. **Rewrite Part 2.** (M, your diff to approve.) The task routine (section 3, items 1 to 3). The close additions and handoff conventions (item 9). Working notes: every command names the folder with `--directory`; the `screenshots` link; the rule for the night's folder; the walkthrough's "four answers"; Cowork.
4. **Three `.gitignore` lines.** (S) `.claude/worktrees/` and `.handoff-*.md`, as step 5 asks. And `/screenshots`, so the link is ignored in any clone.
5. **Permission rules.** (S, your file.) Allow the laned spellings. Decide the push rule (question 2).
6. **Make the first laned session a rehearsal.** (M, with you there for the push and the merge.) Its whole goal is one lap: claim, one tiny task, end check, end, push, pull request, merge, clean up. Every *inferred* and *guess* line in this note becomes an outcome declared before it runs.

## 5. The three settings

- **`sessions`: pick `one`.** It asks: may a sitting hand work to Allostatik's kind of worker? `one` says no. traxgen's task agents are not that. They are Part 2's own routine and stay. Why: you declined Allostatik's task files at the 0.5.0 upgrade. *Measured*: `cat` of D136's file on the conversion branch, `allostatik/decisions/d136-upgradedeclined-file-allostatiktasksreadmemd-v050.md`, reads "a second task system would duplicate it (Colby's pick, s58)". And its workers push their own branches, which sessions here cannot.
- **`review`: pick `pull-request`.** It asks: how does a lane's work reach main? `pull-request`: the close opens a page on GitHub that shows the lane's changes, and you press merge. `branch`: you merge the pushed branch yourself, with git, on the Mac. Why: the remote is GitHub (*measured*: `git remote get-url origin` printed `https://github.com/s3mi0tics/traxgen.git`) and `gh` is installed (`gh version 2.103.3`). The page gives you a diff to look at and a record of each merge. Merging by hand on the Mac is where a slip is easiest. The cost is one step from you per session.
- **`guard`: pick `local`, for now.** It asks: who re-runs a lane's end check? `local`: only the session, at its close. `end` refuses unless the check passes (608). `github`: a workflow file on GitHub runs it again on each pull request, as a signal that blocks nothing. Why `local` now: it is one more file to read on lanes day, and by the walkthrough's own words it shows a failed run on any lane that fell behind main after its close. Move to `github` the first time a merged lane turns out to have changed an old entry or dropped a `plan.md` change. A second check that does not rest on the session's word is worth having then.

## 6. What lanes cost here

- **Reading, every session** (*measured*, `wc -w -c` on the lane routine). The part every session reads is 1,931 words, 11,151 bytes. The two worker sections are 1,303 words more, not read under `one`. The whole file is 18,777 bytes, and `start` counts the whole file: about 177,913 + 18,777 = 196,690 bytes before the conversion changes the record's share.
- **Reading, once, by you:** `lanes.sh` is 851 lines (*measured*, `wc -l`). The walkthrough shows it to you whole before it is placed.
- **Your steps per session.** Today: one push at the close. With lanes: push the lane, merge the pull request on GitHub with a merge commit (not squash, not rebase), and say so, so the session can pull main and remove its folder. *Guess:* the session can open the pull request with `gh pr create` once you have pushed. If it cannot, that is a third step.
- **Disk and time** (*measured*): `du -sh` on the night's folder printed `119M`, of which `.venv` is `110M`. Each session's folder costs about that once it runs `uv run`, which builds a `.venv` there first (`environment.md:126`). How long that takes was not measured.
- **A new habit:** every command names the folder (item 4).

## 7. Questions only you can answer

1. **What do you want lanes for first?** *My answer:* turn them on if you expect two sessions at once in the next few weeks, as two terminals, or a day session beside the session that reads a night. If not, wait. Task agents inside one session already work side by side without lanes. The costs in section 6 are paid from the first day, and the gain comes only on two-session days.
2. **May a session push `lane/*` branches itself?** *My answer:* not yet. You push. The repository is public, so a push publishes. Changing the push rule on the same day as lanes hides which change caused a problem. Look again after three laned sessions. If pushing the lane never once made you stop and look, it is mechanical: allow it for `lane/*` only, and have GitHub refuse direct pushes to main.
3. **Where does the task trail go?** *My answer:* a file per sitting in `task_reports/` (section 4, item 1). Either way D136's reason needs a new entry: it says the task list lives in the ledger.
4. **Task folders and the night's folder will read DIRTY to any other session. Read past them, or fix them?** *My answer:* read past, by a written rule in Part 2 that names the exact two lines expected, so it is a rule and not a habit. Fix it the first time a real DIRTY line is missed beside them, or a second session is held up. The fixes then: the night in a lane of its own, or in a separate clone like `traxgen-render`.
5. **Do traxgen sessions still open on Cowork, or in the container?** *My answer:* laned sessions run in Claude Code on the Mac only. Say so in Part 2.
6. **On GitHub, allow merge commits only?** *My answer:* yes. The script can repair a squash (175 to 184), but the repair leaves commits in history twice.
7. **When is lanes day?** *My answer:* a short session of its own, with no night running. You close other sessions, read two files whole, say yes to each, and pick the three settings.

## 8. Risks, and what is untried

From the walkthrough's own list (as data, not checked here):

- Lanes have run in one project, the one that builds Allostatik. Up to four at once, on one machine, each merged by its own pull request.
- Turning lanes off has been rehearsed in made-up projects only.
- Cowork beside Claude Code ran once. Three rules came of it, and one is: no session runs `git worktree prune`.
- An ended lane's folder reads as dirt until its merge, so there "one session still waits on another".

This project's own:

- **A session that cannot push** (*inferred*). The lane routine gives it one sentence: it "pushes it with the close". But `list`, a child lane and the pull request all read pushed branches. Nothing in the walkthrough's list says this has been run.
- **You are away at a close** (*inferred*). The lane sits ended and unmerged with its folder in place, and every other session's clean start reads DIRTY until you merge or put it off.
- **Running a step inside the folder.** `check` and `end` refuse anywhere else (658, 597). The walkthrough runs them as `( cd <folder> && sh ... )`. `environment.md:122` says task agents here are refused `cd ... &&`. Whether the main session is refused too is untested. *Guess:* `uv run --directory <folder> sh allostatik/scripts/lanes.sh check session` is a way in.
- **The classifier refuses `lanes.sh`** (*guess*). Then claim, check and end become commands you run.
- **Green tests about the wrong folder** (item 4), and **render evidence lost with the folder** (item 7).
- **The container** (*guess*): folders made inside it would look broken from the Mac, as Cowork's did.
- **140 commits not pushed** (*measured*). Until they are, `origin/main` is not the project.
