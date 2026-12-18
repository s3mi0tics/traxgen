# s59-t30 — a seen finish whose goal sits under a level goes in the goal-hidden bucket (morning item 6b, on a branch for Colby's yes)

**Status:** open

## Open (written before the work)

- **Goal:** Build the AI's pick for morning item 6(b) on branch `s59-t30`: where a goal sits under a level's plate and the last frame sees the trail end in it, the course is no longer verified on sight; it reads like every other hidden goal (unverified valid with the *goal hidden* mark when the rules call it VALID), so verified always means the camera saw it and the rules agree. It merges only on Colby's yes.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `tests/test_probe_hidden_miss.py`, `scripts/eval_hidden_miss.py`, `tests/test_eval_hidden_miss.py`
- **Budget:** 90 minutes; no renders, no uploads; tests with `-n 1` (a night is running on the emulator).
- **Done check:**
  1. *Step:* change `trail.read_run`/`label_run`'s goal-under-plate path so a seen trail end there is goal hidden, not a verified finish; flip the test that pins today's behaviour; add the reviewer's case (E6YBPSFZ9B's route with its goal rail turned, a dead end by the rules, must not read verified).
  2. *True after:* the 4 labelled finishes s59-t3 named move from verified to unverified valid, marked goal hidden; no labelled miss changes; the reviewer's dead-end case reads not verified; a goal clear of any level is unchanged.
  3. *Miss cases:* a goal clear of the level moves too; the planted level miss `9SJW2ZA42P` changes reading (it must stay a seen miss, rejected); a rules-INVALID course gets the goal-hidden mark (the mark is only for courses waiting on rule verification).
  4. *Reads:* `traxgen/trail.py`; s59-t3's report (questions for Colby, 2); the morning report item 6; `scripts/eval_hidden_miss.py --all` as the before/after scorer over the labelled runs.
  5. *Check:* affected tests pass with `-n 1`; `eval_hidden_miss` before/after counts quoted, showing exactly the 4 moves.
