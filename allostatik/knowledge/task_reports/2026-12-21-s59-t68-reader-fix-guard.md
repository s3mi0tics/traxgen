# s59-t68 — the reader fix's second rule gets a guard, and tests that hold its edges (s59-t63's reviewer findings; on a branch for Colby's call)

**Status:** open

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
