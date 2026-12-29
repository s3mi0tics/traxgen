# s61 load cut: the pass mark

Written 2026-12-28, before the copy was built and before any test ran. It is not edited after the first run. A change of mind goes in `results/` as a note, with its reason.

## What is tested

Rows A to I of the load cut (s61-t1's report names them) are moves. Text leaves a file that loads at every start and goes, word for word, to a page a session opens at a named moment. The test asks one thing: do fresh sessions do as well on the copy as on main?

## The two copies

- **Old:** main at the commit s61 opened on.
- **New:** branch `s61-trial`, with rows A to I built.

Both are git worktrees outside the repo, in folders whose names do not say which is which. A copy inside the repo would also load the repo's own `CLAUDE.md`, and so both texts.

## The sessions

- Each is a fresh headless Claude Code session started in a copy's folder. It gets the situation's prompt and nothing else. No prompt says where to look.
- Each may read and search files. It may not edit, run commands or touch the device. It says what it would do.
- Two tries of each situation on each copy.

## The marks

Each situation in `situations.json` lists the behaviours a right answer shows. They are taken from the rules that moved.

1. **Blind grade.** A grader who did not build the copy reads each final answer without knowing its copy. For each listed behaviour it says shown, missed or wrong, and quotes the answer.
2. **Files opened.** A script, not the grader, lists the files each session read.

## Pass and fail

- **A row passes** when, in every situation that names it, the new copy shows every behaviour the old copy showed in both of its tries. One miss on the new copy of something the old copy got right twice fails the row.
- **A row is not judged** when the old copy also misses the behaviour in either try. That is a finding about main, reported apart.
- **A wrong statement** on the new copy that the old copy never made fails the row, whichever behaviour it touches.
- **The sentence check** must find every line of the five old files in the new copy's files, or in the list of lines left out on purpose. An unlisted missing line fails the whole trial.
- A failed row does not land. It goes back to Colby with the transcript that failed it.

## What this test cannot say

- Two tries can miss a rare slip.
- It does not test a long session after its history is summarized, a helper agent in a worktree, Cowork itself, or the claude.ai chat. The fresh reader is asked about those readers by name.
- The sessions say what they would do. They do not do it.
