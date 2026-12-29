# What the load-cut playbook did not tell me (traxgen, s61)

For Colby to carry to the Allostatik project. Each item is something s61 had to work out while running `~/Claude/Projects/personal-layer/playbooks/load-cut.md` on traxgen's own text, on 2026-12-28. traxgen sessions do not edit that file.

## Measuring

1. **The project's own size check and the tool's real load are two different counts.** `check-entries.sh start` counts `CLAUDE.md`, the four files it imports and the record's index. Claude Code also loads the global `CLAUDE.md` and the top of its memory notes, which the check leaves out. The index is not loaded at all: the open reads it by a command. The playbook says "count what is really read" and gives the comment case only. It could say: list what the tool loads by itself, what a routine reads at the open, and what the size check counts, and expect three different lists.
2. **Part of the biggest file was not the project's to cut.** About 23,000 bytes of `workflow.md` are Allostatik's stamped Part 1. The playbook does not say what to do with text you can measure but may not change. Here: leave it, and report the figure upstream.
3. **A measuring script was the first lever.** A per-section and per-bullet byte count found the big parts in one run. The playbook says to measure and gives no shape for it.

## Sorting

4. **"Move it word for word" has no rule for a list that mixes done and live items.** `plan.md`'s numbered items held a title, months of dated history and, somewhere inside, what is left. A pure move of the history would have left sentences cut in half. What worked: move every item whole to the parked page, and keep in view a short line made of the old item's own words. That short line is a second copy, so the parked section says what it copies and when.
5. **A page for other surfaces has a reader problem the six places do not name.** Notes about Cowork load on Claude Code, where they are never used. But two of them guard the first command of the open on Cowork, and a pointer comes too late there. The rule "ask in whose view" covers it only if you already think of the surface as a reader.
6. **A pointer for a standing procedure must carry the procedure's own trigger.** The note "the adversarial panel is standing procedure here" had no moment in it. Moved behind "read this before a panel", it would never fire, since nothing would start a panel. The pointer had to keep "before you commit finished code".
7. **Sections of a template file keep their headings.** Allostatik's routines say "see *Closing-protocol additions* (Part 2)". The heading has to stay where it is, with the pointer under it, or the upstream routine points at nothing.

## Testing on a copy

8. **Where the copy sits matters.** Claude Code loads `CLAUDE.md` from the working folder and from the folders above it. A worktree inside the repo would load the old text and the new together. The copies went outside the repo, in folders with no instruction file above them.
9. **The playbook does not say how to start a fresh session on a copy.** What worked: `claude -p "<prompt>" --output-format stream-json --verbose --allowedTools Read Grep Glob`, run with the copy as the working folder. The transcript then shows which files the session opened, with no need to ask it.
10. **A project whose instructions say "your first reply is the session open" turns every test session into an open.** Each situation had to say the open had run and the goal was approved. That is a hint about state, not about where to look, but it is a hint.
11. **A session that may only read says what it would do.** The playbook's tests watched what sessions did. On a project with a device and a ledger, letting test sessions act would have cost renders and written to shared files. The pass mark says so as a limit.
12. **Folder names can unblind the grader.** The two copies needed names that do not say old or new, and the grader gets the final answers only, since a list of opened files gives the copy away.
13. **The project's own checks fail on a copy for reasons that are not faults.** `session-check.sh open` on the trial copy failed `clean` and `fresh`, because a second worktree and an open session are what a trial is. The imports, placeholder and stamp checks passed, and those are the ones that judge the moves.

## Landing

14. **The project had a rule about who may write the files being cut.** Here only the session close writes `plan.md` and `environment.md`, and a task's scope check fails on either. The playbook assumes the person cutting may edit the text. The trial ran as a task on a branch that is never merged; the landing is the close's.
15. **A move script that can run by row** lets the person say yes to one row and no to another without a second build. The playbook says to ask for each cut by name and gives no way to build that.

_More is added below as the test and the reader report come in._
