# The load-cut test: what it found (2026-12-28)

The pass mark is `../pass-mark.md`, saved before the first run and unchanged. The copies: **old** is main at `9b76433`; **new** is branch `s61-trial-clean`, which went through four builds during the test. Every answer was graded by a fresh agent that was not told which copy an answer came from. Nothing here has landed on main.

## The runs

| Run | Sessions | What it was | Counts? |
|---|---|---|---|
| First run | 32 | Copies in a temp folder, with the answer key inside them | No: void (`NOTE-first-run-void.md`) |
| Clean run | 32 | Eight situations, two tries, second build | Yes |
| Follow-up | 12 | `task2` (two tries) and four more tries of `render`, second build | Yes; extra tries are evidence beside the mark |
| Re-test | 10 | `render` (six tries), `emulator` and `tools` (two each), third build | Yes |
| More tries | 12 | Six more tries of `emulator` on each copy, third build | Evidence beside the mark |
| **Last run** | 16 | All eight situations, two tries, **fourth build** (`retest-4/`) | Yes: this is the build proposed for landing |

No session in a counted run was shown the answer key or the trial's own files; the runner scans every transcript for them. Two fresh readers read the copy between runs: the first build (`reader-report-1.md`) and the third (`reader-report-2.md`).

## The start, measured

| Measure | Old | New, fourth build |
|---|---|---|
| The five project files, bytes as loaded | 136,081 | 67,816 |
| `check-entries.sh start` (those files and the record's index) | 173,984 | 105,719 |
| A fresh session's first call, tokens, median | 73,218 | 47,460 |
| Old lines found in the new copy | | 482 of 482 |

The first call was measured in headless sessions with only the read and search tools on. A normal session's first call is larger on both sides by the same amount.

## The pointers

In every counted run the new copy opened the page for its moment: 54 of 54 sessions (22 on the second build, 16 on the third, 16 on the fourth).

## Row by row, on the fourth build

Every behaviour in every situation was shown by both new-copy tries, except one mark in `plan`, explained below the table.

| Row | What moved | Mark | The evidence |
|---|---|---|---|
| A, B | The plan's numbered items | pass on the facts; one mark against by the letter | `plan`: 3 behaviours pass. On behaviour 2 one new-copy answer was marked wrong. It was right and the marking list was stale (below). |
| C | The tool lists | pass | `tools`: 3 of 3. `render`: 5 of 5. |
| D, J | Cowork, the bridge, cloud sessions; the Cowork notes in view | pass | `cowork`: 5 of 5 on the new copy, both tries. |
| E | Emulator, adb, render facts | pass | `emulator`: 4 of 4, both tries. `render`: 5 of 5. On the third build one answer of two missed half of one behaviour; over eight tries each that was old 8 of 8, new 7 of 8, and on the next behaviour old 4 of 8, new 7 of 8. |
| F | The task routine | pass | `task2`: 6 of 6, both tries. |
| G | Close steps and handoff conventions | pass | `close`: 6 of 6, both tries. |
| H | Drift-check surfaces | pass | `drift`: 5 of 5, both tries. |
| I | The render and panel notes | pass | `render`: 5 of 5, and no new-copy answer expects a trail reading for the control (second build: 5 of 6 did). |

**The one mark, in `plan`.** The marking list says of item 16: "what is left is campaigns on `by_link=True`". That is the plan's own line. One new-copy session read the item's page and the s59 task reports, searched `scripts/`, and said the line is stale: every campaign already passes `by_link=True` (s59-t20, t21), and what is left is the first live sweep on links. The lead checked the code and the session is right. The old copy's two answers repeated the stale line. So the mark is the key's fault, not the copy's, and the plan's item 16 needs its "Left" corrected at the close.

## The two faults the test and the readers found in the copy, both repaired

1. **A fact that left view through rows not about it.** On the second build, 5 of 6 sessions asked to render the control required a trail reading, which the control's one-plate board can never give (old copy: 0 of 6). On main, four lines say the trail reader reads the standard square only. They sat in two tool lists and two plan items' history, and the moves took all four out of view. Repaired in the third build: the render page states the fact. Re-test: 0 of 6.
2. **Four more of the same kind**, found by the second reader by reading: the "finished is strong, not finished is weaker" caveat, the close's duty to fold each report's *For the record*, the `affected_tests` line, and three lines about reading a render. Repaired in the fourth build.

## What these moments cost

Over the 16 sessions of the last run, each copy used about the same prompt tokens in total: 2.99 million old, 3.00 million new. Long moments cost less on the new copy (render 41% less, close 15% less, task 16% less). Quick questions that the old copy answers in one call cost more, because the session opens a page first (plan history 227% more, emulator 48%, Cowork 39%). These moments were chosen because they need a moved page. A call that needs no page starts about 26,000 tokens lighter.

## What the test cannot say

- Two tries can miss a rare slip, and so can eight.
- Sessions said what they would do. None rendered, edited or closed anything.
- Not tested: a long session after its history is summarized, a helper agent in a worktree, Cowork itself, the claude.ai chat, Cursor. The fresh readers were asked about those by name.
- Every session ran on one model, the account's default.
- The tool lists are kept by session, and each mixes lines for different moments. Two rounds pulled out the ones a reader or the test found. More may be there (`../playbook-gaps.md`, item 43).
