# s59-t6 — what each leftover branch holds, for Colby's merge-or-close call

**Status:** DONE

**In one paragraph:** I read all thirteen branches. Seven can be deleted with nothing lost: the three `s54-arena-*`, the three `s54-rule-*`, and `s54-trail-cases`. Their work is on main already, or it lost its contest. Two should merge. `s58-t56` can merge now. `s58-t63` can merge once tonight's control render hashes right. Two should stay on their branch for now. `s58-t58` needs a test fix and one live board first. `s58-t65` is an unfinished draft. The last two, `s58-t60` and `s58-t66`, are old combined branches. Tonight's one-branch-at-a-time merges replace them. Delete them once those merges land, after saving two small things only they hold. One finding needs the main session tonight: `s59-t4`'s branch deletes a helper that `scripts/tower_census.py` still imports.

## Open (written before the work)

- **Goal:** For every unmerged branch not covered by Colby's ten calls (`s58-t56`, `s58-t58`, `s58-t60`, `s58-t63`, `s58-t65`, `s58-t66`, and the seven `s54-*` branches), say in plain words what it holds, whether its work is already on main (by patch id or file content), whether it merges clean, and a pick: merge, close, or keep.
- **Scope:** `allostatik/knowledge/task_reports/`
- **Budget:** 90 minutes, read-only on main; scratch merges only in this worktree, never committed to main.
- **Done check:**
  1. *Step:* read each branch's diff and report; check `git cherry` and file content against main; try each merge in this worktree and abort it.
  2. *True after:* the report has one plain paragraph per branch with its pick and price.
  3. *Miss cases:* a branch judged from its name; a merge left in progress; `s54-rule-*`'s `scripts/eval_goal_rail_*.py` called on main without checking.
  4. *Reads:* `git log`, `git cherry`, each branch's task report.
  5. *Check:* the report names all thirteen branches and quotes the merge result for each.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** For each branch I read its commits, its task report and its diff against main. I ran `git cherry main <branch>`. I compared each changed file with main's copy by blob id. I ran `git merge-tree` against main. I also ran a real `git merge --no-commit --no-ff` in this worktree, then `git merge --abort`. A script did all of this, the same way for every branch. It refused to go on unless the worktree came back clean at 0da1220 after each branch, and it did every time. The verdicts are in the table, and one paragraph per branch follows it.
- **What changed:** this report only.
- **Evidence:**
  - The survey's control: an ancestor of main (`b49f72d`) showed no commits, no diff and "Already up to date." `s58-t63` showed its 5 files on every check.
  - The real merges in this worktree (HEAD 0da1220) printed "Automatic merge went well; stopped before committing as requested" for the nine clean branches. They printed "Automatic merge failed; fix conflicts and then commit the result." for the four that conflict. `git merge --abort` exited 0 every time. The worktree ended clean at 0da1220.
  - Rechecked against main's current head, 06016f7, with `git merge-tree --write-tree --name-only main <branch>`. The same nine are clean, and the same four conflict in the same files.
  - `uv run python -m scripts.task_check s59-t6`: `s59-t6: in scope -- 1 files changed since open commit 0da1220, all declared`
- **Decisions made inside the task:**
  - The worktree's HEAD (0da1220) is behind main by task-open commits only. So I took `git merge-tree` against main as the verdict for main. I quote the real worktree merge beside it.
  - For "is it on main", I used blob ids and the merged tree, not `git cherry` alone. All thirteen branches show "+" in `git cherry`, even the ones whose work landed another way, such as a re-do or an arena graft.
  - I ran two branches' code offline against main's code, because the pick turned on whether it still works. The first was `s54-rule-fable`'s evaluation script. The second was `s58-t65`'s board builder. Nothing was written to the repo, and nothing was uploaded or rendered.
- **For the record:**
  - All thirteen picks below are proposals for Colby. Deleting a branch is his call.
  - Four reports have their close half only on a branch. On main, the reports for `s58-t56`, `s58-t58`, `s58-t60` and `s58-t63` still say OPEN. A merge brings three of them over. `s58-t60` will not be merged, so copy its report to main before deleting the branch.
  - A fix `s58-t48` will need lives only on `s58-t60` and `s58-t66`. It is the `switch_state._prepare` fix in merge commit a3adc22 (see `s58-t60` below).
  - D119's rule still reads right on main, by s54-t7's own evaluation script over its 40 labelled pads. That run gave 26 finishes read right, 0 missed, 0 false finishes, 2 misses caught and 12 unreadable. s54 measured 24, 2, 0, 2 and 12.
- **Friction:**
  - `git show <rev>:<path> --output=<file>` wrote an empty file and printed the script to the terminal. The first eval run then exited 0 with no output. I caught it with `wc -c`, copied the file by `>` redirect, and checked it with `git hash-object` against the branch's blob.
  - My import probe failed with `'NoneType' object has no attribute '__dict__'`. The cause was my probe, not the branch: dataclasses need the module in `sys.modules`. After that fix, it imported.
  - `uv run` built a `.venv` in this worktree (gitignored).
  - `s58-t65`'s `board()` took 180 s to place its rings, so each check of it was a background run.
  - My first tower check called `validate_strict` without its inventory argument, which was my mistake. The second run passed `rail_board.BOARD_SET`, the set the script's own docstring names.
