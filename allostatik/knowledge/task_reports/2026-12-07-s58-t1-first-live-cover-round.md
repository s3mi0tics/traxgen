# s58-t1 — first live cover round after the restart

**Status:** DONE

**In one paragraph:** The first live round on the restarted Mac worked end to end. The grader passed (the control rendered right and the planted miss was rejected), all 16 candidates were verified by their trails, and deliver handed out the 8 asked for. Coverage of the 95 placements went from 20 missing to 6; the other 8 verified candidates hold those 6 but were not handed out, because the round asked for 8.

## Open (written before the work)
- **Goal:** Play one `deliver --cover` round on the freshly restarted Mac and hand out labelled share codes.
- **Scope:** nothing beyond the ledger and this report; frames land under `screenshots/` (gitignored).
- **Budget:** 2 boots, 30 minutes.
- **Done check:**
  1. *Step:* `uv run python -m scripts.deliver --cover --count 8 --candidates 16`, after a `--dry-run` of the same.
  2. *True after:* one deliver folder exists for this round, its grader passed, and it lists the handed-out codes, each labelled verified or unverified valid.
  3. *Miss cases:* the grader was skipped (`--no-controls`); codes printed without labels; a dead boot counted as a played round; a rejected course in the handed-out list.
  4. *Reads:* `screenshots/deliver/<stamp>/deliver.json` and `played.json`, and deliver's exit code.
  5. *Check:* deliver exits 0, its output says the grader passed, and `deliver.json` lists at least one code labelled verified or unverified valid and none labelled rejected; the counts are reported.
- **Outcomes declared before any live run:** the control renders to its hash and the planted miss is rejected; at least 8 of the 16 candidates are handed out; no course the trail saw miss is handed out.

## Close

- **What happened:** `deliver --cover --count 8 --candidates 16` from 22:43 to about 23:30. The dry run's picks covered 20 of 20 missing placements. The control's first launch after the cold boot failed and its retry in the same boot worked (#21, device evidence `screenshots/device_evidence/20261207-224515.txt`). Labels: 16 verified, 0 unverified valid, 0 rejected; three verified through earlier frames (c1 `MZUAK96LU6`, the funnel-and-catch route whose goal is under the level, c13, c14). One verified run's burst read not finished at 1 sparkle (c16 `3TCO5MUD6U`), so the trail caught a finish the burst missed. Handed out: MZUAK96LU6, 4EGB9EWYMZ, YGR2V7NNQE, XTXHVSYP2F, CY59968DSE, BZ7ZYRIMGZ, M7G2EPUMJ8, D3B6WBRLSQ.
- **What changed:** this report only; the round's files are in `screenshots/deliver/20261207-224309/` (gitignored).
- **Evidence:** `task_check s58-t1` reads OUT OF SCOPE (35 of 49 files), and every file it names came from another task's merge onto main after t1's open (t2 to t11, t14). t1's own commits (`git log --grep='^s58-t1 '`) touched only this report and the ledger; deliver exit 0, `grader: ok`, `delivered 8 of 8 wanted (16 played)`; `night_coverage`: 6 of 95 placements missing (was 20).
- **Decisions made inside the task:** none beyond the declared command.
- **For the record:** declared outcomes met (grader passed; 8 or more handed out; no seen miss handed out). CATCH r4, which s57 said could only go out unverified (#47), went out verified through earlier frames on its first live play. `--cover` should ask for as many codes as it has picks, or the verified extras are wasted for coverage.
- **Friction:** `task_check` lists every file changed on main since the open commit, so a task that runs in the main checkout while agent branches merge can never pass it. Here the live round had no files of its own, so the check is read by hand from t1's own commits. A fix: run live tasks in their own worktree too, or have `task_check` drop files that came in through another task's merge.
- **Next:** the night runner takes the emulator, with `--cover` rounds that ask for every pick.
