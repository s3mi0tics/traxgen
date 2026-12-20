# s59-t62 — why three turned twins read 'missed' with the celebration fired: the marble, or the reader? (analysis, no grader change)

**Status:** DONE (on branch `s59-t62`; the proposal in the note is Colby's to decide)

**In one paragraph:** In all three twins that read missed, the marble reached the goal. The trail reader misread the picture, in two different ways. A level course draws its marble's path in two stretches, one on top of the level and one on the ground, and the reader judged the top stretch as a trail of its own. By the outcome declared before play, one control pair differs, so twins verify nothing as the reader stands. The note now holds the four rounds' results, the analysis and a proposal. The reader and the grader are unchanged.

## Open (written before the work)

- **Goal:** The twins plan played on 2026-12-19 (night 20261219-223734): 24 of 25 known courses read the same turned, and 10 of 12 bucket twins were seen to finish. Three twins read missed: the level control `AMZOSGFDGO` (twin of `3QVD26IUAY` at 180 degrees) and the bucket twins `YT4A9TV4UK` (of `VJ4CM76ARU`) and `NXES54XAFM` (of `TV7WBR7QUI`). Each reads '1 of 2 trails end outside a goal' on a one-marble course, with the burst finished (9, 10 and 30 sparkles). Find out, from the saved frames and the reader's own intermediate values, whether the marble missed or the reader misread, and say exactly what in the turned picture produces the second trail. No reader or grader code changes.
- **Scope:** `allostatik/knowledge/docs/s59-hidden-goal-twins.md`, `tests/test_probe_twins.py`
- **Budget:** 90 minutes; saved frames only; no emulator, no adb; single-process CPU (a night is running).
- **Done check:**
  1. *Step:* for each of the three: where each read trail starts and ends on screen, which piece or plate sits there, what the last frames show by eye (crops saved to the scratchpad), and the same reading on its original and on a twin of the same course that read finished, where one exists; a results section added to the note with the four rounds' table and this finding.
  2. *True after:* the note says, for each of the three, 'the marble reached the goal' or 'it did not' or 'cannot tell from these frames', with the evidence; and names the reader's rule that produced the miss, by function and line; the declared outcome (one mismatched control means twins verify nothing) is restated as it applies now.
  3. *Miss cases:* calling it a reader error because the burst fired (the burst is a second opinion, D117); explaining one twin and assuming the other two; a claim about what the app drew that no saved crop shows.
  4. *Reads:* `screenshots/finish_frames/AMZOSGFDGO`, `YT4A9TV4UK`, `NXES54XAFM` and their originals' runs; `screenshots/night/20261219-223734/round_0*_judge.txt`; `traxgen/trail.py` `read_run`, `read_trail` and what they return per trail; `scripts/probe_twins.py`.
  5. *Check:* the note's results section quotes the judge lines; any new test pins a saved frame's reading as it is today (a characterization test), and passes with `-n 0`.

## Close

- **What happened:**
  - Printed the reader's own values for each of the three twins, the funnel course's original and its 120-degree twin, and the two bucket originals' own runs: every trail it walks, each trail's two ends, its owner, and what `read_run` returned.
  - `AMZOSGFDGO` (the funnel course at 180 degrees). The stretch on top of the level and the stretch on the ground are drawn 27.2 px apart, so the reader walked two trails. It gave both to the pad, because the ground stretch starts 108.4 px from the pad (`NEAR_PX` is 140) and `trail.read` asks pads before CATCHes (lines 390-399). With no trail left for the CATCH, lines 400-414 took the top stretch for a trail joined to the CATCH's and moved its end to its start, 181.7 px from the goal. `judge_trail` lines 582-586 counted that as a miss. The ground stretch ends 16.3 px from the basin.
  - `YT4A9TV4UK` and `NXES54XAFM` (one build under two titles, both at 120 degrees). The top stretch ends at the far rim of the SPIRAL's bowl, 36.2 and 41.6 px from the drop column. `judge_trail` lines 567-573 hand a trail on only within 31.2 px (`HANDOFF_PX`), so the stretch was judged and read as a miss. The CATCH's own trail ends 21.2 and 13.9 px from the goal rail, heading the way the rail catches.
  - Looked at crops of each. The marble rests in the goal in frames 08 to 10 (`AMZOSGFDGO`), 03 and 05 (`YT4A9TV4UK`) and 03 (`NXES54XAFM`), and the last frame's trail ends there.
  - Checked that each named rule alone makes the miss: with `NEAR_PX` at 100 (`AMZOSGFDGO`) or `HANDOFF_PX` at 45 (the other two) set in memory, the same frames read "1 of 1 trails end in a goal".
  - Computed the bucket build's other legal turns (60, 180, 240 degrees). None can be shown safe from the layout.
  - Wrote *What the plan showed (played 2026-12-19)* into the note, and four tests.
- **What changed:**
  - `allostatik/knowledge/docs/s59-hidden-goal-twins.md`: a dated pointer under the title, and the new last section.
  - `tests/test_probe_twins.py`: three characterization tests that pin today's reading of the three saved runs, and one test that the two bucket originals are one build. The three skip without the frames.
- **Evidence:**
  - `task_check`: `s59-t62: in scope -- 3 files changed since open commit d4ee6da, all declared`.
  - `uv run pytest -n 0 tests/test_probe_twins.py`: 154 passed. `ruff check tests/test_probe_twins.py`: clean.
  - Each new characterization test fails at its first assertion when the reader reads its run finished (the two in-memory settings above).
  - The script that explains each reading repeats `trail.read`'s walk and asserts it gets `read`'s own ends. It held on all 37 level runs of the plan.
  - Verdicts, each measured and seen: `AMZOSGFDGO` the marble reached the goal; `YT4A9TV4UK` the marble reached the goal; `NXES54XAFM` the marble reached the goal.
- **Decisions made inside the task:**
  - The tests read each twin's own folder, not its newest run, so a later replay does not change what they pin.
  - The in-memory check stays out of the tests: it would pin the reader's constants, not its reading.
  - The 10 bucket twins that read finished were not looked at by eye. The note says so.
  - The scratch scripts were not committed: they are outside the declared scope. The note gives each crop's box and frames so it can be cut again.
- **For the record:**
  - The twins plan played on 2026-12-19 (night `20261219-223734`): 46 of 46 plays loaded; flat controls 5 of 5 the same, level controls 6 of 7, height boards 13 of 13, bucket twins 10 of 12 read finished.
  - As the reader stands, twins verify nothing (the declared outcome). The cause is what the reader reads, not what the app plays: all three marbles reached their goals. The app also accepts a level on its other three corners (three twins at 180 degrees played).
  - Do not reject `VJ4CM76ARU` or `TV7WBR7QUI` on the judge's line "the rules pass a course whose twin misses". It is wrong for both.
  - Candidate observation: the reader tells a level course's two stretches apart by three fixed screen distances (12, 31.2 and 140 px) set at the one orientation the search builds. Readings that held by a pixel, all measured: `WWJ8OBU9EK` passed with its trail's pieces 12.0 px apart against a 12 px joining gap; `YAKZK3KVA9` and `F5WFRCWE6I` read missed only through lines 400-414, their ends inside the band by 0.04 and 0.48 px; the same build's two original runs were read backwards once and not once (35.7 and 27.4 px from the pad).
  - Named, not fixed: the 12 bucket courses are 10 builds. deliver handed out the same build twice under different titles (`VJ4CM76ARU` and `TV7WBR7QUI`; `GMLEHTJNTT` and `XM353ZDJNJ`).
  - Named, not fixed: the note's sections above the new one still say nothing has been played. They are kept as written, with a dated pointer.
  - The proposal in the note is Colby's: change how the reader tells the two stretches apart (who owns a trail that starts in a CATCH's cell; what counts as handed on), then play new controls with outcomes declared first, a rail-fed level among them.
- **Friction:** The scope held the note and one test file, so the scripts that printed the numbers could not be committed, and the crops had to go to a temporary folder. The note carries what is needed to redo both.
- **Next:** Colby's call on the note's proposal. If he says yes, a reader task with the two rule changes, held to the labelled runs on disk and the 4 known misses, then a control plan with a rail-fed level.
