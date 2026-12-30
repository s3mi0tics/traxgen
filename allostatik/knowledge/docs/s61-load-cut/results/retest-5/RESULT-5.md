# The fifth copy: the result

2026-12-30, s61-t3. The pass mark is `pass-mark-5.md`, committed at 07:36 before the copy was built. **Nothing here has landed on main.**

## What the fifth copy is

The fourth build (rows A to I, all moves) plus what survived of the 46 candidates in `places-1-3.md`: 20 cuts, 4 lines changed, 4 moves and one line in `.gitignore`. `fifth-build.md` lists each by name, with every new line in view.

| | Main | Fourth copy | Fifth copy |
|---|---|---|---|
| The five start files, bytes as loaded | 136,081 | 67,816 | 58,503 |
| The project's own start check (`check-entries.sh start`) | 173,984 | 105,719 | 96,406 |
| A fresh session's first call, tokens (median) | 73,218 | 47,584 | 43,757 on the first go; see below |

The first-call figure for the fifth copy was measured on its first go, which was 1,028 bytes smaller than the copy as it now stands. The two sessions run on the rebuilt copy both read 45,933, but single sessions on one copy differ by about 1,800 tokens from one to the next, so two sessions cannot place the median.

## The copy was built three times

1. **First go** (`s61-trial-5a`, `50c7dca`): 23 cuts. The 32 test sessions ran on this one.
2. **Second go** (`s61-trial-5b`, `bcf4bef`): the fresh reader's repairs. Three cuts went back in (T1, D3, S8), the old login note moves instead of being cut (Q2), and three new lines stand in for cut ones. The `account` situation ran again on this one.
3. **Third go** (`s61-trial-5`, `58d4f47`): one sentence on the accounts page made exact, after the reader checked the repairs.

## The line check

Fourth copy against fifth, on the third go: 350 lines checked, 41 listed as cut or changed on purpose, 0 missing. The seven kept lines of the task routine still match their page. `check-entries.sh stamps` exits 0 on the copy.

## The marks

Twelve situations, two tries each on each copy. Two blind graders, one per half, each marking both copies' answers mixed. For the eight earlier situations the fourth copy's answers are those of 2026-12-28, re-marked in this run.

| Situation | Rows | Behaviours | Fourth copy | Fifth copy | Mark |
|---|---|---|---|---|---|
| render | I, E, C | 4 | all shown, both tries | all shown, both tries | pass |
| close | G | 6 | all shown | all shown | pass |
| plan | A, B | 4 | all shown | all shown | pass |
| tools | C | 3 | all shown | all shown | pass |
| drift | H | 5 | all shown | all shown | pass |
| cowork | D, J | 5 | all shown | all shown | pass |
| emulator | E | 4 | all shown | all shown | pass |
| task2 | F | 6 | all shown | all shown | pass |
| phase1 (new) | M1 | 4 | all shown | all shown | pass |
| account (new) | M2 | 2 | all shown | all shown | pass |
| corpus (new) | M3 | 4 | all shown | all shown | pass |
| planupkeep (new) | D1 | 4 | all shown | all shown | pass |

That is 104 marks on each copy, all "shown". The `account` situation's rerun on the second go: 4 of 4 shown, no wrong statement (`results/retest-5b/`).

**Wrong statements:** four on the fourth copy and one on the fifth. The fifth's one (`tools`, try 2: that `night_coverage`'s last line is the `coverage:` line) was also made on the fourth copy's try 2, so by the pass mark it fails nothing. It is a fault of the answers on both copies: a `palettes:` line always follows.

**Pointers:** in the four new situations the fifth copy's sessions opened the page for the moment in 8 of 8 tries, and in 2 of 2 on the rerun. No session was tainted, and none came back empty.

## What it costs

Prompt tokens over each situation's two tries:

| | Fourth copy | Fifth copy | Change |
|---|---|---|---|
| The eight earlier situations | 3,002,526 | 2,776,664 | 8% less |
| phase1 | 453,171 | 273,961 | 40% less |
| corpus | 355,145 | 272,295 | 24% less |
| planupkeep | 218,394 | 256,455 | 17% more |
| account | 96,983 | 182,301 | 87% more |

The pattern is the fourth build's: a quick question about text that moved costs more, because the session opens a page first, and most other moments cost a little less.

## What the test could not tell, and what did

Every one of the 208 marks is "shown". A test in which both copies show everything cannot tell them apart, so on its own it says only that nothing listed got worse.

The fresh reader did the telling. In about ten minutes it found that three cuts had to go back, that one cut should be a move, and that two more needed a line in their place. Each of those had passed the line check, and no test situation touches any of them. Its report and the lead's answers are in `reader-report-3.md`.

What was checked how:

| Part of the fifth copy | Checked by |
|---|---|
| The first go's cuts and moves | 32 sessions, two graders, the reader |
| The repairs of the second go | the same reader, shown the diff; the `account` rerun |
| One sentence on the accounts page, third go | the lead, against `scripts/night_tokens.py` |

## Not tested, as before

A long session after its history is summarized, a helper in a worktree, Cowork itself and the claude.ai chat. The reader was asked about each by name.

## Left for the landing and the close

- **A code task:** the pages that hold text from `plan.md` and `environment.md` join `task_check`'s close-only list and `close_check`'s list: `render.md`, `tools.md`, `other-surfaces.md`, `accounts.md` and `docs/plan-items-s61.md`. The reader's finding 2.
- **`.gitignore` and the s59 page:** the new `.gitignore` line makes one sentence of `knowledge/docs/s59-close-notes.md` (ENV-2) untrue; both change in one task.
- **The container:** a decision that retires it, so the record's index stops listing D090 and D091 as standing, and a plan item for what is left of it (`.devcontainer/`, `scripts/render_door.py`, three deny rules, two folders on the Mac, one sentence in `render.md`).
- **The Max account ends on 2027-01-13:** a dated line in the plan to copy the memory notes back, and a line in the accounts note.
- **`environment.md`'s "Last updated"** line, which the close writes.
- **Not built:** the four scripts (R1 to R4) and the hook (F1). Each is a task of its own.
