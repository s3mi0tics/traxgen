# s59-t13 — both buckets travel with the code: goal hidden into night.json and deliver's printout, switch-one-marble into deliver.json

**Status:** DONE

**In one paragraph:** Both of Colby's buckets now travel with every handed-out code. The *goal hidden* mark (calls 3 and 5) reaches night.json's `handed_out` entries, so `night_report` keeps it when a round's folder is gone. It also reaches deliver's printed hand-out lines. The *switch, one marble* mark (call 8) is the checker's `TrackVerdict.switch_one_marble`. It is stored in every `deliver.json` row that played and in a top-level `switch_one_marble` list. It then reaches night.json, deliver's printout, `night_report` and `night_coverage`. One table, `night_coverage.MARKS`, names both marks for every reader and printer. Labels and the hand-out rule are unchanged. Old files without the new keys read as unmarked.

## Open (written before the work)

- **Goal:** Make Colby's two buckets findable wherever a handed-out code is recorded: the *goal hidden* mark (calls 3 and 5) reaches `night.json`'s `handed_out` and deliver's printed hand-out lines, and the *switch, one marble* mark (call 8, `TrackVerdict.switch_one_marble`) reaches each `deliver.json` row and a top-level list, and `night_report` prints both.
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`, `scripts/night.py`, `tests/test_night.py`, `scripts/night_report.py`, `tests/test_night_report.py`, `scripts/night_coverage.py`, `tests/test_night_coverage.py`
- **Budget:** 90 minutes, no renders, no uploads; tests at `-n 1` (the Mac is low on memory).
- **Done check:**
  1. *Step:* carry the marks; leave labels and the hand-out rule untouched.
  2. *True after:* the s59-t3 reviewer's `night_mark.py` and `stdout_mark.py` (in `/private/tmp/claude-501/s/526551741206/scratchpad/review-t3/`) print the mark; a deliver run whose candidate the checker marks switch-one-marble stores it; old `deliver.json` and `night.json` files still read.
  3. *Miss cases:* a label or the hand-out rule changed; the mark printed but not stored; an old file fails to read.
  4. *Reads:* the reviewer's two scripts, s59-t3's and s59-t5's reports.
  5. *Check:* the named tests pass at `-n 1`, and the report quotes both reviewer scripts' output after the fix.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Ran both reviewer scripts on the unchanged worktree first. Both showed the loss:
    - `night_mark.py`: `night.read_deliver handed_out: [{'code': 'HIDDENGOAL', 'label': 'unverified valid'}]`; after the round folder was removed, `HIDDENGOAL  unverified valid`, with no mark.
    - `stdout_mark.py`: `HIDDEN0001 unverified valid`, with no mark.
  - Added `MARKS` to `night_coverage`: the two keys and the words a report prints for each. Three helpers read it: `marks_of` (a row's or entry's marks), `mark_lists` (deliver.json's top-level lists) and `mark_words` (`, goal hidden, switch one marble`).
  - `deliver.judge` keeps the checker's verdict and stores `switch_one_marble` beside `goal_hidden`. `deliver.main` writes one top-level list per mark, handed-out codes only. Each printed hand-out line now ends with its marks.
  - `night.read_deliver` gives each handed-out entry a true or false key for every mark list deliver.json holds.
  - `night_report` keeps a set of marks per code, from deliver.json or, when the folder is gone, from night.json. Its summary counts the switch bucket.
  - `night_coverage` reads each row's marks. Its first line counts the switch bucket, and each `unverified:` line names every mark it holds.
  - Found a real route for the deliver test: the first route at deliver's default depth (3 middle pieces) that the checker calls VALID with the switch mark. A depth-2 walk found none in 17,770 switch routes. At depth 3 it was the 25th switch route.
- **What changed:**
  - `scripts/night_coverage.py`: `GOAL_HIDDEN`, `SWITCH_ONE_MARBLE`, `MARKS`, `marks_of`, `mark_lists`, `mark_words`. `HandedOut.goal_hidden` became `HandedOut.marks`. The header count and the `unverified:` lines use them. Docstring.
  - `scripts/deliver.py`: the row field, the top-level lists, the printed hand-out lines, and the docstring (step 4 and the stdout paragraph).
  - `scripts/night.py`: `read_deliver` carries the marks; a `HandOut` type alias; docstring.
  - `scripts/night_report.py`: `Report.goal_hidden` became `Report.marks`; the night.json fallback carries marks; the summary and code lines; docstring.
  - Tests:
    - `tests/test_deliver.py`: one new test with a real switch-marked route through the real checker.
    - `tests/test_night.py`: one new test that night.json keeps both marks, and that an old deliver.json gives entries without mark keys.
    - `tests/test_night_report.py`: two new tests, for the switch bucket and for marks read from night.json once the folder is gone. The helper gained a `switch_one_marble` list.
    - `tests/test_night_coverage.py`: s59-t3's test moved to `marks`; one new test for the switch bucket.
- **Evidence:**
  - Reviewer scripts after the fix. Both were run from copies in `/private/tmp/claude-501/s/526551741206/scratchpad/s59-t13/` with only `TREE` and the output folder changed, and with `PYTHONPATH` set to the worktree:
    - `night_mark.py`:
      ```
      night.read_deliver handed_out: [{'code': 'HIDDENGOAL', 'label': 'unverified valid', 'goal_hidden': True}]
      with the round folder present:
        codes: 1 (0 verified, 1 unverified valid, 1 of them goal hidden)
        HIDDENGOAL  unverified valid, goal hidden
      after the round folder is removed:
        codes: 1 (0 verified, 1 unverified valid, 1 of them goal hidden)
        HIDDENGOAL  unverified valid, goal hidden
      ```
    - `stdout_mark.py`:
      ```
      rc 0
      deliver.json goal_hidden: ['HIDDEN0001']
      stdout (the hand-out):
      HIDDEN0001 unverified valid, goal hidden
      INVIEW0002 unverified valid
      ```
  - Tests: `pytest -n 1 tests/test_deliver.py tests/test_night.py tests/test_night_coverage.py tests/test_night_report.py` gave `199 passed, 1 skipped in 78.40s`. The skip is the saved-run test `no s55-t37 level run on this machine`, because the worktree has no `screenshots/`.
  - Mutants, 3 of 3 killed, each reverted after its run:
    - deliver stores `switch_one_marble: False`: the deliver test fails with `At index 0 diff: ('verified', False, False) != ('verified', False, True)`.
    - `read_deliver` reads no mark lists, which is the original loss: the night test fails with `At index 0 diff: {'code': 'UP00000000', 'label': 'verified'} != {'code': 'UP00000000', 'label': 'verified', 'goal_hidden': False, 'switch_one_marble': True}`, and the gone-folder report test fails because it gets `codes: 3 (1 verified, 2 unverified valid)`.
    - `night_report`'s fallback ignores night.json's marks: the gone-folder test fails the same way.
  - Old files: night.json entries without mark keys read unmarked (`CCCCCCCCCC  unverified valid` in the gone-folder test). A deliver.json without the lists gives entries of `{code, label}` only (the night test's second round, and the existing exact-dict assertions in `test_night_json_holds_every_finished_round_when_the_runner_crashes`). Rows without the keys read unmarked in `night_coverage` (its existing tests).
  - `ruff check` is clean on all 8 files.
  - `scripts.affected_tests --base 15462f7` names 13 files. I ran only the 4 in scope, as the memory rule says. I read the other 9 (`test_palette_survey`, `test_piece_timing`, `test_probe_hidden_miss`, `test_probe_level_miss`, `test_probe_pillar_curve`, `test_probe_race`, `test_race_result`, `test_race_search`, `test_render_course_script`) for the shapes this change touches. None compares `deliver.judge`'s dict, builds `HandedOut` or reads `goal_hidden`. They were not run.
  - `task_check`: `s59-t13: in scope -- 8 files changed since open commit 15462f7, all declared`.
- **Decisions made inside the task:**
  - The marks live in one table, `night_coverage.MARKS`. Before this, every printer had its own `if goal_hidden` branch. `night_coverage` is the lowest of the four modules, and deliver already imports it, so deliver cannot be the home.
  - `HandedOut.goal_hidden` became `HandedOut.marks`, a frozenset of keys. Its two callers moved in the same change.
  - A night.json entry gets a mark key only for the lists its deliver.json holds, set to true or false. A missing key means the file predates the mark, so "not recorded" stays different from "not marked".
  - The switch mark is stored on every row that played, whatever its label, because it belongs to the course's rule verdict. The top-level list holds handed-out codes only, as s59-t3's `goal_hidden` list does.
  - A row that never played carries neither mark. `judge` returns before the checker runs, as it did before. Running the checker earlier for such rows would add a way for a planted miss to read "error" instead of "no run", and night.py counts that as a grader alarm.
  - The printed words are `switch one marble`, with no comma, because marks are listed with commas.
  - A verified code with a mark prints its label: `CODE verified, switch one marble`. An unmarked verified code still prints alone.
  - `night_report` keeps s59-t3's wording, `1 of them goal hidden`, and adds `; N switch one marble`, because the switch mark spans both labels.
  - `night_coverage` still lists only unverified codes. A verified switch-marked code shows in its count only; `night_report` lists every code.
- **For the record:**
  - Call 8's decision row (D104's new wording, s59-t5) gains: the *switch, one marble* mark is stored in each `deliver.json` row that played and in its top-level `switch_one_marble` list. It is carried into night.json's `handed_out` and printed by deliver's hand-out, `night_report` and `night_coverage` (s59-t13).
  - D134's call 3 and 5 amendment (s59-t3) gains: night.json's `handed_out` entries carry `goal_hidden`, so the bucket outlives a round's folder, and deliver's printed hand-out names it (s59-t13). This closes the first item of s59-t3's *named, not fixed*.
  - Named, not fixed:
    - `render_course`'s sidecar still keeps no marks (already named by s59-t3).
    - The reviewer's scripts put their own `tree` folder first on `sys.path`, so `PYTHONPATH` alone does not point them at another checkout.
- **Friction:**
  - Each reviewer script hard-codes its tree path and output folder. I copied both with `sed` and changed those two lines only, and a `diff` shows nothing else changed.
  - The Mac was low on memory, so every test run went one at a time at `-n 1` or `-n 0`, and the 9 affected files outside scope were read, not run.
- **Next:**
  - The main session verifies and merges. The first live deliver round after the merge is the first to write the `switch_one_marble` keys.
  - Run the 9 affected test files outside scope once memory allows: `uv run python -m scripts.affected_tests --base 15462f7 --run`.
