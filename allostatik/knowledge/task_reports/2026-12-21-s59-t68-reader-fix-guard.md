# s59-t68 — the reader fix's second rule gets a guard, and tests that hold its edges (s59-t63's reviewer findings; on a branch for Colby's call)

**Status:** DONE (on branch `s59-t68`; the merge is Colby's call, and so is s59-t63's question about the four courses, which stands)

**In one paragraph:** The reviewer was right: the second rule handed the pad's one trail on wherever it ended, and on drawn pictures that made four kinds of miss read finished. The rule now hands that trail on only when it ends within one cell step, 62.5 px, of a drop piece's column. The scan was run again with the guarded reader over the same 773 runs: the same seven readings differ from the old reader, and nothing differs from s59-t63's reader. Twelve new drawn tests hold both rules' edges and the guard's limit, and every wrong version the reviewer tried now fails a test that needs no saved frames. One hole stays open and is older than the fix: the reader does not count marbles, so two marbles from one pad whose trails touch are read as one. A test pins that as an open hole, and the note specifies the board that would test it.

## Open (written before the work)

- **Goal:** A fresh reviewer of branch s59-t63 found that the new rule 2 (a lone pad trail is handed on when a CATCH's trail is judged) has no condition on where that pad trail ends, and that on drawn frames it calls four kinds of miss finished; a guard that hands the pad trail on only when it ends within one cell step of a drop piece's column changes none of the saved level readings and closes four of the five. On branch s59-t68, cut from s59-t63, add that guard, pin both rules' edges with drawn tests that need no saved frames, correct the docstring and note sentences the reviewer found wrong, and specify the one board that would test the case the guard does not close. It merges only on Colby's yes.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `tests/test_probe_twins.py`, `allostatik/knowledge/docs/s59-hidden-goal-twins.md`
- **Budget:** 2 hours; saved frames only; no emulator, no uploads; one niced process at a time
- **Done check:**
  1. *Step:* add the guard to rule 2; re-run the old-against-new scan over every saved run; add drawn tests for the reviewer's cases c2, c3, c5 (missed), c1a (pinned as it reads, named as open) and for the edges of both rules; fix the words; specify, not build, the two-port level board
  2. *True after:* the seven readings s59-t63 moved still read finished and no other saved reading differs from s59-t63's; the reviewer's drawn cases c2, c2real, c3 and c5 read missed; the two wrong versions the reviewer found passing (rule 1 at 62.5 px; rule 2 handing on a second CATCH trail that misses) each fail a named test that needs no saved frames; the docstrings no longer say a second marble's trail is always judged; the note says what the guard is, what it costs and what it leaves open
  3. *Miss cases:* a guard distance fitted to the seven with no margin stated; a drawn test that passes with the guard removed; a scan that covers fewer runs than s59-t63's and is reported as the same; the c1a case (one pad, two marbles) described as closed; a reading other than the seven changed and not named
  4. *Reads:* the reviewer's report (given in the brief) and its scratch files in the session scratchpad under review-t63/ (trail_guarded.py, synth_attacks.py, synth/, mutants.py, rebuild_scan.py, known_misses.py); s59-t63's own scan scripts under t63/; the saved runs under screenshots/
  5. *Check:* the scan's totals and the list of runs that differ from the old reader (the seven) and from s59-t63's reader (none, or each named); each mutant killed with its failing test named; the pad-trail distance of each of the seven against the guard's limit; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run

## Close

Each claim is labelled *measured* (a command printed it in this task), *measured by the reviewer*, *inferred* or *guess*. *Drawn* means a made-up picture, not a saved run.

- **What happened:**
  - The reviewer's drawn cases were put through three readers: the old one, s59-t63's and the worktree's. Its claims held (measured): c2, c2real, c3, c5 and c1a read missed under the old reader and finished under s59-t63's; c1c reads finished under all three.
  - Where pad trails end was measured on the 163 saved level runs, to choose the limit. Where the second rule's condition holds (17 runs) the pad trail ends 2.1 to 41.6 px from the column. A marble that stops on the level ends 102.9 to 118.8 px from it (the planted miss `9SJW2ZA42P`, 41 runs).
  - The guard was added: the pad's one trail is handed on only when it ends within `ON_DROP_PX`, one cell step, 62.5 px, of a drop piece's column. With it c2, c2real, c3 and c5 read missed again (measured). c1a still reads finished.
  - The scan was run again with the guarded reader over the same 773 runs with course bytes that s59-t63's two scan parts read.
  - Nine drawn test functions, twelve cases, were added, and each wrong version was run against the drawn tests alone.
  - Two docstrings and three sentences of the note were corrected, and the note got a new last section with the board specified, not built.
- **What changed:**
  - `traxgen/trail.py`: the constant `ON_DROP_PX` with the comment on what it rests on; the guard in `judge_trail` (the one handed-on line became a four-line expression); the module docstring and `judge_trail`'s docstring.
  - `tests/test_trail.py`: 12 drawn cases; two helpers gained a parameter each.
  - `allostatik/knowledge/docs/s59-hidden-goal-twins.md`: a dated pointer; three sentences of *The reader fix* corrected in place and marked, one edge added; the new last section *What a reviewer found, and the guard (s59-t68)*.
  - `tests/test_probe_twins.py` is unchanged by this task. It differs from the open commit only by s59-t63's change, which this branch carries.
- **Evidence:**
  - `task_check`: `s59-t68: in scope -- 6 files changed since open commit 4f874ad, all declared` (measured). The six are s59-t63's five, which this branch carries, and this report.
  - Tests: the 75 affected files by `scripts.affected_tests --base 4f874ad`, `-n 2` niced, after the live run ended: 2396 passed. `ruff check` on the three code files: clean (measured).
  - The guard's limit, 62.5 px (measured, 163 saved level runs). Kept side: the largest pad trail the rule meets ends 41.6 px from the column (`NXES54XAFM`), a margin of 20.9 px. The seven: `AMZOSGFDGO` 14.0, `K2VFHAFPEO` 31.5, `MH33G5AEOQ` 31.6, `3OF3VHZCM5` 35.3, `YT4A9TV4UK` 36.2, `T4345FD3PA` 36.8, `NXES54XAFM` 41.6 px. Refused side: no saved run. A drawn trail 69 px out is judged, 6 px beyond the limit; c5's marble stops 103 px out; the nearest saved stop on a level is 102.9 px out, 40.4 px beyond the limit, and the rule never meets it because no trail leaves its CATCH.
  - What the limit cannot tell (measured): three saved misses end inside it, `OFCZ3TSZ3I` at 32.6, `OCAU7YPZEU` at 35.4 and `VPV5546NC4` at 56.0 px. None has a trail leaving its CATCH, and that is what keeps them judged.
  - The scan with the guarded reader (measured; `traxgen/trail.py` sha256 `4dfec7e4...`, the committed bytes): 773 runs with course bytes, 736 with frames, the same runs as s59-t63's scan. Reads finished 558, cannot tell 109, missed 69. Label verified 519, unverified valid 32, rejected 185. Goal hidden 26.
  - Against the old reader (551, 109, 76; 512, 32, 192): seven runs differ, each from missed and rejected to finished and verified: `AMZOSGFDGO`, `YT4A9TV4UK`, `NXES54XAFM`, `T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5`, `MH33G5AEOQ`. 17 more differ only in which origin is named as a trail's owner. Against s59-t63's reader: no run differs, in reading, frame, goal-hidden mark, end points, owner names or label.
  - Wrong versions, each run against the 28 drawn cases with the file restored and its sha256 checked after (measured). Baseline: 28 passed.
    - Rule 1's cell 62.5 px wide, and 45 px wide: `test_the_catchs_cell_ends_half_a_cell_step_from_its_point` fails on the trail that starts 38 px out (3 tests fail in all). 20 px wide: the same test fails on the 27 px trail.
    - Rule 1 on either end of the trail: `test_a_stretch_on_top_that_ends_in_the_catchs_cell_below_a_drop_is_still_the_pads` fails. On any pixel in the cell: that test and the 38 px trail fail. On the far end only: 5 tests fail.
    - Rule 2 also handing on a second CATCH trail that misses: `test_two_trails_out_of_the_catch_are_both_judged` fails.
    - Rule 2 counting a CATCH trail that itself ends in a column: `test_a_catch_trail_that_ends_in_the_column_does_not_hand_the_pads_trail_on` fails.
    - Rule 2 with any number of pad trails: `test_a_second_trail_from_the_pad_is_still_judged_beside_a_trail_leaving_the_catch` fails. Without a CATCH trail, or with a CATCH that has no trail: 2 tests fail each. A CATCH trail that misses no longer a miss: 4 tests fail.
    - The guard removed: 4 tests fail, the 69 px trail of `test_the_pads_one_trail_is_handed_on_only_within_a_cell_step_of_the_column` and the tests of c2, c5 and c3. The limit at 45 px: the 56 px trail fails. At 80 px: the 69 px trail fails.
    - Rule 1 removed: 5 tests fail. Rule 2 removed: 5 tests fail.
  - Not verified: nothing was played, so the guard rests on saved frames and drawings. The reviewer's counts (839 runs, 122 level courses, 24 with the pad drawn over its CATCH, no two-port pad among them) are quoted as its measurements and were not re-run. Its statement that `render_course`, deliver's grader check and the probe judges use the bare reading is its reading of the code. The two full test files were not run under each wrong version, only the drawn cases. The proposed board is not built, so whether the app accepts it is a guess.
- **Decisions made inside the task:**
  - The limit is one cell step, the reviewer's number, kept because it sits 20.9 px past the largest finish and 40.4 px short of the nearest saved stop on a level, and because the reader already uses that yardstick twice.
  - The limit has a name, `ON_DROP_PX`, so the comment on what it rests on has one home.
  - c1a and c1c are pinned in one test whose name starts `test_open_hole`, and its docstring says it is not a wanted behaviour.
  - The edge test of rule 1 asserts who owns each trail, not the verdict, in the 38 px case: there the old s55-t70 rule misreads the stretch on top, and the test should not pin that.
  - The scan covers the 773 runs of s59-t63's scan and not the runs written since, so the three readers are compared on one set.
  - `scripts/label_corrections.py` was not touched: that waits for Colby's answer.
- **For the record:**
  - On branch `s59-t68`, not merged: s59-t63's two reader rules, with a limit on the second. The pad's one trail is handed on, when a CATCH's own trail is judged, only if it ends within 62.5 px of a drop piece's column. Grader code, Colby's gate.
  - The guard changes no saved reading: 773 runs, the same seven differ from the old reader, none from s59-t63's.
  - Open, named, not fixed: the trail reader does not count marbles. Two marbles from one launch pad whose trails touch are read as one, and the reader before s59-t63 did the same (case c1c). A reading of finished on a course whose pad launches two marbles says nothing of the second. Today the rules stand in front of this, not the reader.
  - Owed, not built: a level board with a two-port launch pad, one marble through the drop piece to the goal and one to a dead end, in two variants (ports touching, ports apart). The note specifies it and what each reading would mean.
  - A lead for closing the hole: the app draws each marble's trail in its own colour, and `scripts/probe_second_marble.py`'s judge reads by colour (s59-t59). The trail reader does not look at colour.
  - s59-t63's question stands. New since: the reviewer, a second reader of the frames, saw the marble at rest in its goal in three frames of each of the four courses (measured by the reviewer).
  - Candidate observation: "every known miss reads as before" proved nothing about the new rule, because no known miss could set the rule off. A check on a rule needs cases that reach it. s59-t63's report leaned on that sentence.
  - Candidate observation: a fresh reviewer with drawn pictures found in one pass what a scan of 773 saved runs could not, because the saved runs hold no shape the rule gets wrong.
- **Friction:**
  - The scope again left the scan, comparison and mutant scripts outside the commit. They and the reviewer's are in the session scratchpad, which is temporary.
  - A live emulator run allowed one process at a time for the first half hour, so the 28-minute scan set the pace and the tests ran after it.
- **Next:** Colby's calls, in the note: s59-t63's question about the four courses, then the merge of this branch (it carries s59-t63). If he wants the open hole tested, a task to build and play the two-port level board. `UYKOZ983K9`'s cannon stays its own task.
