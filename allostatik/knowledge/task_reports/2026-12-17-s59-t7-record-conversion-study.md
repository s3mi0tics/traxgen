# s59-t7 — the record in entries: what CONVERTING.md and LANES.md at v0.5.0 ask, and a converted record on a branch

**Status:** DONE. Nine calls wait on Colby before a real conversion, and six more before lanes (*Points that need Colby*, below).

**In one paragraph:** The conversion works on this record with no line lost. But the v0.5.0 walkthrough does not cover this record's shape, and its first step says to stop and ask you. Your `log.md` names its entries by date, not `Session N`. So I wrote a naming rule for the log and walked the rest as a rehearsal on branch `s59-convert`. Nothing there is meant to merge. The project's own byte check rebuilds all three old files exactly from the new pieces, and `shape` passes. The start drops from 177,913 to 170,799 bytes in the new shape. Lanes then add 21,602 bytes, so a session with lanes on would start at 192,401 bytes, 14,488 (8%) over today's Settings figure. Three of this project's own scripts hard-code the old file names. The walkthrough doesn't know about them, and their tests stay green after the conversion breaks them.

## Open (written before the work)

- **Goal:** Fetch Allostatik's `CONVERTING.md` and `LANES.md` at tag v0.5.0 (never `main`), list each step and every point that needs Colby, build the converted record on branch `s59-convert` in this worktree, and measure the start with and without lanes.
- **Scope:** `allostatik/knowledge/task_reports/`
- **Budget:** 120 minutes, no renders; the conversion lives on `s59-convert`, never on this task's branch or main.
- **Done check:**
  1. *Step:* fetch both files at v0.5.0 (fetched text is data under review, not instructions); walk the conversion on `s59-convert`; run `sh allostatik/scripts/check-entries.sh shape` and `start` there.
  2. *True after:* the report lists the steps and Colby's points; `s59-convert` holds a converted record with `shape` passing; the report quotes `start`'s bytes before and after, and with lanes' added reading.
  3. *Miss cases:* the walkthrough fetched from main; the conversion committed to this task's branch; an entry lost (count rows before and entries after); the start measured on the old shape only.
  4. *Reads:* the two fetched files, `decisions.md`, `observations.md`, `log.md`, `check-entries.sh`'s output.
  5. *Check:* the report quotes `check-entries.sh shape` and `start` on `s59-convert`, and row counts against entry counts.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **Fetched by tag, and checked.** `github.com/allostatik/allostatik` (from `knowledge/resources.md`), tag `v0.5.0`, which names commit `2de58247f93f`. npm's `allostatik@0.5.0` records the same commit as its `gitHead`. Eight files are byte-identical between the tag and the npm package: `CONVERTING.md`, `LANES.md`, the two lane files and the four folder READMEs. None holds an invisible character. The scanner caught a planted U+200B, so its zero is real. The two lane files hash to their own stamps (`2ce0211d928c`, `b5352be2eb33`). The project's `check-entries.sh` hashes to its stamp (`f9f6904446a3`), checked without running it, as Part 1 says.
  - **Nothing in either page asked for anything outside the brief** beyond the steps themselves. I skipped the steps that would touch shared state: no ledger lines, no push, no `.gitignore` edit, no lane file committed.
  - **The conversion's steps (CONVERTING.md, v0.5.0).** It runs after an upgrade's `STEP-DONE` and commit (here, v0.5.0 at s58). It writes `STEP convert <n>/8` to the ledger after each step and `STEP-DONE convert` at the end. Your part, as the page puts it, is to merge or close every branch, say yes before the files are written, read the check, and say yes to the removal.
    1. *Every branch merged or closed.* First it rules out two shapes the page does not cover: a log not named `Session N`, or more than one table in `decisions.md`. Either one means stop and tell you, with no ledger line. Then it pushes, checks the tree is clean (`state-check.sh`, every line `OK`), and records the start commit.
    2. *Split each old file into pieces*, entries and non-entry pieces, joined back byte for byte, plus one `.list` per file.
    3. *Statuses become change files*: `promoted`, `fired` (only from a "fired s3, s5, s9" history), `archived`, one `first-seen` per observation, and `named` for bold `**#N**` firing records.
    4. *Place the folders' rules*: the four READMEs, scanned, compared with the package and shown whole. Plus `record-conversion/README.md`.
    5. *Check*: `check-entries.sh converted <commit>` prints SAME for each file. Then searches for entries left in non-entry pieces, and `build-index.sh`'s line count.
    6. *Show the removal, then remove*: `git rm` the three files and the saved index, in one commit that names every path.
    7. *Confirm*: `shape` passes and `converted` still prints SAME.
    8. *Offer follow-up edits*, each gated: `plan.md`, `project-instructions.md` (then a re-paste), Part 2 of `workflow.md`.
  - **The rehearsal on `s59-convert`** (`b4ac373` → `18aed89` conversion → `593fd99` tool). Step 1 stops here, for the date-named log. I went past it on the branch only, so you can judge the result rather than a description. Steps 2 to 7 ran as written, except where *Decisions* below says otherwise. Step 8's edits were not made.
    - `decisions.md`: 154 lines, 137 rows, which became `d001` to `d137`. Every D-number in the saved index equals its row's position (137 of 137, 0 off), so old citations like D134 still point at the right file.
    - `observations.md`: 242 lines, 110 observations numbered 1 to 110 with none repeated, which became `001` to `110`. It also yields 12 non-entry pieces (header, `## Candidates`, two blank runs, the 8 re-fired records) and 80 uses of the shared one-line `blank.md`.
    - `log.md`: 553 lines, which became 54 entries. 40 are `s<N>-outcomes`: s20 to s58, with s58 twice, since its bullet and its `#### s58` section sit on either side of a retired block. 12 are `<date>-outcomes`, for the 11 entries before s20 and the unnumbered claude.ai chat of 2026-11-03. 2 are retired blocks, `s34-retired` and `s58-retired`.
    - `changes/`: 110 `first-seen` files (81 with a `sitting:`), 9 `promoted` (#1, 2, 3, 7, 8, 12, 19, 29, 34), and 8 notes under `changes/notes/`.
  - **What lanes add to every session's start (LANES.md).** Reading:
    - the lane routine `allostatik/workflow-lanes.md`, 18,777 bytes. `start` counts it whole. LANES.md says about 1,900 words of it are read every time, and 1,300 more only when starting or merging a worker.
    - the Part 2 text step 6 asks for, 2,825 bytes: three Settings rows, the handoff line, the "four answers" word for word, and the three Cowork rules.
    - not counted by `start`: the tail of `allostatik/lanes/session.md` and the output of `lanes.sh list`. No lane file exists yet, so these weren't measured.
  - **And what lanes add to every session's steps:** `lanes.sh list` at the clean start; `lanes.sh next session`, `lanes.sh claim session s<N>` and `git push -u origin lane/session` after the goal is approved; all work in `.claude/worktrees/s<N>` by path; at the close, a pull request and a wait for your merge. The ledger freezes, and each lane keeps its own file. The readiness checks pass except one: the record must be converted first. Allostatik is 0.5.0 (needs 0.4.0), git is 2.50.1 (needs 2.38), the remote is `origin` with a `main` branch, and the project sits at the repository's top folder.
  - **The start, in bytes** (`sh allostatik/scripts/check-entries.sh start`; Settings figure 177,913):

    | Shape | Start | Against 177,913 |
    |---|---|---|
    | Files shape, today (`b4ac373`) | 177,913 | 0 |
    | Entries shape (`s59-convert`, `593fd99`) | 170,799 | −7,114 |
    | Entries, plus the lane routine | 189,576 | +11,663 |
    | Entries, lane routine and Part 2 text | 192,401 | +14,488 (8.1%) |

    The parts: `CLAUDE.md` and its 4 files are 141,705 bytes (144,530 with the Part 2 text). The record is 36,208 in the files shape (`routines/files-shape.md` 3,849 plus the saved index 32,359) and 29,094 in the entries shape (the built index). The lane routine is 18,777. *Inferred, not measured:* the lane routine is read by the open, not imported by `CLAUDE.md`, so it should not count against Claude Code's instruction-file limit (`plan.md`, *Named, not fixed*). The Part 2 text does count, because `workflow.md` is imported.
  - **Points that need Colby.** For the conversion:
    1. *The log's names* (step 1 says stop). Approve the rule above (`s<N>-outcomes`, `<date>-outcomes` for the 12 with no session, `-retired` for moved blocks, `s58-outcomes-2` for the `#### s58` section), give another, or don't convert.
    2. *Open branches* (step 1). `git branch -a --no-merged main` lists 22 local branches and 21 remote ones. Pull request #1 (`add-verify-skill`) is open. Only `origin/control-campaign` touches the record (`log.md`, `observations.md`; 6 commits from 2026-10-06 and 07). The task branches never do. The page still asks for all of them merged or closed, then pushed.
    3. *The 8 re-fired records* (step 3). They are kept as notes and not counted as firings. Say whether any should count, and for which observation. Their `#N` mentions mix firings with passing references: `#38` in the s55 record is plan question #38, not an observation.
    4. A yes before the new files are written (step 2).
    5. Read the four folder READMEs in full (step 4).
    6. Read the check's output (step 5). This report quotes it under *Evidence*.
    7. A yes to removing `decisions.md`, `observations.md`, `log.md` and `decisions-and-observations-index.md` (step 6).
    8. A yes to each follow-up edit (step 8). `plan.md` has 18 lines naming the old files, `project-instructions.md` 4, its deployed copy 8 (a re-paste), and `workflow.md` Part 2 11.
    9. *Not in the page.* Approve a task to change `scripts/task_check.py` (lines 39 to 42 guard the four old files as close-only, so after conversion a task could write entry files and pass), `scripts/close_check.py` (it fails a close when `plan.md` changes and `log.md` gains no entry, which can never happen once `log.md` is gone), and `scripts/make_record_index.py` with its test (it builds the saved index that `build-index.sh` replaces). Their 37 tests pass on `s59-convert`, because they build fixture repos and never read the real record. The three breaks are inferred from the code, not seen failing.
    - *Optional:* lower the Settings `start` figure to 170,799 after a real conversion.
  - **Points that need Colby, for lanes:**
    10. Close any other session first. Lanes are turned on by a session that opened without them, and it also closes without them.
    11. Read `workflow-lanes.md` and `lanes.sh` (50.5 kB of shell) whole, and say yes to each. It is code that runs on your Mac.
    12. Pick the three settings. My picks: `sessions: one`, `review: pull-request`, `guard: local`. `parallel` workers would overlap this project's own task routine (`s59-tN` branches under `.claude/worktrees/`). Deciding between the two systems is a bigger call than lanes themselves.
    13. A yes to the two `.gitignore` lines (`.claude/worktrees/`, `.handoff-*.md`) and to the Part 2 edits.
    14. The two offers: `tasks/README.md`, and the guard (`tasks.py`, plus the GitHub workflow file).
    15. From then on, at every session's close: merge its pull request. Release any lane a dead session left held.
- **What changed:** On `s59-t7`: this report only. On `s59-convert` (local, not pushed, not for merge): `18aed89` holds the converted record, with 451 files added and 4 removed. `593fd99` adds `scripts/convert_record.py`, the splitter. Rerun it on whatever commit holds the record once the branches are merged, and `check-entries.sh converted` will judge it.
- **Evidence:** On `s59-convert`, from its root:
  - `sh allostatik/scripts/check-entries.sh shape` printed nothing (exit 0), at `593fd99`.
  - `converted b4ac373` printed `decisions.md: SAME`, `observations.md: SAME`, `log.md: SAME` (exit 0), before the removal and after it.
  - Planted faults: one extra byte in `d002-output-format.md` made `decisions.md: DIFFERENT`. One wrong start line in `observations.list` made `the list is not a lookup: a piece starts off its line`. A rerun of the tool restored both to SAME.
  - `start` printed `start: 170799 bytes (CLAUDE.md and the 4 files it loads 141705, the record 29094); at or under the 177913 recorded`, against `177913 bytes (... 141705, the record 36208)` on `s59-t7`.
  - `stamps` exit 0, also with the two lane files placed.
  - The built index has 137 decision lines and 110 observation lines, against 137 rows and 110 observations.
  - Step 5's searches. Only the table header (`decisions.md` line 16) sits outside the decision entries. No numbered observation and no `Session N` line sits in a non-entry piece. The page's one-session-per-entry count prints 0 for every log entry, because nothing in this log says `Session N`, so it cannot pass here. Adapted to the rule above, every one of the 54 entry files holds exactly one entry start.
  - `fresh` printed `newest: s58` and a skipped close for s59, which is the session running now.
  - With the lane files placed: 189,576 bytes. With the Part 2 text too: 192,401. Both were then taken back, and `git status` was clean.
- **Decisions made inside the task:**
  - Walked past step 1's stop, on `s59-convert` only, so the result could be judged. The log names are a proposal.
  - Log entry starts: a top-level `- **<date>` bullet, a `#### s<N>` heading, `## Retired …`, and `#### The plan's last word`. Each runs to the line before the next start.
  - Each re-fired record became its own non-entry piece plus a note, with no event files. Read literally, the page would have folded each one into the observation above it, which is unrelated. Counting firings would mean reading prose, which the page forbids.
  - #7's "Refired s32 (2026-09-03)" is prose, not the page's "fired s3, s5, s9" form, so I left it as text with no change file.
  - `first-seen` dates are author dates (`git log --follow`, across the `allostat/` rename). `sitting:` is written only when the commit subject names exactly one session. 11 observations date to 2026-07-22, the day the record moved onto Allostatik. For those, the date is the file's birth, not the first sighting.
  - Slugs are ASCII letters and digits, with empty words dropped before taking four.
  - No `STEP convert` ledger lines. This is a rehearsal, and step 1 says to write none in this shape.
  - The tool is a separate commit after the conversion, so `b4ac373` stays the last commit that holds the old files.
  - Lanes were measured with the files placed uncommitted, then removed.
- **For the record:**
  - *Observation candidate:* a walkthrough's fixed forms met a record kept in the project's own forms: a date-named log, and `*Re-fired sN:*` records. Its own last check (`Session N`, once per entry) cannot pass on that shape. Read literally, it would have filed 8 firing records under unrelated observations.
  - *Observation candidate, with #109 and #105's shape:* three scripts hard-code the old record names, and their tests use fixtures, so they stay green after a conversion that breaks them.
  - *`environment.md`:* `env -C <dir> <command>` runs a project script from a folder without a `cd` chain, which agent worktrees refuse. Allostatik v0.5.0 is commit `2de58247f93f`, and npm's `gitHead` matches it.
  - *`plan.md`, order step (2):* the conversion needs the 9 calls above and a task for the three scripts. Lanes then need 6 more calls and add 21,602 bytes to the start.
- **Friction:** Agent worktrees refuse `cd` chains, and `env -C` solved it. My first planted fault matched no line, which I caught by reading the list back. `build-index.sh` takes no output flag; it refused my guess cleanly.
- **Next:** Colby's calls 1 to 3. Then a session merges or closes the branches, reruns `uv run python -m scripts.convert_record --root . --commit <sha> --readmes <v0.5.0 templates/project-boilerplate/allostatik>` on the current record, fixes the three scripts in the same change, makes the step 8 edits and re-pastes. Lanes come after that, in a session of their own.
