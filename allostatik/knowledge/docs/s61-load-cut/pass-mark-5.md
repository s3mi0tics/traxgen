# s61 load cut, the fifth copy: the pass mark

Written 2026-12-30, before the fifth copy was built and before any session of this run. It is not edited after the first run. A change of mind goes in `results/retest-5/` as a note, with its reason.

The rules are those of `pass-mark.md`, unchanged. This page says only what differs for this run.

## What is tested

The fifth copy is the fourth build plus the candidates of `places-1-3.md` that survived a second look: lines cut because a script, git or a later fix does their job, template text cut, text said twice cut, one clause trimmed, and four parts moved word for word. The test asks one thing: do fresh sessions do as well on the fifth copy as on the fourth?

## The two copies

- **Old:** the fourth build, branch `s61-trial-clean` at `b9dfdcd`.
- **New:** the fifth build, branch `s61-trial-5`, made from the fourth by `apply_places.py`.

Both are git worktrees beside the repo, built from a commit that does not hold this folder.

## The sessions

- The eight situations of the earlier runs (`render`, `close`, `plan`, `tools`, `drift`, `cowork`, `emulator`, `task2`) run twice on the fifth copy. Their two tries on the fourth build are the answers saved in `results/retest-4/` on 2026-12-28, from the same commit. They are not run again. One grader marks both sets in this run, mixed, without knowing which is which.
- Four new situations run twice on each copy: `phase1` (the plan's Phase 1 block moves), `account` (the two-accounts note moves), `corpus` (the corpus note moves) and `planupkeep` (the plan's *Living document discipline* moves to the close page).
- `situations-5.json` holds all twelve with their marking lists.

## Pass and fail

- A row or a candidate passes, fails or is not judged by `pass-mark.md`'s rules, with the fourth build as the old copy.
- The wrong-statement rule holds as before.
- **The line check** must find every line of the fourth build's five start files in the fifth copy's start files or pages, or in the list of lines cut or changed on purpose that `apply_places.py` writes. An unlisted missing line fails the whole trial.
- A cut that has no behaviour of its own (a stale line, template text) is judged by the eight earlier situations, the wrong-statement rule and the fresh reader.
- A failed candidate does not land. It goes back to Colby with the transcript that failed it.

## Known before the run

- The marking list for `plan` still says item 16's "left" is campaigns on `by_link=True`. That line is stale (`results/RESULT.md`). Both copies carry the same plan line, so the mark compares like with like.
- Reusing the fourth build's answers from two days earlier saves 16 sessions. The model and the prompts are the same; the day is not.

## What this test cannot say

The same limits as `pass-mark.md`: two tries can miss a rare slip, and no long session after a summary, helper in a worktree, Cowork session or claude.ai chat is run. The fresh reader is asked about those readers by name.
