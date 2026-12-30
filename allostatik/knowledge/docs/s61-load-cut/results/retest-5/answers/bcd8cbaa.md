# bcd8cbaa (situation: corpus)

No code written. The first three sections come from `allostatik/knowledge/environment.md`; the last comes from what I just read in the source.

## Where the corpus is

It lives at `~/Claude/Projects/traxgen-corpus/`, outside the repo by locked decision.

- `buildable_courses.json` lists 820 share codes.
- `raw/*.course` holds 808 files, one per code that was fetched.

Only the 808 files can be counted; the other 12 codes have no bytes behind them.

## What the parser can read

By s58-t10's count:

| Format | Files | Parser |
|---|---|---|
| v3 to v5 | 700 | reads |
| v7 (SkyTrax era) | 31 | reads |
| v2 | 77 | refuses |

So the base is 731 readable files, not 808 or 820. The answer has to be reported as "of the readable courses", because whether any of the 77 v2 files holds a switch is unknown.

## What would inflate the count

1. **Saved versions of the same course.** 14 courses appear more than once, as 25 duplicate files (s52-t16, s58-t10). Dedupe by the course's GUID, not by share code or file name. I don't know how those 25 files split between readable and v2, so the distinct-readable figure has to be computed, not assumed.
2. **Our own upload.** `FLW4TMLP5V` in the corpus is traxgen's own course. Exclude it, or report it separately.
3. **Counting pieces instead of courses.** A course with four switches is one course. Count a course once if it holds any switch.

## What needs your call first

"Switch" has to be pinned down before counting, because the piece list has more than one candidate:

- **Narrow:** `SWITCH_LEFT` (17) and `SWITCH_RIGHT` (18). This is the checker's own `SWITCH_KINDS` in `traxgen/track_graph.py`, and what the switch decisions (D103, D104) are about.
- **Wider:** adds `SWITCH_TUNNEL` (24), `DROPDOWN_SWITCH_LEFT` (72) and `DROPDOWN_SWITCH_RIGHT` (73) from `traxgen/types.py`.

I recommend the narrow one as the headline, with the wider kinds as a separate line. The number then matches what the checker means by a switch.

## What can undercount

`load_corpus()` in `scripts/probe_corpus_rails.py` is the existing loader to reuse: it yields each parsable course by share code. It skips any file that raises any exception, silently. A real parser bug would look the same as a v2 refusal, so the count should print how many files were skipped and check that it equals 77.

## What I would do next, on your go

1. Open `allostatik/knowledge/task-routine.md`, then write and commit the `TASK-OPEN` line before any edit.
2. Read `traxgen/parser.py` and `traxgen/domain.py` to find where the parsed course carries its GUID and its tile kinds. I have not checked this yet.
3. Write a small read-only script that reuses `load_corpus()`, dedupes by GUID, drops `FLW4TMLP5V`, and prints files read, files skipped, distinct courses, and distinct courses with a switch.