- **Next:**
  - Tonight, main session: check `s59-t4` for the `tower_census` break below before merging it.
  - If the proof night has a free play, play the edge board `9JFXHJKODZ`. It is one of the two steps `s58-t58` waits on.
  - Morning, Colby: a yes or no on each pick in the table.

### The thirteen branches

| Branch | Pick | Merge onto main (06016f7) | Work already on main? |
|---|---|---|---|
| `s58-t56` | merge | clean | no |
| `s58-t58` | keep, merge after a test fix and the edge board | clean as text, 2 tests break | no |
| `s58-t60` | close, once tonight's merges land | clean | in parts, by tonight's merges |
| `s58-t63` | merge, after the control render | clean | no |
| `s58-t65` | keep | clean | no |
| `s58-t66` | close, once `s59-t4` passes | clean | in parts |
| `s54-arena-fable` | close | conflict, 12 files | yes, an arena build landed (2b81a1e) |
| `s54-arena-opus` | close | conflict, 10 files | yes, as the base (2b81a1e) |
| `s54-arena-sonnet` | close | conflict, 11 files | yes, an arena build landed (2b81a1e) |
| `s54-rule-fable` | close | clean | the rule yes (D119), the script no |
| `s54-rule-opus` | close | clean | the script no; its rule was not picked |
| `s54-rule-sonnet` | close | clean | the script no; its rule was not picked |
| `s54-trail-cases` | close | conflict, 2 files | yes, byte for byte (d68e978) |

**`s58-t56`: merge.** It holds one fix in the track checker. When a marble's route circles back into a switch, the checker said "INVALID, loop". But by then the switch's lever has flipped, so the marble may go the other way. D104 already says this case reads UNMEASURED. The loop check simply answered first. The fix makes the loop check look for a switch on the circle before it says "loop". Three tests come with it. Its work is not on main: `git cherry` shows 1 commit. It merges clean onto main, and also onto `s59-t4`'s branch as it stands tonight (dc328f7). Its report counted the verdicts that change: 0 of 2,153,079 search routes and 0 of 196 labelled runs. The price is small. `s59-t5` is changing the same switch guard in `traxgen/track_graph.py` tonight. Whichever lands second has to redo its merge check and rerun the track tests. And if `s58-t48` ever merges, one assert in `tests/test_switch_state.py` changes. `s58-t66`'s commit b0db7c3 holds that line.

**`s58-t58`: keep, and merge after two steps.** It holds a new rail rule for the validator. The validator judges a straight rail by its length instead of its drop. The rule moves into `traxgen/heights.py` as `STRAIGHT_RAIL`. It gets all 39 rails seen live right. The old drop limit got 33. Over the corpus it flags 2 rails instead of 14. No search route and no labelled run changes. Its work is not on main. It merges clean as text, but its own report says 2 tests then fail. That test, `tests/test_probe_rail_limit.py::test_each_board_errs_only_where_the_height_rule_says`, still pins the old rule. It is unchanged on main (line 145). Two steps come before the merge. First, the companion change its report spells out, in that test and in `scripts/probe_rail_limit.py`. Second, one play of the edge board `9JFXHJKODZ`, which settles one constant. `log.md` says the board is not played yet. Tonight's night plan, as `s59-t8`'s branch stands, does not include it. Merging now costs two red tests. Closing it throws away a measured rule.

**`s58-t60`: close, once tonight's merges land.** It holds the six branches from your calls 2, 3, 6, 7 and 8, merged into one: `s58-t16`, `s58-t20`, `s58-t42`, `s58-t42-followups`, `s58-t45` and `s58-t48`. Its report says the full suite passed on it, 2,338 tests. It was built so that "yes to all" would be one merge. It merges clean, 19 files. But your calls were not "yes to all". Call 6 splits `s58-t16`, and call 8 keeps `s58-t48` on its branch. So merging `s58-t60` would undo two of your calls. Tonight's tasks merge each branch alone instead. `s59-t1` has merged `s58-t20` on its branch. `s59-t4` has merged `s58-t16`, `s58-t42` and `s58-t42-followups` on its branch. Two things exist only here, and both need saving before you delete it. The first is its report's close half. Main's copy of `2026-12-08-s58-t60-integration-branch.md` still says OPEN. The second is a fix `s58-t48` will need whenever it merges. `switch_state._prepare` copies the checker's setup, and that copy goes stale once `s58-t16` and `s58-t42` are in. The fix sits inside merge commit a3adc22. Against `s58-t48`, it changes 10 lines in `traxgen/switch_state.py` and 26 in `tests/test_switch_state.py`. Copy the report to main, and move the fix onto `s58-t48`.

