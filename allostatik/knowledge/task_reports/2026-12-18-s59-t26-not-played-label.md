# s59-t26 — a course that never played is labelled not played (morning item 5, built on a branch for Colby's yes)

**Status:** DONE (on branch `s59-t26`; merges only on Colby's yes to morning item 5)

**In one paragraph:** A course whose load failed, or that saved no frame after play, used to be labelled `rejected`, the same word as a course seen to miss. On this branch it is labelled `not played`. Nothing else moves. The label is not one that gets handed out. The verdict stays `no run`, and that is what the planted-miss grader and the night's grader alarm read, so neither changes. A course that played but whose stop square never showed (`label_run`'s "run not judged") is still `rejected`. Older records that say `rejected` / `never played` still read, because no reader turns a stored label back into the enum.

## Open (written before the work)

- **Goal:** Build s59-t2's proposal on branch `s59-t26`: a new `RunLabel` value `not played` for a course that never loaded or got no frame after play, in place of `rejected`; not in `HANDED_OUT`, so the hand-out rule does not change. It merges only on Colby's yes to morning item 5.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `scripts/deliver.py`, `tests/test_deliver.py`
- **Budget:** 90 minutes; no renders, no uploads; tests with `-n 1` (a night is running on the emulator).
- **Done check:**
  1. *Step:* add `RunLabel.NOT_PLAYED`; `deliver.judge` gives it to a never-played candidate; tests for both; affected tests pass.
  2. *True after:* a never-played candidate reads `not played`; a seen miss still reads `rejected`; the planted-miss grader and `night.grader_alarm` still key on the verdict `no run` and do not change; nothing labelled `not played` is handed out.
  3. *Miss cases:* the new label leaks into `HANDED_OUT`; a played-but-UNJUDGED run (`trail.label_run`'s 'run not judged') changes label; a stored record with `rejected`/`never played` stops reading.
  4. *Reads:* `trail.RunLabel`, `deliver.judge`, `deliver.HANDED_OUT`, `deliver.grade_planted_miss`, `night.grader_alarm`; s59-t2's report, *For the record*.
  5. *Check:* the affected tests (`scripts.affected_tests --base <open commit>`) pass with `-n 1`; a test pins that `not played` is not in `HANDED_OUT`.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I wrote three tests first and watched them fail (`FinishLabel` had no `NOT_PLAYED`; `deliver.judge` returned `rejected`). Then I applied s59-t2's diff: the new label in `trail.py`, and `deliver.judge`'s two never-played returns switched to it. The existing hand-out test's fifth row (a load that failed) now reads `not played`. Then I read every place that reads a stored label. None breaks, and none is in this task's scope.
- **What changed:**
  - `traxgen/trail.py`: `FinishLabel.NOT_PLAYED = "not played"`. `REJECTED`'s comment now says it played. The class docstring says "a course", not "a played course". `HANDED_OUT` is unchanged.
  - `scripts/deliver.py`: `judge` labels a failed load (`never played`) and a run with no frame after play (`no frames after play`) as `not played`. The verdict stays `no run` and the reasons stay as they were. The module docstring's step 4 names the new label.
  - `tests/test_trail.py`: one test. `not played` is the value, and it is not in `HANDED_OUT`.
  - `tests/test_deliver.py`: one test with two cases. `judge` on each never-played record gives verdict `no run`, label `not played`, its reason, and `delivered` False. The hand-out test's expected labels changed `rejected` to `not played` for the failed load.
- **Evidence:**
  - `s59-t26: in scope -- 5 files changed since open commit b88e2de, all declared`
  - The 68 affected test files (`scripts.affected_tests --base b88e2de`), `-n 1`: `1838 passed in 460.32s`.
  - `ruff check` on the four files: all checks passed.
  - Still `rejected`, and still tested: a seen miss (`test_a_trail_seen_to_miss_is_rejected_whatever_the_rules_and_burst`) and "run not judged" (`test_everything_else_is_rejected`).
  - The grader still keys on the verdict: `test_a_planted_miss_that_never_played_delivers_nothing` (`failed: planted miss NEJM79WSO7 not judged`) passes unchanged, and `night.grader_alarm` (line 548) reads `v.get("verdict") != "no run"`.
- **Decisions made inside the task:**
  - The value lives on `FinishLabel`, the enum. The open half and the brief call it `RunLabel.NOT_PLAYED`, but `RunLabel` is the dataclass that holds a `FinishLabel`. s59-t2's diff names `FinishLabel` too.
  - `label_run` never returns `not played`. Only `deliver.judge` knows the load failed. `label_run` is only called on a run that loaded and saved frames.
  - The docstring's `rejected` line keeps the burst-could-not-judge case. s59-t2's proposed wording dropped it, but that path is still `rejected`.
- **Readers of stored labels, checked (none changed, none in scope):**
  - `night.read_deliver`, `night_report.add_codes` and `night_coverage` read only the `delivered` / `unverified` lists.
  - `night.grader_alarm` and `deliver.grade_planted_miss` key on the verdict `no run` first.
  - `probe_hidden_miss.Judged.handed_out` checks membership in `HANDED_OUT`.
  - `deliver.hand_out` ranks only delivered rows.
  - Nothing calls `FinishLabel(...)` on a stored string, so an old `rejected` / `never played` row still reads.
- **For the record:**
  - If Colby says yes to morning item 5 and this merges: deliver.json rows for a course that never loaded, or saved no frame after play, say `not played` from then on. Rows before the merge say `rejected` with `label_reason` `never played` or `no frames after play`. Read the reason, not the label, to tell them apart across the boundary.
  - Broken window, not fixed (out of scope): `scripts/eval_hidden_miss.py`'s `Table.row` loops over `trail.FinishLabel` and is typed `tuple[int, int, int]`. It now returns four counts. The printer reads only the first three, and the fourth is always 0 there because `label_run` never gives `not played`, so nothing breaks. The type is now wrong.
- **Friction:** The open half's *Step* and *Reads* say `RunLabel.NOT_PLAYED` and `trail.RunLabel`. The enum is `FinishLabel`. I followed s59-t2's diff.
- **Next:** Colby's yes or no on morning item 5. On yes, merge `s59-t26`. Nothing else depends on it.
