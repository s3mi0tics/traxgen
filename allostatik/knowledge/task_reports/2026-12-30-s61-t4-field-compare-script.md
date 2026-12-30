# s61-t4 — a command that compares a claude.ai field with its saved copy

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Make drift-check 1 a command on this Mac: Colby copies a claude.ai field, and a script says whether it matches the saved copy under `allostatik/deployed/`. This is place 3 of the load-cut playbook ("run"), candidate R2 in `knowledge/docs/s61-load-cut/places-1-3.md`.
- **Scope:** `scripts/field_compare.py`, `tests/test_field_compare.py`, and `allostatik/knowledge/docs/s61-load-cut/` for the gaps list. No instruction text changes: the lines in `workflow.md` that this command could shorten are shown to Colby first, and land only at the close.
- **Budget:** 40 minutes. No render, no agents.
- **Done check:**
  1. *Step:* build the script and its tests.
  2. *True after:* one command compares copied text (the clipboard, a file, or standard input) with a saved copy. It says `MATCH` and exits 0 only when both hold the same words in the same order. It says `DIFFERS`, shows each place, and exits 1 otherwise. It exits 2 when it could not check at all.
  3. *Miss cases:* (a) it says `MATCH` on text with one word changed, added or removed; (b) it says `DIFFERS` on text that differs only in blank lines, line wrapping or spacing, which is what pasting into a field does; (c) an empty clipboard or a missing file reads as a match or as an ordinary difference, not as "could not check"; (d) the tests pass because they hand the script fake clipboard text, while the real `pbpaste` call is broken or garbles characters such as the dash in the description; (e) it works for the two named fields only, so the Custom Instructions pairing still has no check.
  4. *Reads:* `tests/test_field_compare.py`, run by `uv run pytest tests/test_field_compare.py`; `uv run ruff check` on both files; the script run on each of the two saved copies with the copy itself fed in, and with a one-word-changed copy fed in; the script's real clipboard reader run against a pasteboard that holds known text with non-ASCII characters.
  5. *Check:* the tests cover (a), (b), (c) and (e) by name and pass; each saved copy fed to itself prints `MATCH`; a one-word-changed copy prints `DIFFERS` with that word; the real reader returns the known text unchanged, which covers (d).
- **Outcomes declared before any live run:** none, because there is no render. The check of the real clipboard reader uses the Mac's little-used "ruler" pasteboard, never the main clipboard, so it does not overwrite whatever Colby has copied. One read of the main clipboard prints the verdict line only, no content.

## Close

_written at close_
