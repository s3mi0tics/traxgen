# s55-t31 — how often did trail and burst agree tonight? Evidence for a D117 question

**Status:** DONE

**In one paragraph:** across 70 live runs from s55 with a course file on disk, 69 with frames, **trail and burst never disagreed where both gave a verdict**: 44 finished/finished, 1 not finished/not finished, 0 disagreements. On the 15 courses the trail reader refuses (drop, spiral, funnel, catch), the burst said 12 finished and 3 not finished. Those 3 are s55-t26's rail-fed level courses, which the frames show bouncing back (s55-t28). For Colby's call on D117: letting the burst decide for the pieces the trail cannot read would have handed out no wrong code tonight, on this evidence. The burst's known failure modes still stand: colour (s52-t20), and frame spacing (s50-t2, s55 #38).

## Open (written before the work)

- **Goal:** the trail reader refuses courses with a DROP, SPIRAL, funnel or CATCH (s55-t27), so `deliver`, which hands out only trail finishes, can never hand those out. Whether the burst may decide there is a D117 amendment, and Colby's call. This task gathers the evidence: over every live run tonight with a course file on disk, a table of trail verdict against burst verdict.
- **Scope:** none. The analysis script and its output go to the scratchpad, and the table goes into this report.
- **Budget:** 30 minutes, with no renders.
- **Done check:**
  1. *Step:* collect every s55 run (deliver manifests, rail boards, rail landings, probe_rails, trail cases, height pieces), each with its course file and newest frames, and judge both ways.
  2. *True after:* the report holds the agreement table, with the disagreements named.
  3. *Miss cases:* a run judged with the wrong course; burst counted on a run with no frames after play.
  4. *Reads:* manifests and frames on disk.
  5. *Check:* the table's totals equal the number of runs found.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** a scratchpad script (`agree.py`, output `agree_out.txt`) collected every manifest with codes: the 8 deliver runs, trail_cases, rail_cases, rail_board, rail_landings and height_pieces. For each, it took the newest frames and computed `judge_trail` with the course's own bytes (or noted it refused) and `judge_finish`. Multi-pad boards count once per board. Deliver runs read their frames beside their manifest.
- **What changed:** this report and the ledger only.
- **Evidence:** the table, by trail verdict and burst verdict:

  | trail | burst | runs |
  |---|---|---|
  | finished | finished | 44 |
  | not finished | not finished | 1 |
  | refused | finished | 12 |
  | refused | not finished | 3 |
  | unread | finished | 2 |
  | unread | not finished | 6 |
  | unread | unjudged | 1 |
  | no frames (a refused load) | | 1 |

  Total 70. Disagreements where both read: none.
- **Decisions made inside the task:** none. The policy is Colby's.
- **For the record:**
  - `plan.md`, new #42, Colby's call: may `deliver` hand out a course the trail reader refuses (drop, spiral, funnel, catch) when the burst says finished, labelled a burst finish? Evidence: this table.
  - Until then the generator should not place those pieces for `deliver`.
- **Friction:** none.
- **Next:** the session close.
