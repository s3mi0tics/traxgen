# s59-t49 — the s30 emulator mutation spec matches the code again

**Status:** open

## Open (written before the work)

- **Goal:** Bring `scripts/mutation_specs/s30_emulator_lifecycle.py` back in line with `scripts/emulator.py`: two of its mutations target text that changed (t36 dropped pgrep's `-f`; the boot argv was reflowed), so the battery's baseline check refuses the whole spec. Add the mutation t36's fix needs: `-f` restored must be caught.
- **Scope:** `scripts/mutation_specs/s30_emulator_lifecycle.py`
- **Budget:** 30 minutes; no renders, no adb.
- **Done check:**
  1. *Step:* edit the two stale mutations' `old`/`new` to today's text, and add one mutation that puts `-f` back into `running_emulator_pids`.
  2. *True after:* every mutation in every spec under `scripts/mutation_specs/` matches its target exactly once; the s30 battery runs, its control is caught, and each mutation scores as it declares.
  3. *Miss cases:* a mutation edited to match text that no test reads, so it survives and the spec still 'runs'; the `-f` mutation surviving because no test pins the argv.
  4. *Reads:* the spec; `scripts/emulator.py`; the battery's table.
  5. *Check:* `uv run python -m scripts.mutation_battery scripts/mutation_specs/s30_emulator_lifecycle.py -- tests/test_emulator.py tests/test_emulator_session.py -n 1` prints its table with no unexpected row.
