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

## What the void run taught (added the same evening)

16. **A copy under the temp folder loads no project instructions.** A headless session started in the session's scratch folder loaded the global `CLAUDE.md` and the memory notes, and none of the project's files. Both copies started empty, and 32 sessions were spent before anyone looked. The playbook should say: before the test, ask one fresh session in each copy to name the instruction files it was given.
17. **Measure the first call in tokens.** Each transcript gives the size of the session's first call. That is the load as the tool really sends it, and it showed the fault in item 16 at once: both copies read 23,150. On this project one token is about 2.7 bytes of instruction text, not 3.
18. **The copy must not hold the answer key.** The copies were made after the pass mark and the situations were committed, so both held them, and a search for any word in a situation found the answers. Build copies from a commit before the test files, deny reads of the main repo, and have the runner flag any transcript that names the key.
19. **A test made of moments that need the moved page cannot show a saving.** In those moments the session opens the page, so it costs the same or a little more. The saving is in every other call. The pass mark should say so before the run, or the first result reads as a failure.
20. **Size the test against the usage window.** Thirty-two short sessions took about a quarter of a five-hour window. A second run in the same window could have cut sessions off mid-answer. The rerun waited for the reset.

## What the fresh reader taught

21. **Start the reader before the test, not beside it.** Its repairs changed the copy, so a test already run on the first build would have tested the wrong text. Order: build, reader, repair, test.
22. **Check each trigger for a circle.** "Open this when the open finds a task left open" had the command that finds one inside the page. Ask of every pointer: can the session notice the event without having read the page?
23. **A check keyed on a file's name stops guarding text that leaves the file.** Two scripts here hold the rule "only the close writes `environment.md`" by path. The moved pages fell outside it. When text moves, look for every script, test and error message that names the old file.
24. **A pasted reader gets files from a list.** The claude.ai chat is given a bundle of named files. Moving text out of a listed file takes it from that reader silently, unless the new page joins the list. The playbook's "ask in whose view" names this reader. It does not name the list.
25. **A helper's checkout can predate the cut.** A worktree made from an older commit has the old start and none of the pages, or the new pointers and no pages, depending on which instruction file it is given. Land and push before helpers start, and bring parked branches up to main first.
26. **Word-for-word moves carry their old references.** "See *Working notes*", "`environment.md`, Gotchas", line numbers cited from other notes, and error messages printed by scripts all still point at the old place. A header on each page says where the words went. The fix proper is the reword pass, and the playbook's "move first, reword later" should name this as that pass's first job.
27. **Lower the size ratchet with the cut.** The recorded start figure stayed at the old size, so the moved text could have grown back unseen. And say in the trimmed file where new entries of the moved kind go.
28. **A rule about a rare, irreversible moment hides inside a page about a common one.** The rule about changing the measured app version sat in the emulator note. A trigger of "before a render" would never fire for "should I take the app update?". Read each moved page for rules whose moment is not the page's moment.

_More is added below as the test comes in._
