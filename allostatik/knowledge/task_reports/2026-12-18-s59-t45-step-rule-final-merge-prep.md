# s59-t45 — fold s59-t44's played boards into the step rule's merge branch

**Status:** DONE

**In one paragraph:** Branch `s59-t45` is main plus s59-t43, and so it carries s59-t38's step rule and s59-t44's last eight boards. It fast-forwards main on Colby's yes. Each of s59-t44's 8 tests now expects what the app did on night 20261218-150632. The 5 walls finished, so they read VALID. The 3 openings got a pale play button, so they read INVALID. All 22 step tests and their 21 controls read through the checker as the app played them. The search sample still reads 4,635 valid, 33 invalid and 0 unmeasured. Every pad-step shape in the sample now has a played board: 80 courses in 21 shapes, none marked "no board". The doc says the rule rests on 22 boards and lists them by shape and code.

## Open (written before the work)

- **Goal:** Make branch `s59-t45` = main (with s59-t44's 8 boards) plus `s59-t43` (the step rule, merge-ready), with s59-t44's 8 cases' expected reads set from their plays in night 20261218-150632 (closed: basin 7 and 4, SWITCH_LEFT 2, CROSS 2, GOAL_RAIL 4 finished; open: SWITCH_RIGHT 5, THREEWAY 5, CROSS 2 refused; every control finished), so it fast-forwards onto main on Colby's yes.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`, `tests/test_tower_census.py`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 60 minutes; no renders, no uploads; tests with `-n 1`.
- **Done check:**
  1. *Step:* merge `s59-t43` into this branch; resolve s59-t44's named conflicts (PLANS[SIDE_BY_SIDE], the BOARDS tail, the doc table) keeping both sides; set the 8 reads from the plays; run the affected list and `plan_unknowns` (sample).
  2. *True after:* all 22 step test boards and their controls read through the checker as the app played them; the sample still reads 4,635 / 33 / 0 and no sampled step shape is left unplayed; the doc says the rule rests on 22 boards.
  3. *Miss cases:* a read set from the rule instead of the play; a side's test dropped in the merge.
  4. *Reads:* s59-t43's and s59-t44's reports; `screenshots/night/20261218-150632/round_01_judge.txt` and `round_02_judge.txt`.
  5. *Check:* affected tests pass with `-n 1`; the sample counts quoted.

## Close

- **What happened:**
  - Read both judge files. All 16 plays matched their declared outcomes: the 5 walls finished, the 3 openings were refused, and all 8 controls finished.
  - Merged `s59-t43` into this branch. Two files conflicted: `scripts/plan_unknowns.py`, only at `PLANS[SIDE_BY_SIDE]`, and `allostatik/knowledge/docs/s60-unknowns.md`, at its header line and at one results block. The BOARDS tail and `tests/test_plan_unknowns.py` merged without a conflict. A scratch script listed every test name on main, on `s59-t43` and in the merged files. Nothing was dropped. The one name on main that is missing from the merged file is s59-t43's own rename (`..._on_their_rule_and_controls_valid` became `..._on_their_rule_or_as_played_and_controls_valid`).
  - Resolved `PLANS[SIDE_BY_SIDE]` with both sides kept: the seven step boards, and the text says 22 boards and that every sampled shape has one.
  - Set the 8 tests' `Case.reads` from the play: the walls VALID and the openings INVALID. Also added the comment above `remaining-closed` that says the boards were played and where. Then t43's play-against-read check (`t45-reads-vs-play.py` in the session scratchpad) was widened to the 7 step boards and night 20261218-150632. It compares each course's play, its expected reading and the checker's reading.
  - Resolved the doc. A script placed s59-t43's results for the s59-t42 boards before s59-t44's section and retyped neither. A second script added *What the app did with the last eight*, with the judge lines copied from the night's files. Then edited the step rule section: 22 boards, a table row for each new board, 43 courses read as played, and all 80 sampled courses matching a played board. The old table of unplayed shapes became a paragraph that says how the last eight closed that gap.
  - Ran the affected tests and the `plan_unknowns` sample on the merged tree. Checked that dropping or flipping any of the 8 reads is caught.
- **What changed:** the merge brings s59-t43's `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/audit_checker_corpus.py`, `tests/test_audit_checker_corpus.py`, `tests/test_tower_census.py` and the s59-t38 and s59-t43 reports unchanged. Resolved and changed here: `scripts/plan_unknowns.py` (the `SIDE_BY_SIDE` plan, the 8 reads, the played comment), `tests/test_plan_unknowns.py` (merged, not edited), `allostatik/knowledge/docs/s60-unknowns.md`. Merge commit 241a98e.
- **Evidence:**
  - `s59-t45: in scope -- 11 files changed since open commit f71dacb, all declared`
  - Affected tests (`scripts.affected_tests --base f71dacb`: 78 files), `-n 1`: `2209 passed in 597.08s`.
  - Reads against plays: `22 tests, 21 controls, 0 disagreements`.
  - Each of the 8 reads dropped (None) or flipped, through `problems`: `16 of 16 mutants flagged`.
  - `plan_unknowns`: `every 997th checked: 4668; {'VALID': 4635, 'INVALID': 33}`. Pad steps: `80 courses hold one; by shape (80 in all)`, 21 shapes, 0 lines saying `no board`. Boards: 50 of 50 courses `pinned: True`, `ready`, with a code.
  - `ruff check` on the seven merged Python files: `All checks passed!`
  - `git merge-base --is-ancestor main s59-t45` and `... s59-t43 s59-t45`: both exit 0.
  - `git diff s59-t43 s59-t45 -- traxgen scripts/audit_checker_corpus.py` and the three checker test files: empty. So s59-t43's corpus audit counts hold here unchanged, and they were not re-run.
- **Decisions made inside the task:**
  - The plan's text drops "the pad-step shapes below with no board", because none are left.
  - In the doc, s59-t43's results for the s59-t42 boards come before s59-t44's section, which builds on them. s59-t44's "14 of 14" stays as written: it was true when written.
  - The 8 reads, the plan text and the doc went in the merge commit. The merged tests fail without the reads, so the merge commit would not be green alone. The report is the close commit.
  - Did not re-run `audit_checker_corpus`. The checker code is byte-identical to s59-t43's, and the brief did not ask for it.
- **For the record:**
  - `decisions.md`, on Colby's yes to merge: the step rule (s59-t38's wording) is measured on 22 boards, each played once on 2026-12-18. Refused: `UZZS7P4JUP`, `G8N55XYU7J`, `UNFJB7TCKU`, `A4Y7IGZ9TA`, `Z63IVUZ72I`, `CCAUOMFJ2F`, `PIKFZA3HCV`, `PB58NQFKR8`, `IVT28AQ8HT`. Finished: `FAMAHTUWHZ`, `JEQ3HSZ7WB`, `MEQGF78C5P`, `W7TBQ9GM7M`, `XI2C68LFDJ`, `6DYRBP6KTV`, `UI3EYKFXGP`, `PNY899VFEK`, `K28BJ44OCN`, `KIQDVEVEX3`, `2QMB978F6H`, `GIV24FTLQL`, `RV2467HHTB`. Every control finished.
  - `plan.md` item 2: every pad-step shape in the search sample is played (80 of 80 courses, 21 shapes). Still unmeasured: a pad below its neighbour, and any other piece above one.
  - The branch to fast-forward is now `s59-t45`, not `s59-t43`. It contains `s59-t43`, `s59-t38` and main.
  - `basin_closed7_control` finished by trail with a burst of 2 sparkles, under the burst's own count of 6. This is one more run where the trail decided (D117), like s59-t43's two right-switch tests at 4.
- **Friction:**
  - The brief named three conflicts with s59-t43: `PLANS[SIDE_BY_SIDE]`, the BOARDS tail and the doc table. Only the plan and the doc conflicted. The BOARDS tail merged cleanly, so the check that no test was dropped had to come from the name listing, not from the conflict markers.
- **Next:** Colby's yes to fast-forward main to `s59-t45`. After that, the `s59-t38`, `s59-t43` and `s59-t45` branches and their worktrees can be removed.
