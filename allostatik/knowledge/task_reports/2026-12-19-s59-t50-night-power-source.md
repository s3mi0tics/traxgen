# s59-t50 — the night runner reads the power source before every boot, and stops on battery (on a branch for Colby's yes)

**Status:** open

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
