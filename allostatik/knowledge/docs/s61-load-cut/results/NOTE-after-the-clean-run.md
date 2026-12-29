# After the clean run (2026-12-28, 22:10)

The pass mark is unchanged. Two things were added after the clean run was graded, and neither changes a mark already given.

## 1. The `task` situation tested nothing, so `task2` replaces it for row F

The `task` prompt said the docstrings in `tests/test_frame_stability.py` "still call the tolerance unmeasured". The lead took that from `plan.md` (*Named, not fixed*, s58) without checking it. Three of the four sessions looked, found the work done in s59-t15, and rightly opened no task. So the old copy missed all six behaviours and, by the pass mark, none is judged. Row F has no verdict from `task`.

`task2` asks for a change that is not in the code (a `repeat` argument on `chime`). Its marking list is `task`'s, word for word. It runs on both copies, two tries each, like the rest.

## 2. More tries of `render`, as evidence beside the mark

By the pass mark, rows I, E and C fail on `render`: both new-copy answers said that `--course` gives the control a trail reading, and neither old-copy answer said it. The claim is wrong. The trail reader refuses every board but the standard square, and the control is on one plate (checked: `trail.layout_and_hidden` raises on the control's course).

Two tries cannot say whether the cut causes that or chance does. Four more tries of `render` run on each copy. They do not undo the fail. They are there so Colby can see how often each copy makes the claim.
