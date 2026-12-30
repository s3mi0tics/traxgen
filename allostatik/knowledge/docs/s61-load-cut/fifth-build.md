# The fifth build: what it does

Written by `apply_places.py` when it built the fifth copy from the fourth (s61-t3). The candidates, with their exact words and the reason for each, are in `places-1-3.md`. **Nothing here has landed on main.**

## Size at the start, as loaded

| File | Fourth build | Fifth build | Change |
|---|---|---|---|
| `CLAUDE.md` | 3,339 | 3,078 | -261 |
| `allostatik/project-instructions.md` | 7,026 | 6,960 | -66 |
| `allostatik/workflow.md` | 34,487 | 31,707 | -2,780 |
| `allostatik/plan.md` | 13,533 | 9,713 | -3,820 |
| `allostatik/knowledge/environment.md` | 9,431 | 6,017 | -3,414 |
| **The five files** | **67,816** | **57,475** | **-10,341** |

## Cut

| Id | What | File | Bytes |
|---|---|---|---|
| S1 | The `night_tokens` flag, in the plan | `allostatik/plan.md` | 170 |
| S2 | The `night_tokens` flag, in the environment file | `allostatik/knowledge/environment.md` | 162 |
| S3 | The frame-stability docstrings | `allostatik/plan.md` | 93 |
| S4 | The `deliver --help` text for `--levels` | `allostatik/plan.md` | 139 |
| S6 | The gotcha about agent shells | `allostatik/knowledge/environment.md` | 310 |
| S7 | Agent worktrees and `task_check` | `allostatik/knowledge/environment.md` | 328 |
| S8 | "Handoff files stay local" (on the close page, not in view) | `allostatik/knowledge/close-additions.md` | 212 |
| T2 | *Canonical files*: both paragraphs | `allostatik/workflow.md` | 459 |
| T3 | *Drift-check surfaces*: "Add a row..." | `allostatik/workflow.md` | 351 |
| T4 | *Closing-protocol additions*: the opening paragraph | `allostatik/workflow.md` | 305 |
| T5 | *Handoff conventions*: the opening paragraph | `allostatik/workflow.md` | 285 |
| T6 | *Essentials bundle (optional)*: both paragraphs | `allostatik/workflow.md` | 519 |
| T7 | *Working notes*: the opening paragraph | `allostatik/workflow.md` | 272 |
| T8 | *Related files* | `allostatik/workflow.md` | 377 |
| D2 | The plan's *Session log* line and *Cross-references* | `allostatik/plan.md` | 975 |
| D3 | `CLAUDE.md`: *Why this file is thin* | `CLAUDE.md` | 259 |
| D4 | The `ctree` gotcha | `allostatik/knowledge/environment.md` | 91 |
| D5 | `uv run` builds a `.venv` in a fresh worktree | `allostatik/knowledge/environment.md` | 101 |
| D6 | `gh` is installed | `allostatik/knowledge/environment.md` | 140 |
| D7 | Hammerspoon is installed | `allostatik/knowledge/environment.md` | 94 |
| D8 | The plan's first "monthly" line | `allostatik/plan.md` | 63 |
| Q2 | "Open at s58's close" | `allostatik/knowledge/environment.md` | 279 |
| Q3 | "The work now runs in a container" | `allostatik/knowledge/environment.md` | 630 |

## Lines changed

Each is a line that lost some words. Nothing was reworded, but for one capital letter in S6's.

### S5. "The next trims are..." (`allostatik/plan.md`)

Taken out:

````text
s58's close moved this file's old order lines (s40 to s57) to `log.md`'s s58 entry; the next trims are `environment.md`'s dated tool lists and `workflow.md` Part 2's dated notes.
````

The line now:

````text
- The start: Claude Code counts the instruction files (the global `~/.claude/CLAUDE.md` included) against a 150k-character limit; they stood at 272k before s58's close. Keep each log entry's *where the project stands* short (#110).
````

### T1. Part 2's opening sentence (`allostatik/workflow.md`)

Taken out:

````text
Fill these in for your project. Keep the `<TOKEN>` placeholders and commented scaffolding even after you fill a section in — they show the next adopter (and your next project) what belongs there.
````

The line now:

````text
**Part 2 — This project's specifics.**
````

### Q1. The Playwright note: one clause (`allostatik/project-instructions.md`)

Taken out:

````text
Being mid-course is not a reason to reach for browser automation:
````

The line now:

````text
- **Don't force Playwright in where it doesn't fit.** traxgen is a Python backend library and its test story is pytest + hypothesis. Borrowing Playwright's *concepts* is fair game and useful (2026-08-07: its auto-waiting model framed the harness's fixed-sleep problem exactly); importing the tool is not.
````

### S6. The pointer that named the gotcha S6 cut (`allostatik/knowledge/environment.md`)

Taken out:

````text
Its ENV-6 corrects the gotcha below about agent shells; (and "its" becomes "Its")
````

The line now:

