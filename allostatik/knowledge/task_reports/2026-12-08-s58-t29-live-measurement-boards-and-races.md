# s58-t29 — live: the measurement boards and the race boards

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** Play the boards s58-t13, t17 and t21 built (switch side 2, small level, THREEWAY rails, SPIRAL height, rail limit) in one boot, then the four race boards three times each, and read every board against the readings its manifest declared.
- **Scope:** nothing beyond the ledger and this report; frames under `screenshots/` (gitignored). Runs from its own worktree at the open commit.
- **Budget:** 3 boots, 70 minutes.
- **Done check:**
  1. *Step:* `probe_finish_frames --link YLEIFEK4QW MDMUDDFDQT 5OX8JSAB65 RODC9VKI8M VNDQ7FUKNG WDME4JSK3N 8O8UQ8QA4R XM4SVIB2YN 984PBD5KZV 5WJPCP7SHX QUQF9P52HG`; then `probe_finish_frames --link --runs 3 POQTWM7PCN H37OZRVUQO 7PZ7G2ISR4 5TL7F4FEKC`; then `probe_threeway_rail --judge`, `probe_spiral_height --judge`, `probe_rail_limit --judge`, `race_result`.
  2. *True after:* each board has a reading matched to one of its two declared readings, or is named unread with the reason; each race board has per-route finish times and a spread for each run.
  3. *Miss cases:* a failed load counted as a reading; a reading chosen after looking that neither declaration named; a rail called not drawn when a tall pad hides it (s58-t21's warning).
  4. *Reads:* the manifests (`screenshots/switch_side2/boards.json`, `screenshots/small_level/board.json`, `screenshots/threeway_rail/boards.json`, `screenshots/spiral_height/cases.json`, `screenshots/rail_limit/boards.json`, `screenshots/race/race.json`), each run's `frames.json` and `before.png`, the judges' output.
  5. *Check:* every code played has a `frames.json` with placement and frames, and the report lists each board's reading beside its declared pair.
- **Outcomes declared before any live run:** the readings in each manifest, written by s58-t13, t17, t21 and t9 before this task; no board plays empty; the race boards' predicted spreads are within 0.5 s (s58-t9), with the unequal control's spread larger than the others'.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
