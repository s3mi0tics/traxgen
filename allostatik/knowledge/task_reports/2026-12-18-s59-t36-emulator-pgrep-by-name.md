# s59-t36 — the emulator-down check matches the emulator's process name, not any command line that mentions it

**Status:** open

## Open (written before the work)

- **Goal:** The day night's round 12 died at 13:09 because `running_emulator_pids` runs `pgrep -f qemu-system`, which matched a waiting shell of the main session whose command text contained 'qemu-system'; the session refused to boot 'over a running emulator'. Match the process name instead (`pgrep qemu-system`, which macOS shows as `qemu-system-aar`), so no other program's text can block a night.
- **Scope:** `scripts/emulator.py`, `tests/test_emulator.py`
- **Budget:** 20 minutes; no renders; tests with `-n 0` on the one file.
- **Done check:**
  1. *Step:* drop `-f` from the pgrep call; update the test that pins the argv; a test that the argv carries no `-f`.
  2. *True after:* `pgrep -l qemu-system` lists the running emulator (measured 13:12: `65966 qemu-system-aar`) and no shell; tests pass.
  3. *Miss cases:* the name match misses the real emulator (it does not: measured above); another caller still uses `-f`.
  4. *Reads:* `scripts/emulator.py` `running_emulator_pids`; round_12.log in `screenshots/night/20261218-120339/`.
  5. *Check:* `tests/test_emulator.py` passes; `pgrep -l qemu-system` output quoted.
