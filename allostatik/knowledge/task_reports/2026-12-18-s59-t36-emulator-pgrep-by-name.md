# s59-t36 — the emulator-down check matches the emulator's process name, not any command line that mentions it

**Status:** DONE -- the emulator-down check matches the emulator's process name, so a shell that mentions it no longer blocks a boot.

**In one paragraph:** At 13:09 the day night's round 12 refused to boot: `kill_emulator` saw a "survivor", pid 63548, which was the main session's own waiting shell. Its command text contained `qemu-system`, and `running_emulator_pids` ran `pgrep -f`, which matches whole command lines. Stopping that shell let round 13 boot at once. `pgrep` without `-f` matches the process name, which macOS shows as `qemu-system-aar` for the emulator and `zsh` for a shell.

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

## Close

- **What happened:** Round 12's log: `FAIL emulator_down measured: adb emu kill failed (error: could not connect to TCP port 5554: Connection refused); waited on pgrep anyway; still up after 60s; survivors 63548`, then `EmulatorLifecycleError: refusing to boot over a running emulator`. `ps` showed 63548 as a `/bin/zsh -c ...` shell, 12 min old: the follow-up waiter, whose text held `pgrep -lf qemu-system`. Round 13's log after the waiter stopped: `PASS emulator_down ... process gone after 15.4s`, then the boot.
- **What changed:** `scripts/emulator.py` (`running_emulator_pids` drops `-f`; the comment and docstring say why); `tests/test_emulator.py` (the argv pin).
- **Evidence:** `pgrep -l qemu-system` with the emulator up: `65966 qemu-system-aar`. `tests/test_emulator.py tests/test_emulator_session.py`: 43 passed. ruff clean. `s59-t36: in scope`.
- **Decisions made inside the task:** The name match keeps the prefix, as the old comment wanted for an SDK rename.
- **For the record:**
  - The day night's round 12 (2026-12-18 13:09) is a dead boot the main session caused, not the phone or the Mac: exclude it from any dead-boot count (#70's evidence, s59-t31's census, the swap rule's history).
  - Named, not fixed (outside the scope): `scripts/mutation_specs/s30_emulator_lifecycle.py`'s pgrep mutation still names the old `-f` line, so that historical spec no longer applies.
- **Friction:** The cause was the session's own command; the harness gave the pid, and `ps` named it in one step.
- **Next:** None.