**`s58-t63`: merge after the control render.** It holds a fix to how a course load waits for the screen to hold still. At 01:53 on 2026-12-08 the night stopped on a grader alarm, because the control rendered with the wrong hash. The cause was a second screenshot that no check compared. That screenshot caught the build tutorial's banner sliding in. The fix keeps the frame the wait itself checked. The wait now needs 4 still frames and keeps the fourth. Its work is not on main. It merges clean, 5 files. Merge it once a live control render hashes `6a0e12a3...` (D115). `s59-t9` merged it onto its own branch tonight (f5311e8) to run that render. Nothing else is owed. Its report names two loose ends for later. The wait spends 30 s on the build tutorial, a screen the code already knows to refuse. And `load_course`'s docstring lists an error that can no longer happen there.

**`s58-t65`: keep.** It holds one unfinished script, `scripts/probe_towers.py`, 587 lines. It builds the board s58-t61 proposed, which would pin a stacker tower's height in one play. The usage limit stopped the task. There is no test, no upload and no declared readings, so its done check is unmet. Its work is not on main. It merges clean, 1 file. I ran its builder offline against main's code, writing nothing and uploading nothing. It builds a board of 3 rings: a closed tower, an opened tower and a control. The board is 1,060 bytes (sha256 starts `b759e944ddd2`) and passes `validate_strict` against `rail_board.BOARD_SET`. Placing the rings took 180 s, which is slow for a test. It holds more than your set does: 3 launch pads, 3 basins, 98 small stackers' height and 6 long rails, against 1, 1, 49 and 3. That is by design, since the board is for the app and not the table. So the draft works. What it lacks is a test, the declared readings and an upload. Merging now adds an untested script. Closing it means the next tower task redraws the board from s58-t61's proposal. Keep it until a tower task opens, and let that task start by reviewing it.

**`s58-t66`: close, once `s59-t4` passes its tests.** It holds `s58-t60`, plus `s58-t56`, plus two small fixes. The usage limit stopped it before the suite ran, so it was never verified. It merges clean, 20 files. Everything in it is in `s58-t60`, in `s58-t56`, or in the two fixes. The fixes are the price. Commit b0db7c3 changes one assert, needed only if `s58-t48` merges (see `s58-t56`). Commit 92a65d5 is needed tonight (next paragraph). It also holds the same `switch_state` fix as `s58-t60`.

**A finding for tonight, not a branch call.** `s58-t16` deletes two helpers, `grounded` and `pillar_tops_allowed`, from `scripts/audit_checker_corpus.py`. `scripts/tower_census.py` came to main later, from s58-t61, and imports both (lines 51 and 52). On `s59-t4`'s branch at dc328f7, `grounded` is gone and `tower_census.py` still imports it. `tests/test_tower_census.py` imports that script, so it will fail. `s58-t66`'s commit 92a65d5 is the fix: it keeps both helpers, with a note saying why. `s59-t4` may already be on it. Its affected-tests run will show it either way.

**`s54-arena-fable`, `s54-arena-opus`, `s54-arena-sonnet`: close all three.** They hold three builds of the same feature, `generate --search`, from s54-t1's arena. A judge scored them. Opus's build became the base, with four grafts from the others, and it landed on main as 2b81a1e. Two of Opus's files are byte-identical to main today: `tests/test_package_boundary.py` and `traxgen/layout.py`. Each branch now conflicts with main, in 12, 10 and 11 files ("Automatic merge failed; fix conflicts and then commit the result."), because main has moved 467 commits past their base. Closing them costs nothing. The judge already took the parts worth keeping.

**`s54-rule-fable`, `s54-rule-opus`, `s54-rule-sonnet`: close all three.** Each holds one offline evaluation script: `scripts/eval_goal_rail_fable.py`, `_opus.py` and `_sonnet.py`, at 402, 347 and 309 lines. Each tested a different rule for when a trail that ends at a goal rail counts as a finish. The scripts are not on main. No commit on main touches any `eval_goal_rail` file. The rule you picked is on main. You picked Fable's rule, option 1 of s54-t7. It became D119 and landed in s55-t1 (3447658) as `trail.catching_direction`. Main's `tests/test_trail.py` names it or its test course `NEJM79WSO7` on 9 lines. Each branch merges clean, one new file. I ran Fable's script against main's code tonight, and it still runs. Over its 40 labelled pads the rule reads 26 finishes right, misses 0, calls 0 false finishes, catches 2 misses, and leaves 12 unreadable. s54 measured 24, 2, 0, 2 and 12. The two finishes s54 missed now read right. I did not trace why. Closing loses the scripts. The labelled dataset stays on disk at `screenshots/trail_cases/s54t7_dataset.json` (gitignored). If you want D119's evidence rerunnable, merge `s54-rule-fable` alone. That adds one file with no test, a path hard-coded to this Mac, and a dependency on that gitignored file.

**`s54-trail-cases`: close.** It holds `scripts/probe_trail_cases.py` and its test: five courses that stress the trail reader (s54-t6). It is on main. Both files are byte-identical to main's commit d68e978 (blobs 85c827f5 and 8cdc4867). s54-t6's report says it took the agent's build "in whole". Main has changed both files since, so a merge now conflicts in both ("add/add"). Closing it costs nothing.
