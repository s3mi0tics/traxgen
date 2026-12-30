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

## What the clean run taught

29. **Check each situation's premise against the repo before the run.** One situation asked for a fix that had already been made. The sessions looked, found it done, and rightly did nothing, so the row it was written for got no verdict. The premise came from a stale line in the plan. The playbook says to put sessions "in a real moment"; it should add: prove the moment is real first.
30. **Say before the run what two tries can and cannot fail.** The pass mark failed a row on one wrong statement that both new-copy answers made and neither old-copy answer did. With two tries that could be the cut or chance. More tries were run as evidence beside the mark. A pass mark should say how many tries a "the new copy says something wrong" verdict needs, or what the follow-up is.
31. **Count every page a session opens, not only the right one.** In the render situation all six new-copy sessions also opened the task routine's page, which that moment did not need. A trigger that is a little too wide is paid in reads. The runner now lists pages opened per session.
32. **A page read at its moment may be followed more closely than the same words loaded at the start.** On two Cowork behaviours the new copy did better than the old in both tries. This is a guess from four answers, worth a test of its own. If it holds, it cuts both ways: a stale or loose sentence in a page gets followed more closely too.

## What the follow-up runs taught

33. **A fact can leave view through rows that are not about it.** The line check found every old line, every pointer fired, every listed behaviour passed, and sessions still did worse. On main, four lines said the trail reader reads the standard square only. They sat in two tool lists and in two plan items' history. Two rows moved all four out of view, and none of them belonged on the page for the moment that needs the fact, a render. With them gone, 5 of 6 sessions expected a trail reading the control cannot give (0 of 6 before). Moves are sorted by where text sits. Sessions need it by when it is used. The playbook's "account for every sentence" cannot see this, and only the test did.
34. **When the new copy says something wrong, read what the old copy's sessions said instead.** The old answers hedged in words ("the trail reader only works on the standard square"). A search of the old start for those words found the four lines in a minute, and so the cause and the repair.
35. **The wrong-statement rule earned its place.** It was the only part of the pass mark that failed anything, and what it caught was real. A pass mark made only of listed behaviours would have passed this cut.
36. **A repair can be a new sentence, and then it is not a move.** The fix states the fact on the page for its moment. That sentence is new text, so the person it belongs to sees it by its words, like a rule.

## What the re-test taught

37. **Re-test the repair on every situation it touches, not only the one that failed.** The repair changed two pages, so three situations ran again. The failed one passed, and another showed one miss, which then needed six more tries on each copy to read.
38. **A strict mark on two tries will send rows back that more tries clear.** One new-copy answer of two left out half of a behaviour. Over eight tries each the copies were 8 of 8 and 7 of 8 on it, and on the next behaviour the new copy was ahead, 7 of 8 to 4 of 8. The strict mark was still right to raise it. The playbook could say: a mark on few tries decides what to look at again, and the look is more tries of that one situation on both copies.
39. **A second reader for the result.** The first reader read the first build. The copy that would land was the third. The person asked for a reader "of the result", so a second one read the third build, with the first reader's findings and the builder's answers to check. The playbook's order (reader, then test) needs a last step: when the copy changes after the reader, a reader reads it again.
40. **Grading cost more than the sessions.** Each blind grader used about 200,000 tokens to read 20 to 32 short answers, because it starts with the project's whole start loaded. A narrow judge with one question took about 120,000. Graders should run from a folder with no project instructions, or as headless sessions with a system prompt of their own.

## What the second reader taught

41. **Tell the next reader what kind of fault the test found.** The first reader found weak pointers. The second was told the test had caught a fact filed away from the moment that needs it, and asked to look for more of that kind. It found four in thirteen minutes, by reading.
42. **The builder's own new sentences are the riskiest text in a move.** Of the faults the second reader found, four were in sentences the builder wrote, and one of those was simply false (it told sessions to compare a tag that three of four rows do not have). Write as few new words as the pointers need, and check each against the page it points at.
43. **A list kept by session is a grab bag.** "s58 tools" holds a line for the close, a line for a render, a line for helpers and a dozen for probes. A word-for-word move sends the whole bag to one page, and every line that is not about that page's moment is lost to its own moment. The lists need a second pass that regroups them by moment. Until then they are picked apart line by line.
44. **Stop the loop by naming what is left.** Four builds, two readers and four graded runs each found something. A fifth reader would likely find more of the kind in item 43. The playbook says to match effort to risk and gives no stop rule. Here: stop when a full run on the last build passes, and hand the person the list of what is known to be unsorted.

## What the last run taught

45. **The marking list can be the stale side.** A behaviour in the key repeated a line of the plan. One new-copy session checked the code, found the line out of date, and was marked wrong for saying so. The blind grader noticed and said the key might be at fault, and it was. Build the key from the code and the record, not from the text under test, and let the grader say "the key looks wrong" as a verdict of its own.
46. **A test like this finds stale text as a side effect.** Three stale lines of the plan came out of it: two "named, not fixed" items that were already fixed, and one item's "left" that was already done. None was the cut's doing. The playbook could say to expect it and to keep those apart from the cut's own faults.
47. **Say what the cut costs as well as what it saves.** In moments that need a moved page, the new copy cost the same in total: less on long moments, up to three times as much on a quick question about history. The playbook's figures are all sizes at the start. A person deciding wants both numbers.


