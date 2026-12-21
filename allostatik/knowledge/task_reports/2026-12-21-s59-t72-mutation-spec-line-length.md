# s59-t72 — two over-long lines in the s30 emulator mutation spec (ruff fails on main since s59-t49)

**Status:** open

## Open (written before the work)

- **Goal:** ruff check . fails on main with two E501 errors in scripts/mutation_specs/s30_emulator_lifecycle.py, added by s59-t49; wrap the two strings so the lint passes and the mutation's label, old and new texts stay the same characters.
- **Scope:** `scripts/mutation_specs/s30_emulator_lifecycle.py`
- **Budget:** 10 minutes; no live run
- **Done check:**
  1. *Step:* wrap the label and the new string of the last mutation by joining adjacent string pieces
  2. *True after:* ruff check . passes on main; the last mutation's label, old and new values are character for character what they were
  3. *Miss cases:* a string whose text changed while being wrapped, so the mutation no longer matches the source; ruff passing on this file while another file fails
  4. *Reads:* the file before and after, loaded as Python; scripts/emulator.py for the line the mutation's old text must match
  5. *Check:* the three values compared before and after by loading both versions of the file; the old text found in scripts/emulator.py; ruff check . quoted
- **Outcomes declared before any live run:** none, because there is no live run
