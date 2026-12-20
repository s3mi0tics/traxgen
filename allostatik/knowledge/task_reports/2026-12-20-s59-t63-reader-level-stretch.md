# s59-t63 — the trail reader hands on the stretch on top of a level at any turn (on a branch for Colby's call: grader code)

**Status:** open

## Open (written before the work)

- **Goal:** s59-t62 showed why three turned twins read missed though the marble reached the goal: the reader judged the stretch of trail on top of the level as a second trail (`trail.read` gave a CATCH's trail to the pad and read the pad's stretch backwards; `judge_trail` did not hand the pad's stretch on when it ended at the SPIRAL's far rim, 36.2 and 41.6 px against a 31.2 px band). Build, on branch `s59-t63` only, the two rule changes s59-t62 proposes (a trail that starts in a CATCH's cell belongs to the CATCH; the pad's stretch is handed on whenever the CATCH has its own trail), and measure what they change on every run on disk. It merges only on Colby's yes: this is the grader.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `tests/test_probe_twins.py`, `allostatik/knowledge/docs/s59-hidden-goal-twins.md`
- **Budget:** 3 hours; saved frames only; no emulator, no adb; single-process niced CPU (a night is running).
- **Done check:**
  1. *Step:* the two rules in `traxgen/trail.py`, as small as they can be, with tests on the saved twin frames and on synthetic frames for each rule's edge; every run on disk with course bytes re-read by the old reader and the new, and every reading or label that moves listed with its code and why; the twins plan re-judged from its saved frames.
  2. *True after:* the three twins read finished; every other reading on disk is unchanged, or each change is listed and explained by eye from its frames; no run that was seen to miss by eye now reads finished; the 15 labelled misses and the planted misses stay missed.
  3. *Miss cases:* a rule that makes a real second trail (two marbles, a pad with two ports) disappear; a planted miss or labelled miss that now reads finished; a change measured only on the three twins; a threshold moved to fit (the 31.2 px band widened) instead of the two rules.
  4. *Reads:* s59-t62's report and the note's section 'The three that read missed'; `traxgen/trail.py` `read`, `judge_trail`, `read_run`; `scripts/score_trail_maps.labelled_runs()`; the scan script `t53-scan.py` in the session scratchpad (every run on disk through `read_run` and `label_run`); `screenshots/night/20261219-223734`.
  5. *Check:* affected tests pass (`-n 0` or `-n 2` niced); the old-against-new scan's totals and its list of moved runs quoted; `probe_twins --judge` on each of the four boards quoted.
