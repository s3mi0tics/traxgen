# s59-t62 — why three turned twins read 'missed' with the celebration fired: the marble, or the reader? (analysis, no grader change)

**Status:** open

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
