# s59-t67 — the corrected step rule answers only for the shapes the app has played (s59-t64's reviewer findings; on a branch for Colby's call)

**Status:** open

## Open (written before the work)

- **Goal:** A fresh reviewer of branch s59-t64 found that the corrected step rule reads VALID on open-side shapes no play has tested: the two-rail search (deliver's rails rounds, generate --search --rails) builds a pad 4 or 6 to 16 up, a lower piece on stackers, and a pad whose marble leaves by a rail, and three wrong versions of the rule pass every test. On branch s59-t67, cut from s59-t64, make the rule answer UNMEASURED outside the shapes that were played, keep every verdict on the one-rail search as s59-t64 left it, pin the edges with tests, and correct the overstated sentences. It merges only on Colby's yes.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `tests/test_probe_step_sample.py`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 2 hours; saved frames and course bytes only; no emulator, no uploads; one niced process at a time
- **Done check:**
  1. *Step:* state the played shapes from the played records (lower piece on the plate or raised, the fall from pad to piece, open or closed side, the pad's marble leaving by a piece at its height or by a rail); make the pad-step rule answer only inside them and UNMEASURED outside; count what changes against branch s59-t64 and against main over the one-rail search and over a stated sample of the two-rail search; add tests at each edge; fix the sentences the reviewer found overstated
  2. *True after:* every one-rail search course reads as on s59-t64 (0 changed, or each change named and explained); an open side outside the played shapes reads UNMEASURED; the reviewer's three surviving wrong rules (A, H, K) each fail a test; the note and the comments say 22 of 24 and 11 of 12 were read finished, not all; the note gives Colby one choice in plain words with the counts
  3. *Miss cases:* an envelope drawn from the rule's own assumptions and not from the played records; a guard that leaves a two-rail unplayed open shape VALID; a one-rail verdict changed without being counted; closed-side verdicts that main already gives changed silently (count them and say so; change them only in a separate commit, named as a second choice); tests that pin only the played points again
  4. *Reads:* the reviewer's report (given in the brief) and its scratch outputs in the session scratchpad under review-t64/; plan_unknowns --played on the branch; the step boards' and the sample's course bytes; main's and s59-t64's track_graph.py
  5. *Check:* plan_unknowns --played still reads 96 of 99 as played with the same 3 named; a count line for each search (changed against s59-t64, changed against main); each of the three wrong rules killed, with the failing test named; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run
