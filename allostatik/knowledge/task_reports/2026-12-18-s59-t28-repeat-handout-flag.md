# s59-t28 — night_report flags a code handed out by more than one round

**Status:** DONE

**In one paragraph:** `night_report` now prints a `REPEAT:` line for each code that two or more rounds of a night handed out. The line names the rounds and sits right under the `codes:` count, so a reader of that count sees it. On s58's second night (`20261208-000830`) it prints five lines, one for each code that round 6 handed out again after round 3. Those are the five repeats s58-t67 found by reading deliver.json files by hand. The first night has one round and prints none. Nothing else in either report changed. s59-t2 fixed the cause (each round now gets its own seed). This line is the alarm if a repeat comes back some other way.

## Open (written before the work)

- **Goal:** Build the cheap always-on signal s59-t2 named: `night_report` prints a warning line for any code a night handed out in more than one round (s58's repeat was found only by reading deliver.json files by hand, s58-t67).
- **Scope:** `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 60 minutes; no renders, no uploads; tests with `-n 1` (a night is running on the emulator).
- **Done check:**
  1. *Step:* `night_report` collects handed-out codes per round and prints one line per code seen in two or more rounds, naming the rounds; tests.
  2. *True after:* s58's first night (`screenshots/night/20261207-231939`) reports its repeated codes; a night with no repeats prints no such line; the rest of the report is unchanged.
  3. *Miss cases:* a code listed twice inside one round counts as a repeat; probe rounds (no hand-outs) break it; the warning goes to a place the summary line does not show.
  4. *Reads:* `scripts/night_report.py`, `screenshots/night/*/night.json` and each round's `deliver.json`, s58-t67's report.
  5. *Check:* affected tests pass with `-n 1`; `uv run python -m scripts.night_report screenshots/night/20261207-231939` shows the repeat line, quoted in the report.

## Close

- **What happened:**
  - I ran the report on both s58 nights before the change and saved the output, so the after-run could be diffed against it.
  - I wrote the test first. It failed as predicted: the line after the `codes:` count was the first code line, `'AAAAAAAAAA  verified' != 'REPEAT: AAAAAAAAAA handed out in rounds 1, 3'`.
  - In `build()`'s existing loop over rounds, each round that is not a probe adds its codes to a map from code to the set of rounds that handed it out. A round's codes are its night.json `handed_out` list plus its deliver.json `delivered` list, when that file is there. These are the two sources the report already reads codes from. Probe rounds are skipped there already, so they add nothing.
  - After the `codes:` line, the report prints `REPEAT: <code> handed out in rounds <i>, <j>` for each code with two or more rounds. The lines come in the order the codes were first handed out, and the rounds are sorted.
- **What changed:** `scripts/night_report.py` (`build()`, the module docstring), `tests/test_night_report.py` (one new test, plus one assertion in the probe-round test).
- **Evidence:**
  - `task_check`: `s59-t28: in scope -- 2 files changed since open commit 9cda140, all declared`
  - `affected_tests --base 9cda140` named `tests/test_night_report.py`; `pytest -n 1 -q` on it: `17 passed in 0.57s`. `ruff check` on both files: `All checks passed!`
  - `uv run python -m scripts.night_report screenshots/night/20261208-000830 --no-coverage`, diffed against the same command before the change. These are the only added lines, right after `codes: 17 (17 verified, 0 unverified valid)`:

    ```
    REPEAT: OA59BR6E6Y handed out in rounds 3, 6
    REPEAT: LO48JC6O4T handed out in rounds 3, 6
    REPEAT: LCVLT59LYI handed out in rounds 3, 6
    REPEAT: SK44YPFIDB handed out in rounds 3, 6
    REPEAT: 4T7UYZVG8R handed out in rounds 3, 6
    ```

    That agrees with s58-t67: "The night lists 22 hand-outs, but only 17 codes: round 6 handed out five of round 3's codes again." Round 3's other three codes (G7V2FQJ4LO, ISTCCJG9JZ, 6XZTW2OELC) never played in round 6, so round 6 did not hand them out and they get no line.
  - The same diff on `screenshots/night/20261207-231939`: no difference (diff exit 0). That night has one round.
- **Decisions made inside the task:**
  - A code listed twice inside one round counts as one hand-out by that round, not a repeat. The map holds a set of rounds per code, and a line needs two different rounds. The test pins this with a round whose night.json lists `CCCCCCCCCC` twice.
  - `--also` folders are not rounds and have no round number, so they do not count toward a repeat. The docstring says so.
  - The warning goes directly under the `codes:` count. The count is the number a repeat distorts (22 hand-outs read as 17 codes), so the reader of that line sees the reason on the next line.
  - The prefix is upper case, like the report's other alarms (`MISSED`, `DEAD`).
  - The per-round codes join night.json and deliver.json. This matches the report's own code count, which reads deliver.json and falls back to night.json.
- **For the record:**
  - s59-t28: `night_report` prints `REPEAT: <code> handed out in rounds <i>, <j>` under the `codes:` count for any code that two or more of the night's rounds handed out. On s58's night `20261208-000830` it names the five codes rounds 3 and 6 both handed out, the repeat s58-t67 found by hand. A code a round lists twice counts once. `--also` folders and probe rounds add nothing.
- **Friction:**
  - The open half's done check names the wrong night: "s58's first night (`screenshots/night/20261207-231939`) reports its repeated codes". That night has one round and no repeats. The repeats are in `20261208-000830`, as s58-t67's report says ("Block B is night rounds 3 to 6 in `screenshots/night/20261208-000830/night.json`"). The kickoff brief said "one of s58's nights", so I checked both and quote the one with repeats.
- **Next:** Merge. The next night's report shows the alarm in use. With s59-t2's per-round seeds a repeat should not happen, so any `REPEAT:` line from now on means something else is wrong.
