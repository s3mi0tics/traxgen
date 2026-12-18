# s59-t31 — why past boots died: a census of the saved evidence (for morning item 4)

**Status:** open

## Open (written before the work)

- **Goal:** Colby said of item 4: 'there are various reasons a boot can die it should be determined'. Read every saved failure (`screenshots/device_evidence/*.txt`, the s58 and s59 nights' `night.json` dead-boot rounds and their deliver/probe folders, `render_course` sidecars with a failure) and count the causes the evidence can tell apart, with the signal that tells each one. Write it to `allostatik/knowledge/docs/s59-dead-boot-causes.md`. No code changes.
- **Scope:** `allostatik/knowledge/docs/s59-dead-boot-causes.md`
- **Budget:** 75 minutes; read-only; no renders, no adb.
- **Done check:**
  1. *Step:* read the evidence; for each failure, name its cause from a line in the evidence; tabulate.
  2. *True after:* each cause has a count, a quoted signal line from at least one evidence file, and whether today's harness already records that signal in a machine-readable field; failures with no tellable cause are counted as such.
  3. *Miss cases:* a cause guessed from timing alone counted as known; one failure counted twice (an evidence file and its night round); swap or memory assumed as the cause without the swap reading.
  4. *Reads:* `screenshots/device_evidence/`, `screenshots/night/*/night.json` and round folders, `scripts/night.py`'s `read_deliver`/`read_probe`, `traxgen/android.py`'s failure paths.
  5. *Check:* the doc's table sums to the number of failures read, stated at its top.
