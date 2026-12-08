# s58-t19 — night runner, block A (to 02:30)

**Status:** DONE

**In one paragraph:** The night runner ran unattended and stopped itself on a D132 rule, which is what it was built to do. Round 1 (cover, 12 candidates) handed out 12 of 12, all verified, in 15.5 minutes, and coverage of the 95 placements reached MET. Before round 2's boot the runner read swap at 5.87 GB and stopped (exit 3, `stopped: swap over 5 GB before a boot`). D132 says stop and ask, so no boot followed; the question waits for Colby.

## Open (written before the work)

- **Goal:** Run the night runner unattended until 02:30, rotating cover, levels, rails, with-climb, a random palette and plain rounds, under D132's stop rules.
- **Scope:** nothing beyond the ledger and this report; the plan is `screenshots/night/s58-blockA.json` and the night writes `screenshots/night/<stamp>/night.json` (both gitignored). Runs from its own worktree at the open commit.
- **Budget:** until 02:30; at most 124 uploads by the runner's estimate.
- **Done check:**
  1. *Step:* `caffeinate -di uv run python -m scripts.night --plan screenshots/night/s58-blockA.json --repeat --until 02:30`.
  2. *True after:* `night.json` lists every round with its exit code, handed-out codes and their labels, uploads, and the stop reason; the night ended on a D132 stop rule or the window.
  3. *Miss cases:* a round's codes counted without labels; a grader alarm that did not stop the night; the window overrun; a stop with no reason written.
  4. *Reads:* `night.json`, each round's `deliver.json`, `night_coverage`.
  5. *Check:* `night.json` names a stop reason; summed over rounds it reports codes handed out by label, uploads, and boots; and every handed-out code's round says `grader: ok`.
- **Outcomes declared before any live run:** each round's `min_handed_out` in the plan (cover 6 of 12, levels 4 of 10, rails 5 of 10, with-climb 2 of 5, palette 1 of 4, plain 6 of 10); no grader alarm; the night ends on the 02:30 window; coverage reaches 0 of 95 missing within the first cover round.

## Close

- **What happened:** started 23:19:39 from this worktree; round 1 `deliver --cover --count 12 --candidates 12`, exit 0, grader ok, 12 uploads, 15.5 min; handed out BF7CZMNM3W, F4AKMIK88B, YYXPAKYOVJ, D2W95RBJGP, TV7WBR7QUI, XM353ZDJNJ, 3EFPHV79PV, JLD9WUDPN6, SN6DIVM8ZQ, PEM5A8ZWZU, 7FKXQG8EQ3, S8Y8J8V68X, all verified. The swap stop fired at about 23:35. Swap had risen from 0.4 GB at 22:38 to 5.9 GB, with memory free falling from 62% to 34%: this session's agents running test suites in parallel, and other Claude sessions on the Mac (other projects' workers and a vitest run).
- **What changed:** this report only; `screenshots/night/20261207-231939/night.json` and the round's deliver folder (gitignored).
- **Evidence:** `s58-t19: in scope -- 1 files changed since open commit ff79cce, all declared`; night exit 3; `night.json` stop reason `swap over 5 GB before a boot: swap used 5.87 GB`; `night_coverage`: coverage MET.
- **Decisions made inside the task:** honour the swap stop as written: no restart without Colby, though swap is a sticky number on macOS and memory free was still 34%.
- **For the record:** D132's swap rule fired on its first night, and the runner reported it with its reading. Declared outcomes: round 1 met (12 of 6); no grader alarm; the night did not reach its 02:30 window. Coverage MET at 23:35, three rounds after `--cover` was built (s57-t18), with every code verified. Candidate for Colby: should the swap rule read memory pressure, or should the session cap its own parallel test runs on render nights? (#70's evidence was 18 GB of swap with boots failing; tonight's 5.9 GB came with clean boots.)
- **Friction:** none in the runner; the stop is the session's doing (agent fan-out during a render night).
- **Next:** Colby's answer to the swap stop; offline work for the rest of the night.
