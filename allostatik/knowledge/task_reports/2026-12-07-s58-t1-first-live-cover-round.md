# s58-t1 — first live cover round after the restart

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Play one `deliver --cover` round on the freshly restarted Mac and hand out labelled share codes.
- **Scope:** nothing beyond the ledger and this report; frames land under `screenshots/` (gitignored).
- **Budget:** 2 boots, 30 minutes.
- **Done check:**
  1. *Step:* `uv run python -m scripts.deliver --cover --count 8 --candidates 16`, after a `--dry-run` of the same.
  2. *True after:* one deliver folder exists for this round, its grader passed, and it lists the handed-out codes, each labelled verified or unverified valid.
  3. *Miss cases:* the grader was skipped (`--no-controls`); codes printed without labels; a dead boot counted as a played round; a rejected course in the handed-out list.
  4. *Reads:* `screenshots/deliver/<stamp>/deliver.json` and `played.json`, and deliver's exit code.
  5. *Check:* deliver exits 0, its output says the grader passed, and `deliver.json` lists at least one code labelled verified or unverified valid and none labelled rejected; the counts are reported.
- **Outcomes declared before any live run:** the control renders to its hash and the planted miss is rejected; at least 8 of the 16 candidates are handed out; no course the trail saw miss is handed out.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
