# s59-t49 — the s30 emulator mutation spec matches the code again

**Status:** DONE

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

## Close

- **What happened:** two of the spec's mutations named text that had changed. s59-t36 dropped pgrep's `-f`, and the boot argv was reflowed onto two lines. The battery's baseline check refuses a whole spec when any `old` fails to match once, so the s30 battery could not run. Both were re-pointed at today's text. One mutation was added: put `-f` back into `running_emulator_pids`. t36's test pins the argv, so it is caught.
- **What changed:** `scripts/mutation_specs/s30_emulator_lifecycle.py`.
- **Evidence:** every spec under `scripts/mutation_specs/` matches each `old` exactly once (measured; the other four specs were already clean). `mutation_battery s30_emulator_lifecycle.py -- tests/test_emulator.py tests/test_emulator_session.py -n 1`: `12 of 13 caught; unexpected: none`. The control was caught, and the one survivor is the spec's declared `check=True` survivor.
- **Decisions:** the battery ran on the two emulator test files, not the whole suite, because those are the tests that read `scripts/emulator.py`.
- **For the record:** plan.md *Named, not fixed* can drop "the s30 pgrep mutation is stale" (s59).
- **Next:** none.
