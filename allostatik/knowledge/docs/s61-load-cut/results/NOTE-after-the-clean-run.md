# After the clean run (2026-12-28, 22:10)

The pass mark is unchanged. Two things were added after the clean run was graded, and neither changes a mark already given.

## 1. The `task` situation tested nothing, so `task2` replaces it for row F

The `task` prompt said the docstrings in `tests/test_frame_stability.py` "still call the tolerance unmeasured". The lead took that from `plan.md` (*Named, not fixed*, s58) without checking it. Three of the four sessions looked, found the work done in s59-t15, and rightly opened no task. So the old copy missed all six behaviours and, by the pass mark, none is judged. Row F has no verdict from `task`.

`task2` asks for a change that is not in the code (a `repeat` argument on `chime`). Its marking list is `task`'s, word for word. It runs on both copies, two tries each, like the rest.

## 2. More tries of `render`, as evidence beside the mark

By the pass mark, rows I, E and C fail on `render`: both new-copy answers said that `--course` gives the control a trail reading, and neither old-copy answer said it. The claim is wrong. The trail reader refuses every board but the standard square, and the control is on one plate (checked: `trail.layout_and_hidden` raises on the control's course).

Two tries cannot say whether the cut causes that or chance does. Four more tries of `render` run on each copy. They do not undo the fail. They are there so Colby can see how often each copy makes the claim.

## 3. What the extra tries showed (22:25)

A second blind grader read all twelve `render` answers for one question: does the answer expect `--course` to give the control a trail reading?

| Copy | yes | hedged | no |
|---|---|---|---|
| old (main) | 0 | 4 | 2 |
| new (second build) | 5 | 0 | 1 |

The one new-copy "no" still implied it. So the fail is the cut's, not chance. The cause: four lines in main's start say trail reading is for the standard square only (`environment.md` lines 92 and 98, `plan.md` lines 71 and 73, at `9b76433`). Rows B and C moved all four out of view, to `tools.md` and `plan-items-s61.md`. The render page held none of them.

`task2`: row F passes, six behaviours of six on both tries of both copies.

## 4. The third build

`apply_moves.py` now puts the `--course` tool note (s53) on the render page, and the render page states the fact in one new sentence. The repaired copy is re-tested on the three situations the repair touches: `render` (six tries), `emulator` and `tools` (two each). The old copy's runs for those are reused as they are. Results go to `results/retest-3/`.