````text
- **s59 tools and gotchas** are in `knowledge/docs/s59-close-notes.md` (kept out of this file for the start's budget, #110). Its ENV-4 says how to read `deliver.json`.
````

## Moved, word for word

### D1. The plan's *Living document discipline*

- From `allostatik/plan.md` to `allostatik/knowledge/close-additions.md`.
- New words on the page:

````text
*Moved word for word from `allostatik/plan.md` in s61 (the fifth build). "This file" below means `plan.md`, which only the close writes.*
````

- Nothing new in view: the close page's pointer already covers it.

### M1. The plan's Phase 1 definition and its closing notes

- From `allostatik/plan.md` to `allostatik/knowledge/docs/plan-items-s61.md`.
- New words on the page:

````text
*Moved word for word from `allostatik/plan.md` in s61 (the fifth build).*
````

- **New words in view**, in its place:

````text
**PHASE 1 CLOSED 2026-09-07 (s32).** Its definition of done, its non-goals and the notes on how clause (4) came to be measured are in `knowledge/docs/plan-items-s61.md`, under *Phase 1 definition of done*, word for word. Read them before you answer a question about Phase 1 or its clauses. **Phase 2's target is the generator** -- see Sequenced work.
````

### M2. Two Claude accounts on this Mac

- From `allostatik/knowledge/environment.md` to `allostatik/knowledge/accounts.md`.
- New words on the page:

````text
# traxgen: the two Claude accounts on this Mac

**Read this before you change or check a settings file or a login, before you look for or copy memory notes or conversation records, and when someone asks which account a terminal is on.**

Moved word for word from `allostatik/knowledge/environment.md` in s61's load cut (the fifth build, 2026-12-30). It is not loaded at the start. New entries of this kind go here. The note's last bullet, on usage limits, stays in `environment.md`.

Like `environment.md`, only the session close writes this page.

## From `environment.md`
````

- **New words in view**, in its place:

````text
- **The alias, the linked settings file, where the memory notes and conversation records sit, and what overrides a login are in `allostatik/knowledge/accounts.md`, moved word for word in s61. Read it before you change or check a settings file or a login, before you look for or copy memory notes or conversation records, and when someone asks which account a terminal is on.**
````

### M3. The course corpus

- From `allostatik/knowledge/environment.md` to `allostatik/knowledge/tools.md`.
- New words on the page:

````text
*Moved word for word from `allostatik/knowledge/environment.md` in s61 (the fifth build).*
````

- **New words in view**, in its place:

````text
- **The course corpus lives at `~/Claude/Projects/traxgen-corpus/`**, outside the repo. What it holds, how it was harvested, which files the parser reads and its duplicates are in `allostatik/knowledge/tools.md`, under *The course corpus*, moved word for word in s61. Read that before you read, count or harvest the corpus.
````

## Added

- S7, `.gitignore`:

````text
# Agent worktrees (s61): without this line `task_check` counts them as changed files.
.claude/worktrees/
````

## Not in the fifth build

| Id | What | Why |
|---|---|---|
| H1 | First Cowork note: how the rule came about | Left as it is. On a second look this is the part that says why the rule is in view ("step 1 runs before step 4"). The playbook asks a copy kept on purpose to say so. |
| H2 | Second Cowork note: how the rule came about | Left as it is. The same: "This line exists so the rule sits in the file the open does load" is the marker the playbook asks for. |
| H3 | Personal-layer note: the time it was broken | Left as it is. The record does not hold this story, and it is 121 bytes. |
| H4 | Session naming: the back-numbering | Left as it is. The record does not hold this story. "Sessions number cumulatively" is also a rule, not only a story. |
| Q4 | The two long Cowork notes | Left as it is. Colby, 2026-12-30: "I will likely not open traxgen in cowork anymore but I still want that option." Both notes stay in view. |
| F1 | A hook that refuses an edit no open task covers | Not in the fifth build. A task of its own, tried in a throwaway copy first. |
| F2 | Deny rules for the personal layer | Left as it is. Not worth building: it does not reach the way the rule was broken. |
| F3 | The three render-door deny rules that never match | Not in the fifth build. With the container retired, the three rules can simply go. Colby's call. |
| R1 | One script for the paste bundle | Not in the fifth build. A task of its own. |
| R2 | A script that compares a claude.ai field with its saved copy | Not in the fifth build. A task of its own. |
| R3 | A script that prints the handoff's exact forms | Not in the fifth build. A task of its own. |
| R4 | `task_check` names the affected tests | Not in the fifth build. A task of its own. |
| R5 | "Monthly" is not an event a session can see | Not in the fifth build. A task of its own. |
| M4 | The "fired on" notes under *Triggered reviews* | Left as it is. Left to the close, which rewrites the plan's state anyway. |
| M5 | The gotcha about broken test versions and cached bytecode | Left as it is. On a second look its moment is any task that breaks code on purpose to see a test fail, not only a panel. Moving it to the panel page would hide it from that moment. |
| M6 | A chat-surface gotcha | Left as it is. On a second look the gotcha holds wherever Colby pastes a long command, not only in a chat. |
