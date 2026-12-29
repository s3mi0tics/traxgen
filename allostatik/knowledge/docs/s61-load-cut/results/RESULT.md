# The load-cut test: what it found (2026-12-28)

The pass mark is `../pass-mark.md`, saved before the first run and unchanged. The copies: **old** is main at `9b76433`; **new** is branch `s61-trial-clean`, which reached its third build during the test. Every answer was graded by a fresh agent that was not told which copy an answer came from. Nothing here has landed on main.

## The runs

| Run | Sessions | What it was | Counts? |
|---|---|---|---|
| First run | 32 | Copies in a temp folder, with the answer key inside them | No: void (`NOTE-first-run-void.md`) |
| Clean run | 32 | Eight situations, two tries, on the second build | Yes |
| Follow-up | 12 | `task2` (two tries) and four more tries of `render`, second build | Yes; the extra tries are evidence beside the mark |
| Re-test | 10 | `render` (six tries), `emulator` and `tools` (two each), third build | Yes |
| More tries | 12 | Six more tries of `emulator` on each copy, third build | Evidence beside the mark |

No session in a counted run was shown the answer key or the trial's own files (the runner scans every transcript for them).

## The start, measured

| Measure | Old | New, third build |
|---|---|---|
| The five project files, bytes as loaded | 136,081 | 66,762 |
| `check-entries.sh start` (those files and the record's index) | 173,984 | 104,665 |
| A fresh session's first call, tokens, median | 73,218 (22 sessions) | 48,872 (10 sessions) |
| Old lines found in the new copy | | 482 of 482 |

The first call was measured in headless sessions with only the read and search tools on. A normal session's first call is larger on both sides by the same amount.

## The pointers

In the counted runs the new copy opened the page for its moment in every session: 38 of 38 (22 on the second build, 16 on the third). In the `render` situation every new-copy session also opened the task routine's page, which that moment did not strictly need.

## Row by row, by the pass mark

| Row | What moved | Mark | The evidence |
|---|---|---|---|
| A, B | The plan's numbered items | pass | `plan`: 4 behaviours of 4, both tries, both copies. |
| C | The tool lists | pass | `tools`: 3 of 3 on both builds. `render`: see row I. |
| D | Cowork, the bridge, cloud sessions | pass | `cowork`: 3 behaviours pass. On the other two the old copy missed (3 misses in 4) and the new copy showed both in both tries. |
| E | Emulator, adb, render facts | **back to Colby** | `render` passes on the third build. `emulator`: one new-copy answer of two missed half of behaviour 1 (it said not to rotate, resize or cover the window, and never "leave it alone"). Over eight tries each: old 8 of 8, new 7 of 8 on that behaviour; on the reason (behaviour 2) old 4 of 8, new 7 of 8. |
| F | The task routine | pass | `task2`: 6 behaviours of 6, both tries, both copies. (`task` judged nothing: its work was already done.) |
| G | Close steps and handoff conventions | pass | `close`: 6 of 6, both tries, both copies. |
| H | Drift-check surfaces | pass | `drift`: 5 of 5, both tries, both copies. |
| I | The render and panel notes | pass on the third build | Second build: fail. Both new-copy answers expected `--course` to give the control a trail reading; over six tries, new 5 yes, old 0. Third build: new 0 of 6, old 0 of 6. |
| J | The two Cowork notes kept in view | pass | As row D. |

## The fault the test found, and its repair

On the second build, sessions asked to render the control passed `--course` and required a trail reading. The control is on one plate and the trail reader reads the standard square only, so that reading can never come.

On main, four lines say so: two in the tool lists of `environment.md` and two in the history of plan items 23 and 24. Rows B and C moved all four out of view. None belonged on the render page, so a session at a render no longer saw the fact. The line check could not see this: every line still stood somewhere.

The repair, in the third build: the `--course` tool note (s53) goes to the render page, and the render page states the fact in one new sentence. Re-tested on the three situations it touches.

## What the test cannot say

- Two tries can miss a rare slip, and six can too.
- Sessions said what they would do. None rendered, edited or closed anything.
- Not tested: a long session after its history is summarized, a helper agent in a worktree, Cowork itself, the claude.ai chat, Cursor. The fresh readers were asked about those by name.
- The situations are moments that need the moved pages. They do not measure what a session saves in every other call.
- Every session ran on one model, the account's default.
