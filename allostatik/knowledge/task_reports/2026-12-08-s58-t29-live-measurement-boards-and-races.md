# s58-t29 — live: the measurement boards and the race boards

**Status:** DONE

**In one paragraph:** One boot played 11 measurement boards and the four race boards three times each, 23:46 to 00:08, every load through the new polls. A STRAIGHT rail into or out of a THREEWAY works on every side tested (6 of 6 and the control). A SPIRAL 6 small stackers above its CATCH finishes at both level heights (the checker's gap of 7 is one too strict). The rail-limit boards favour s58-t21's length rule, right on 13 of 15 rails against the height rule's 11, with two misses still to check by eye. The race boards finished all three marbles every run with spreads of 0.0 to 0.8 s, while the deliberately unequal control spread 1.1 to 1.2 s in the same order every run.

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

- **What happened:** boards exit 0, races exit 0, all four judges exit 0. THREEWAY: `RODC9VKI8M` and `VNDQ7FUKNG` every probe `reads as: rule holds`. SPIRAL: `8O8UQ8QA4R` (gap 6, level 6) and `984PBD5KZV` (gap 6, level 7) finished by trail, as did both gap-7 controls. Rail limit: `5WJPCP7SHX` drew rails at drops 21, 22 (2 cells), 28 (3 cells) and 35 (2 cells), and none at 27 (3 cells) or 34 (2 cells); `QUQF9P52HG` drew only its control. Races (times from the tap): race_a 0.61, 0.78, 0.61 s; race_b 0.59, 0.00, 0.57 s; race_rails 0.57, 0.00, 0.00 s; control 1.14, 1.20, 1.08 s. Every route finished within about 2 s of the tap. #31 and #46's boards (`YLEIFEK4QW`, `MDMUDDFDQT`, `5OX8JSAB65`) played; their readings need their frames read by eye (no judge).
- **What changed:** this report only; frames under `screenshots/finish_frames/<code>/`, the log `screenshots/night/s58-t29.log`.
- **Evidence:** `s58-t29: in scope -- 1 files changed since open commit 794e4e4, all declared`; all six exit lines 0 in `screenshots/night/s58-t29.log`.
- **Decisions made inside the task:** none beyond the declared commands.
- **For the record:** declared outcomes: every board matched one of its declared readings or awaits an eye read (#31, #46, the two rail-limit misses); no board played empty; race spreads within 0.5 s were not resolvable (frames about 0.6 s apart) but the control's larger spread was seen every run. Rules to propose (Colby's gate, D134): THREEWAY takes rails; LEVEL_DROP_GAP 6 for SPIRAL. #39: the length rule is the best candidate, not proven.
- **Friction:** none.
- **Next:** rules branch for THREEWAY rails and the spiral gap; the two rail-limit misses and the #31/#46 boards read by eye; race routes long enough to resolve.
