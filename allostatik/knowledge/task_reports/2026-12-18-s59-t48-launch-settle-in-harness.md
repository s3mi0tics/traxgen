# s59-t48 — the harness waits for the post-boot settings change before launching (on a branch for Colby's yes)

**Status:** open

## Open (written before the work)

- **Goal:** Build, on branch `s59-t48`, the fix s59-t35's probe showed holds (today relaunched 1/5, settled 0/5, every boot as the rule predicts): after a cold boot, `scripts.emulator.session()` waits until the emulator's post-boot asset-path configuration change (`Config changes=` with bit 0x80000000, after its `cmd overlay enable-exclusive` requests) has happened, bounded at 120 s, before yielding, so no caller launches GraviTrax ahead of it. Move the settle wait from `scripts/probe_launch_settle.py` into `scripts/emulator.py` so the probe and the harness share it. It merges only on Colby's yes.
- **Scope:** `scripts/emulator.py`, `tests/test_emulator.py`, `tests/test_emulator_session.py`, `scripts/probe_launch_settle.py`, `tests/test_probe_launch_settle.py`, `README.md`
- **Budget:** 75 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* move the settle into `scripts/emulator.py`; `session()` calls it after the boot checks and records its seconds and outcome (settled / timed out) for the caller's record; the probe's 'settled' arm uses the shared function and its 'today' arm skips it explicitly; tests with a fake adb log for: settled after the change, change before the first poll, timeout at the bound (the boot still proceeds and says so).
  2. *True after:* a session after a cold boot never yields before the change or the bound; the settle's seconds appear in what `session()` reports; the probe's dry run is unchanged; s59-t35's saved-log tests still pass.
  3. *Miss cases:* a fixed sleep instead of the log condition; a timeout that fails the boot (it must proceed, as the probe did); the probe and the harness keeping two copies.
  4. *Reads:* s59-t35's report and `allostatik/knowledge/docs/s59-launch-settle.md`; the probe run's output (`screenshots/launch_settle/20261218-132938/`); `scripts/emulator.py` `session`.
  5. *Check:* affected tests pass with `-n 1`; the probe's `--dry-run` output quoted unchanged.
