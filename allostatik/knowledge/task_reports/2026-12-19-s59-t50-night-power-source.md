# s59-t50 — the night runner reads the power source before every boot, and stops on battery (on a branch for Colby's yes)

**Status:** DONE

## Open (written before the work)

- **Goal:** On branch `s59-t50`: `scripts.night` reads `pmset -g batt` before every boot, beside swap, memory and load, and records the power source and battery percent in night.json; `scripts.night_report` prints them. Before a boot on battery power, the night stops with its own reason and exit code, so a night never runs the Mac into hibernation again (2026-12-18, 15:52 to 17:13: 1% battery, an 82-minute 'stall'). The reading is harness code; the stop is a new D132 stop rule, so the branch merges only on Colby's yes.
- **Scope:** `scripts/night.py`, `tests/test_night.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 60 minutes; no renders, no adb, no live night; tests with `-n 1`.
- **Done check:**
  1. *Step:* a parser for `pmset -g batt` (AC, battery, unreadable) with tests on real output text; each round's pre-boot reading gains the power source and percent; a boot on battery stops the night before it starts, with a reason in night.json and a new exit code in the docstring's list; `night_report` prints the reading per round; old night.json files without the field still read.
  2. *True after:* a night on AC behaves exactly as before; a night whose pre-boot reading says battery boots nothing more and says why; an unreadable reading is recorded and does not stop the night (the Mac without a battery, a desktop, reads no battery line).
  3. *Miss cases:* stopping on an unreadable reading; reading power once at the start instead of before every boot; a resume that skips the check; an old night.json that no longer reads.
  4. *Reads:* `pmset -g batt` on this Mac (AC and battery shapes); `scripts/night.py`'s pre-boot readings (swap, memory, load); `scripts/night_report.py`.
  5. *Check:* affected tests pass with `-n 1`; a dry run's output unchanged on AC.

## Close

### What happened

`scripts.night` now runs `pmset -g batt` on every pass of its loop, just before the pre-round rules. `parse_power` turns the output into a `Power` (source AC or battery, and a percent or None). `read_or_none` turns a failed read or unparsable text into None. The battery check went into `stop_before`, next to the window and the upload cap. That puts it ahead of a boot, a resume's first boot and a swap wait. After a wait resumes the night it runs again on the next pass. Each round's pre-boot reading in night.json now has `power_source` and `battery_pct`. `night_report` adds `; power AC 100%` to each round line.

I made the tests' fake readers prove themselves with two mutants. Removing the battery stop failed 4 tests. Stopping on an unreadable reading failed both unreadable cases.

### What changed

- `scripts/night.py`: `PowerSource`, `Power`, `parse_power`, `read_power`, `power_words` and `UNREADABLE`. Also `Stop.ON_BATTERY` (exit 8), a `power` argument on `stop_before`, `run_night` and `main`, and two `RoundResult` fields. The docstring's stop rules and exit codes are updated.
- `scripts/night_report.py`: `power(r)`, added to deliver and probe round lines. The docstring is updated.
- `tests/test_night.py`: the `_night` and `_resume` helpers and the one direct `--resume` call inject `power=lambda: AC`, so no test reads this Mac's real power state. There are 14 new test cases and an extended old-night.json test.
- `tests/test_night_report.py`: one new test.

### Evidence

- Affected tests (`affected_tests --base 8171e21` lists 7 files; run with `pytest -n 1`, since `affected_tests` takes no `-n`): `367 passed, 2 skipped in 65.12s`.
- `ruff check` on the four files: `All checks passed!`
- `night --dry-run --until 23:59`: `84 round(s) fit by estimate before 2026-12-19 23:59 (6 in the plan, repeating); up to 560 of 750 uploads`. The dry run reads no power and prints no new line. `test_dry_run_prints_the_schedule_and_the_command_and_runs_nothing` still passes with its exact lines. This run came before the last docstring-only edit.
- `read_power()` on this Mac, live: `Power(source=AC, percent=100)`.
- Mutants: no battery stop, 4 failed; unreadable stops, 2 failed.

### Decisions made

- A desktop Mac's output (no battery line) reads as source AC with no percent, not as unreadable. That is what the brief says. The open half's done check put it under unreadable.
- Any source other than AC or battery, such as `UPS Power`, is unreadable, so it stops nothing. The brief says anything else is unreadable.
- An unreadable reading is stored as `"unreadable"`, not null. A null `power_source` means a round from before s59-t50, so a resumed old night's rounds do not show as unreadable in the report.
- The check sits in `stop_before`, after the window and the cap. A window that has ended still exits 0, and three dead boots on battery stop at once instead of waiting out a swap hour with the display held on.
- The stop's detail is `round <name> would boot on battery 41%`.
- The dry run is unchanged. No power-rule line was added, so the "dry run unchanged on AC" check holds literally.

### For the record

- `decisions.md`: a new D132 stop rule, awaiting Colby's yes. Before every boot (a resume's first one included), `pmset -g batt` saying battery power stops the night: `Stop.ON_BATTERY`, `"on battery power"`, exit 8. An unreadable reading is recorded and stops nothing. Cause: on 2026-12-18 a night ran the battery to 1% and the Mac hibernated from 15:52 to 17:13. The runner saw an 82-minute stall and nothing said why. `caffeinate -di` does not prevent that.
- `plan.md` / environment: night.json rounds carry `power_source` (`AC` or `unreadable`; null before s59-t50) and `battery_pct`. `night_report` prints them. Exit codes are now 0, 2, 4, 5, 6, 7, 8 and 130.
- `observations.md`: none.

### Next task

Colby's yes or no on the stop rule, then merge `s59-t50`. If he wants UPS power to stop the night too, that is a one-line change to `POWER_SOURCE` and `parse_power`.
