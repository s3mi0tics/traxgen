# s61-t4 — a command that compares a claude.ai field with its saved copy

**Status:** DONE

**In one paragraph:** Drift-check 1 asks whether the two claude.ai fields still match their saved copies. A session on Claude Code cannot read those fields, so every open here has reported the check as one it could not run. Now Colby copies a field in the browser and runs `uv run python -m scripts.field_compare description` (or `instructions`, or any file's path). The script compares the two as words, so the blank lines and re-wrapping that pasting causes do not count, and it prints `MATCH`, or `DIFFERS` with each place, or `CANNOT CHECK`. It cuts nothing from what loads at the start: its gain is a check that can run. No instruction text changed.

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

- **What happened:** I wrote the tests, then the script, and both passed on the second run (the first run had one wrong expected string in a test and two lint findings). I then ran the command on the two real saved copies, broke the script on purpose three ways to see the tests catch each, and ran the real clipboard reader on a side pasteboard holding known text. That last check found something the tests could not: under a plain C language setting, `pbpaste` by itself turns a long dash into a different byte. The script's reader asks for UTF-8 itself, and returned the text unchanged in that same setting.
- **What changed:** new `scripts/field_compare.py` and `tests/test_field_compare.py`; two items (61, 62) added to `knowledge/docs/s61-load-cut/playbook-gaps.md`. Nothing else.
- **Evidence:**
  - `uv run python -m scripts.task_check s61-t4`: "s61-t4: in scope -- 3 files changed since open commit 1e0e633, all declared".
  - `uv run pytest tests/test_field_compare.py -n 0 -q`: 19 passed. The whole suite, `uv run pytest -q`: 3136 passed in 170.73s. `uv run ruff check` and `ruff format --check` on both files: clean.
  - Miss case (a), a changed word says MATCH: `description --from` a copy with `binary` changed to `text` printed `DIFFERS ... 1 place` and showed `[binary]` beside `[text]`, exit 1.
  - Miss case (b), pasting reads as a difference: each saved copy fed to itself printed `MATCH` (39 words; 695 words), exit 0; the suite also feeds each with its blank lines stripped.
  - Miss case (c): a missing saved copy printed `CANNOT CHECK`, exit 2; the tests cover the empty clipboard.
  - Miss case (d), the real `pbpaste` call: on the ruler pasteboard holding `marble-run courses — a → b, café`, raw `LC_ALL=C pbpaste` gave bytes `d1`, `3f` and `8e` for the dash, the arrow and the `é`; `read_clipboard("ruler")` under the same `LC_ALL=C` returned 32 of 32 characters unchanged. The ruler pasteboard held 0 bytes before and was put back to 0.
  - Miss case (e): a path of my own as the saved copy printed `MATCH`, exit 0.
  - Broken on purpose, three ways, each caught: asking which words are present and not where (2 tests failed); comparing an empty clipboard like any text (2 failed); ignoring capitals (3 failed). The script was restored and its hash matched.
  - One read of the main clipboard with `--quiet` printed only `DIFFERS ... 4 places (saved copy 39 words, copied text 64)`: whatever Colby had copied was not the field, as expected, and none of it was printed.
- **Decisions made inside the task:**
  - Words are compared, not lines, so a re-wrapped paste still matches and a difference is shown with six words on each side.
  - Capitals count. Punctuation counts, since it is part of a word.
  - Any file's path can stand as the saved copy, so the Custom Instructions pairing can be checked the same way.
  - Under half the words shared prints a line saying the wrong thing may be on the clipboard, since that is the likeliest false alarm.
  - The reader takes a pasteboard's name, so the real call can be run without touching the main clipboard.
  - No test in the suite touches a real pasteboard: it would write to the Mac on every run. That call is checked by hand, above.
  - The "could not check" exception is named `UnreadableError` (the lint rule wants the suffix); the word printed is `CANNOT CHECK`, as `session-check.sh` prints.
- **For the record:**
  - `environment.md`, the tools list: "`uv run python -m scripts.field_compare description|instructions|PATH [--from FILE] [--quiet]`: copy a claude.ai field first; exit 0 `MATCH`, 1 `DIFFERS`, 2 `CANNOT CHECK` (s61-t4)."
  - `environment.md`, Gotchas: "`pbpaste` writes MacRoman bytes when the language setting is C (`LC_ALL=C pbpaste` turned a long dash into byte `d1`). `LC_CTYPE=UTF-8 pbpaste` gives UTF-8; `scripts.field_compare.read_clipboard` sets it (s61-t4)."
  - A rule change for Colby's yes, old beside new. It is the *Test* line under *Drift-check surfaces* in `workflow.md` Part 2 (after rows A to I land, the same line on the page it moved to).
    - Old: "*Test (comparison):* read both fields back and diff against those two files. On a surface that can read the project metadata, do it directly; otherwise paste each field back and compare. Do not pass this check from memory of having pasted — "I pasted it" and "it is deployed" are different claims, and on 2026-08-07 they came apart."
    - New: "*Test (comparison):* read both fields back and compare each with its file. On a surface that can read the project metadata, do it directly. On Claude Code, ask Colby to copy each field and run `uv run python -m scripts.field_compare description`, then `instructions`; exit 0 is the pass. Elsewhere, paste each field back and compare. Do not pass this check from memory of having pasted — "I pasted it" and "it is deployed" are different claims, and on 2026-08-07 they came apart."
  - An observation candidate: a check reported as one that "could not run" at every open for months was one short script away from running. The open said so each time and nothing counted the firings.
  - The gain is a check, not bytes: this script takes nothing off the start (gaps list, item 61).
- **Friction:** none in the routine's text. One thing outside it: a `cd` inside a shell call moved the session's working folder into `knowledge/docs/s61-load-cut/`, as it did in s61-t1; full paths avoid it.
- **Next:** R1, a script for the bundle command, and R3, a script that prints the handoff's exact forms; each a task of its own. The new *Test* line above waits for Colby's yes.
