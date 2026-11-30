# s54-t7 — which goal-rail rule tells a finish from a marble stopped at the rail's foot

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** evidence for Colby's answer to s54-t6's question. Offline, on every labelled run saved on disk, test goal-rail rules that use the rail's direction and see whether any of them separates finishes from s54-t6's stopped-at-the-foot miss without breaking a known finish. No change to `traxgen/trail.py`.
- **Scope:** none in this checkout. Prototypes live on their own branches, and the dataset and results live in the session scratchpad.
- **Budget:** one workflow: a dataset builder, three prototype runners (Opus, Fable, Sonnet), and one verifier per prototype.
- **Done check:**
  1. *Step:* build a labelled set (frames dir, course bytes, and a per-pad truth with its source); run each rule on it; rerun each rule's evaluation independently.
  2. *True after:* for each rule, a confusion table over the labelled pads, with the misses `NEJM79WSO7` (two runs) and `WLTPUBTGFJ`'s pad (-6,4) among them.
  3. *Miss cases:*
     - A rule fitted to the s54 miss alone, which therefore can't be wrong on it.
     - Labels taken from the rule under test rather than from the burst, the frames or the record.
     - An evaluation nobody reran.
  4. *Reads:* the dataset JSON with a source per label; each runner's script and printed table; each verifier's rerun.
  5. *Check:* every rule's table is reproduced by its verifier, and the report states for each rule how many labelled finishes it breaks and how many misses it catches.
- **Outcomes declared before any live run:** none, because there is no live run.
