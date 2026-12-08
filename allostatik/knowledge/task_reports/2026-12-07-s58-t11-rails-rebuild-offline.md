# s58-t11 — #39 rebuild, offline half

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Build the two #39 courses a live run needs: `EC5F4HNDRB` without its rails 5 and 14 beside the original, and a rebuild of `PIY8D8HQN4`'s flagged rails, so the before-play frames can show whether the app draws a rail far past its limit.
- **Scope:** `scripts/probe_corpus_rails.py`, `tests/test_probe_corpus_rails.py`.
- **Budget:** 60 minutes; uploads allowed (at most 6), no renders.
- **Done check:**
  1. *Step:* add a mode that writes the with-rails and without-rails variants of each course, uploads them with `--upload`, and records codes and sha256 in a manifest.
  2. *True after:* each pair differs only in the named rails, and the manifest says which frame comparison would answer #39.
  3. *Miss cases:* a variant that drops more than the named rails; a rebuild whose bytes differ from the corpus file in more than those rails; codes not recorded.
  4. *Reads:* the corpus files, the manifest.
  5. *Check:* the tests show each variant equals its source minus the named rails, and the manifest lists the codes.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
