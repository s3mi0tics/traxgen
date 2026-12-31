- **2026-12-28 to 12-30 (s61 -- the load cut on the project's own text: tested on copies, shown by name, landed):** s61 set out to run the load-cut playbook on this project's own text, and did. The start went from 173,984 bytes to 98,753, fresh sessions did as well on the cut text as on the old, and two fresh readers' findings were repaired before anything landed. No code of the generator or the harness changed. Next is a night on the parked s59 branches.

#### s61

**What happened.** Claude Code on the Mac, on the Max account, 2026-12-28 21:06 to 2026-12-30. Colby called the end: "yes", to a question that named the landing and the close.

- The open ran whole. `session-check.sh open` and `ledger.sh` ran for the first time and passed (s60's puzzle).
- The goal was Colby's kickoff: measure what loads at every start; take each rule to the first of the playbook's six places that works (cut, fire, run, point, index, load); show every rule by name and with its words before it is cut or moved; test on a copy; have a reader who did not do the work ask what works worse; keep a list of what the playbook did not say.
- Two changes of direction. The first test run was void (the copies sat under the temp folder and held the answer key). And the first pass began at the fourth place, moves, and never asked the first three; Colby's question sent it back, which is where the 20 cuts came from (s61-t2, t3).
- The landing is commit `240bfd5`: rows A to I and the fifth copy's 20 cuts, 4 trimmed lines and 4 moves, on Colby's yes (D:s61-the-load-cut-landed-whole-and-the-start-is-100000). Each of its 14 files is byte for byte the tested copy on branch `s61-trial-5`.
- At the close, two more edits to `workflow.md` on the same yes: Settings' `start` is 100000, and the session-naming note gained "On Claude Code, give the name with its `/rename` line, which `scripts.handoff_forms --name` prints."
- Colby's answers on 2026-12-30: Cowork stays an option; the container is not needed (D:s61-the-container-and-its-render-door-are-retired); the Playwright course is over; the Max folder is signed in right, and the Max account ends on 2027-01-13.
- Late on 2026-12-30 Colby asked for a night: "I want to get to the point where we can do an overnight run tonigh starting at midnight." The s61-to-s62 handoff carries it as s62's goal. He then said to hold the first boot until he says go, since he may be working past midnight. Asked twice at the debrief whether he had anything to add, he added nothing.
- A control render, run at the close as that night's pre-flight, failed on both attempts (exit 3). The first lost the phone after the main menu (`boot_cause`: C4). The second reached the main menu in 44.3 s and timed out waiting for the course to stop changing. The Mac was loaded: load average about 16, swap 9.2 of 10.2 GB used, 13 Docker containers running and Docker's virtual machine at 200% of a processor. Evidence: `screenshots/device_evidence/20261230-215208.txt` and `20261230-215350.txt`. The harness is not the suspect until the Mac is quiet (#70); freeing it is Colby's, and the handoff puts it first.

**What went well.** Nothing landed before Colby had seen it by name, and the scripts that built the tested copies built the landing, so what landed is byte for byte what was tested.

**Task reports** (`allostatik/knowledge/task_reports/`), all DONE, all on main.

- s61-t1: rows A to I tried on a copy as word-for-word moves; four builds; every row passes on the fourth.
- s61-t2: places 1 to 3 asked rule by rule; 46 candidates, each with its words (`places-1-3.md`).
- s61-t3: the fifth copy; 104 of 104 behaviours shown on each copy; the reader sent three cuts back and changed three more.
- s61-t4: `scripts.field_compare`, so drift-check 1 can run on Claude Code (19 tests).
- s61-t5: `scripts.handoff_forms`, which prints the handoff's exact forms and prints none before the push (14 tests).
- s61-t6: the five state pages are close-only for `task_check` and read back by `close_check` (17 tests).

**Where the project stands.** Kept short (#110). The order is `plan.md`'s.

- traxgen's own state is s59's, unchanged: read `log/s59-outcomes.md`, *Where the project stands*, *Waiting on Colby* and *Parked for s60*. The five parked branches (`s59-t77` to `s59-t81`) each merge with main in a dry run (2026-12-30).
- The start is 98,753 bytes against 100,000 recorded, counted at the close: `CLAUDE.md` and the four files it loads 61,619, the record's index 37,134. It was 173,984 at the open and 96,406 at the landing; this close's own entries and plan lines added the rest. **The figure has 1,247 bytes of room, and this close's index lines alone were 1,711**, so the next close will likely pass it.
- Nine pages under `allostatik/knowledge/` hold what left the start, each named in view with its moment: `render.md`, `tools.md`, `other-surfaces.md`, `accounts.md`, `task-routine.md`, `close-additions.md`, `drift-surfaces.md`, `panel.md` and `docs/plan-items-s61.md`. The first four and the last are close-only.
- What the test measured (`knowledge/docs/s61-load-cut/results/`): a fresh session's first call is 73,218 tokens on the old text, 47,584 on the fourth copy and 43,757 to 45,933 on the fifth (medians; single sessions differ by about 1,800). Over one 16-session run the two texts used about the same prompt tokens in total, 2.99 million old and 3.00 million new: sessions on the new text open pages, and long moments cost less (render 41% less).
- Not tested: a long session after a summary, a helper agent in a worktree, Cowork, a claude.ai chat.
- The test can be run again: the scripts, situations, pass marks and results are in `knowledge/docs/s61-load-cut/`, and branches `s61-trial-clean`, `s61-trial-5`, `s61-trial-5a` and `s61-trial-5b` hold the copies. The three worktrees beside the repo were removed at the close.
- What the playbook did not say: `knowledge/docs/s61-load-cut/playbook-gaps.md`, 64 items, for the Allostatik project.

**The load cut's leftovers** (plan item 25).

- Scripts: `task_check` names the affected tests (R4; it changes the routine's "prints one line", so the words need Colby's yes). The paste bundle as one script (R1; it can wait until traxgen is next opened in a claude.ai chat). The kept-copies check (`sentence_check.py`, `kept_copies`) joins `close_check`: until then nothing at the close checks that the seven task-routine lines kept in `workflow.md` still match `knowledge/task-routine.md`.
- Each of these would run by itself, so it waits for Colby's yes before a build: a hook that refuses an edit no open task covers (F1), and a monthly changelog check a session can see (R5).
- The container's leftovers: `.devcontainer/`, `scripts/render_door.py`, the three deny rules in `.claude/settings.json` that never matched (F3, #109), `~/traxgen-door` and `~/Claude/Projects/traxgen-render` on the Mac, one sentence in `knowledge/render.md`, and `.devcontainer/README.md` line 75, which still counts seven close-only files.
- A reword pass for references the moves made stale ("in `environment.md`", "*Working notes*", "in `log.md` under *Retired*"); each moved page carries one line that says so. The tool lists in `tools.md` are still a grab bag by session.

**Waiting on Colby.** s59's list stands; these are s61's.

1. The push of main. This session cannot push.
2. Two wording changes, shown old beside new in the reports and not landed: the drift-check *Test* line, so it names `scripts.field_compare` (s61-t4); and one passage in place of three under *Handoff conventions*, which is a cut (s61-t5).
3. The claude.ai Project instructions field, wrong since 2026-12-21: the text to paste is `knowledge/docs/s61-load-cut/claude-ai-project-instructions.proposed.md`. After the paste, copy the field and run `uv run python -m scripts.field_compare <that path>`; then the saved copy under `allostatik/deployed/` is updated on his word.
4. His ruling on which rules may live in Claude Code's memory notes (carried from s60). Five notes are there now, two written in s61: the session name comes with its `/rename` line, and the Max account's end date.
5. Before 2027-01-13, the memory notes go back to the old account. He runs: `{ rsync -av --update ~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/ ~/.claude/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/ ; } 2>&1 | tee >(pbcopy)`
6. The `start` figure: 100,000 leaves 1,247 bytes. Record a figure with room, or trim the index.
7. The four trial branches: keep them as the record of what was tested, or delete them.
8. The hook, the monthly check and the three deny rules, under *The load cut's leftovers*.
9. A lever for a pattern back for the third session running (O:s59-briefs-carried-stale-figures; s59, s60, s61): at a task's close, `task_check` writes its own line into the report's evidence, so the count is the tool's and is taken last. It would be built with R4, on his yes.

**Named, not fixed.**

- `ruff format --check` would reformat one older call in `scripts/close_check.py` (`git_show`) and one in `tests/test_task_check.py` (`real_git`).
- `workflow.md`'s kept sentence still names only `environment.md` and `resources.md` as close-only knowledge files. Each state page says of itself that only the close writes it, and `task_check` holds them.
- The plan line "the start ... a 150k-character limit; they stood at 272k before s58's close" is history now.
- Drift-check 1 did not run in s61 either. It can now: item 3 above.

**Corrections to the record.**

- s61-t1's report says 70 test sessions ran on clean copies. The lead's later count was 82, and the working was not saved; the key files hold 44, 32 and 32 entries for the clean run and its two re-tests, some of them earlier answers marked again.
- s61-t2's report says 2 files changed and s61-t4's says 3. The final checks printed 5 and 4: each count was taken before the gaps list was added to.
- The lead told Colby on 2026-12-30 that the out-of-date agent-shells gotcha had no line in view pointing at its correction. It had one; only the correction itself was out of view.
- The fifth copy measured 96,406 and the lead recommended 100,000 as the figure, without counting what the close itself would add. s60 recorded the same miss.

**Folded elsewhere, and what was left out.** Two decisions, eight candidate observations and four change files carry the settled items. The tool lines and the `pbpaste` gotcha are in `knowledge/tools.md`, the Max account's end date in `knowledge/accounts.md`, and the plan's stale lines are fixed (item 16's "Left", the `night.json` line). Left out on purpose: friction lines with no pattern behind them, and the playbook's gaps, which are the Allostatik project's and stay in their list.

**Puzzles, s61's own.**

- Does the lighter start hold up in real work: a long session after a summary, a helper in a worktree, a night? None was tested. *Worth chasing*: s62's night is the first real work on the new text, and its close says what a session could not find.
- The first call fell by a third, yet one 16-session run used the same prompt tokens in total on both texts. Is the cut a saving over a real session, or only at its start? *Worth chasing*: `scripts.night_tokens` over s62's night, beside s59's nights.
- Why did the permission check name one commit "undermining oversight" after passing others like it? *History*: it passed on Colby's yes (O:s61-a-refused-command-was-split-and-run).