## What asking the first three places taught (s61-t2)

48. **Sorting by part lands almost everything on "point".** A section of several kilobytes can never be cut, hooked or scripted as a whole, so the first three questions get a quick no and the fourth a yes. The first pass put eight of eleven parts there and showed no reason for passing the three above it. The six questions only bite on one rule at a time, which is the playbook's step 1. The playbook could say: for each part, write down why each earlier place was passed.
49. **Going rule by rule finds lines whose job is already done.** Six lines in view named a gap that a script, git or a later fix had since closed: a flag a script now sets by itself, two docstrings fixed two sessions ago, a rule one line of `.gitignore` could carry. Nothing ties a fix to the sentence that named the gap, so the sentence stays loaded. These are the cheapest cuts, and no test is needed to see they are untrue.
50. **A trim for the start's budget can leave the wrong line loaded.** s59 put its corrections on a page to save the start. One of them says a gotcha in view is out of date. So every session read the wrong line, and the note that corrects it sat one pointer away. A correction belongs where the line it corrects is, or the line goes.
51. **"Fire" and "run" often save no bytes at the start.** A hook backs a rule whose words still have to stand for a reader the hook does not reach, and a script often replaces text that already sits on a page. The playbook's table reads as if each place takes the rule out of view. What these two buy here is a rule that holds without being remembered, and a check that can run at all.
52. **The same pass turns up more moves.** Reading each rule for places 1 to 3 found six parts with a clear moment that the part-by-part pass never put in a row, about 5,000 bytes. The places are asked in order, but the passes are not one-way: a later, finer pass sends work back to an earlier place.

## What the fifth copy taught (s61-t3)

53. **A test where both copies show everything cannot tell them apart.** All 208 marks were "shown". For a cut with no behaviour of its own (a stale line, template text, a line said twice) there is nothing for a situation to aim at. The fresh reader was the test: in ten minutes it sent three cuts back and changed three more. The playbook lists the reader among the checks; for cuts it is the main one, and the run is the backstop.
54. **Before cutting a line, search for who points at it.** Three cuts failed the same way: another text still leaned on the line. An upstream routine cited one ("per its own header"), a pointer in view named a rule another had cut ("before you ... commit one"), and one was the only line that named a twin file. A search for each cut line's own words across the other files would have found all three before the reader did.
55. **An explanation can carry the only copy of a fact.** "Why this file is thin" reads as a reason and nothing more. It was also the only line at the start that named `AGENTS.md`. The playbook's example of a cut is "a sentence that only explains why a step is good"; check what else the sentence names.
56. **"The story" and "why it is in view" look alike.** Two sentences that read as history were the marker the playbook asks for on a copy kept on purpose. A history sentence is a cut only once you have asked what it marks.
57. **Ask the owner the facts only they hold, before the build.** Three short answers (Cowork stays an option, the container is not needed, the course is over) changed four candidates. The reader, who did not have them, flagged two of those as faults.
58. **"A script already does it" can hold in one shell and not in another.** The script reads a variable that is set inside the session and not in a plain terminal. The cut was still right, but the sentence that explained it was wrong until the reader read the code.
59. **When the old copy has not changed, its last answers are the baseline.** Reusing them halved the run. The ids of the two sets must not collide, so the new run salts its own, and one grader marks both sets mixed.
60. **Take a second look at your own candidates before building.** Eight of 46 came out on re-reading, before any test: the first pass had been quick to call a part "moveable" or "a story" without asking whose moment it serves.

## What the first script taught (s61-t4)

61. **A script can be worth building and take nothing off the start.** The playbook asks "can a script do it?" as a way to cut what loads. The field-compare script cuts no start text. What it buys is a check that could not run on this surface at all and now can. Count that as its gain, and do not report it as a cut.
62. **The tests hand the script a stand-in, so run its one real outside call once.** Every test gave the script fake clipboard text. The real call, `pbpaste`, turns a long dash into a different byte when the shell's language setting is plain C, which no stand-in would show. Run that call for real, on something of the owner's that you will not disturb: here a side pasteboard, not the clipboard he was using.

## What the second script taught (s61-t5)

63. **A script can hold a refusal.** Place 2 asks whether the tool can refuse the wrong move, and place 3 whether a script can do the step. One script did both: it prints the handoff's exact forms, and prints none of them until everything is committed and pushed. When the wrong move is "too early", look for the script the right move already needs, and let it say no.
64. **A warning in view did not stop the mistake it warns about.** The start text says a certain git command "takes one name", with the session where that went wrong. While building this script I typed that same wrong command and got that same error. The words had loaded at every start, this one included. That is the playbook's case for place 3, measured once more: the text was remembered by no one, and the script cannot forget.
