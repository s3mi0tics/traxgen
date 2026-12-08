# A goal under a level, and a miss the camera cannot see well: a proposal (#44)

*s58-t6, 2026-12-07. This is a proposal. The pick is Colby's. Nothing changes in `trail.py` or `deliver.py` until he says which.*

## The question

Some goals sit on the ground where a see-through level is drawn over them on screen.
`E6YBPSFZ9B` is one.
Its marble finished.
But its trail fades where it passes under the level's frame, so the trail breaks into pieces.
The reader sees the broken pieces end outside the goal and calls it a miss.
Under D134 a seen miss is always rejected.

Colby's question: when the goal is drawn under a level, should that "miss" become "cannot tell"?
Then earlier frames and the track rules would decide instead.

## What I measured

Every number below is printed by one command.
It reads frames already on disk and changes nothing.

```
uv run python -m scripts.eval_hidden_miss              # the 18 runs with a goal under a level, a few minutes
uv run python -m scripts.eval_hidden_miss --all        # all 142 labelled runs, about 15 minutes
uv run python -m scripts.eval_hidden_miss --search 25  # adds every 25th route of the search, about 7 minutes more
```

**The labelled runs.** These are the 142 runs s57-t21 scored: 127 finished, 15 missed.
`E6YBPSFZ9B` counts as finished, as s57-t2 found.

- 18 of the 142 have a goal drawn under a level.
- The reader already refuses 13 of those 18. They are the height boards. Their last frame already says "cannot tell".
- That leaves 5 runs the reader reads. 4 read finished. Only `E6YBPSFZ9B` reads a miss.
- So a rule that only touches a seen miss under a level can change one labelled run: `E6YBPSFZ9B`.

**What the earlier frames say about `E6YBPSFZ9B`.** They see the marble arrive.
In frame 0 the trail grows outside the goal's circle.
In frame 1 it grows into the goal: 120 of its 132 new pixels lie inside the circle.
After frame 1 the trail never grows again.
That is the test s57-t21 already uses on the hidden height boards (`trail.earlier_frames`), unchanged.
I also looked at the frames by eye: the pink trail runs into the goal circle in frame 1 and stops there.

**The labels, over all 142 runs** (verified / unverified valid / rejected):

| rule | finished (127) | missed (15) | misses handed out | misses caught only by the rules |
|---|---|---|---|---|
| today (D134) | 124 / 2 / 1 | 0 / 0 / 15 | 0 | 5 |
| earlier frames only | 125 / 2 / 0 | 0 / 0 / 15 | 0 | 5 |
| cannot tell | 125 / 2 / 0 | 0 / 0 / 15 | 0 | 5 |

Today's row matches s57-t21's table exactly, with the same 5 rules-only misses: the three flat rails that bounce back, `NEJM79WSO7` and `W8IEN7MG92`.
So this script reads the runs the way s57-t21 did.
Both new rules change exactly one label: `E6YBPSFZ9B`, from rejected to verified.
Neither hands out a miss.
The 5 misses caught only by the rules stay the same 5.
On the runs we have, the two new rules cannot be told apart.

**Where they differ: the courses deliver will play.**
The search at deliver's depth, every 25th route (rails and levels on, 3 pieces, 1 rail):

- 186,179 routes checked; 181,996 the rules call VALID; 181,705 of those the trail reader reads (deliver's default filter).
- 272 of the 181,705 have a goal under a level: 0.15%.
- All 272 are level routes. That is 272 of 2,665 readable level routes, about 1 in 10. No flat or rail route has one.
- Times 25, that is roughly 6,800 courses in the whole search.

On those courses a seen miss is rejected today.
"Cannot tell" would let the rules hand such a course out as unverified valid, unless earlier frames verify it.
"Earlier frames only" would verify it when the earlier frames see the marble come in, and reject it otherwise.

## The change, ready to make in one step

Options 2 and 3 (below) need the same change. They differ in one line.

**`traxgen/trail.py`.** About 25 lines.

1. A function that finds goals drawn under a level's plate: any goal within half a cell step (`HANDOFF_PX`) of a level's cell on screen, with the level standing higher than the goal. Levels are `LARGE_LAYER` (radius 2) and `SMALL_LAYER` (radius 1), at `heights.layer_base`. It is `plate_hidden` in `scripts/eval_hidden_miss.py`, moved over.
2. In `read_run`, after `judge_trail`: when the reading is a seen miss and a goal is under a level plate, ask `earlier_frames`. If they say finished, return that reading (it carries the frame). Otherwise return the miss unchanged. For option 3, return a "cannot tell" reading instead of the miss.
3. Update `read_run`'s docstring. It already says a seen miss stays a miss "on a course whose goal is in clear view". This makes "clear view" include the level plate.

The `read_run` part, as a sketch (option 2; the comment is option 3's one-line difference):

```python
reading = judge_trail(before_png, frames[-1], layout)
if hidden:
    ...  # as today
elif reading.finished is False and goals_under_level_plate(course):
    seen = earlier_frames(before_png, frames, layout)
    if seen is not None:
        return TrailReading(True, seen.reason, reading.ends, seen.frame)
    return reading  # option 3: TrailReading(None, "... cannot tell ...", reading.ends)
```

`scripts/eval_hidden_miss.py`'s `read_with` is this logic as a wrapper; its tests are the ones to carry over.

**Tests in `tests/test_trail.py`.** `E6YBPSFZ9B` on disk reads verified at frame 1. A synthetic seen miss under a level with silent earlier frames stays a miss. A seen miss in clear view never asks earlier frames (an existing test).

**`scripts/deliver.py`.** No change. `judge` already calls `read_run` and `label_run`.

**`scripts/render_course.py`.** No change. It keeps only the before and last frames, so earlier frames cannot help there. Under option 2 it prints rejected for `E6YBPSFZ9B`; under option 3 it would print unverified valid.

**`scripts/occlusion_census.py`.** Optional: import the new function instead of keeping its own level-plate code.

## Moving `hidden_by` into the library is not needed

#44 said the rule would need `occlusion_census.hidden_by` moved into the library.
It does not.
`hidden_by` looks at levels, towers, raised pieces and rails.
For levels it looks at two things: pieces standing on a level, and the level's plate.
The reader's own rule (`layout_and_hidden`) already covers pieces on a level and the line from a raised pad to a drop piece.
So the only part the reader lacks is the plate.
Where the reader reads the course, the plate alone finds the same goals as all of `hidden_by`'s level rule: 5 of 5 runs on disk, 272 of 272 routes in the search sample with no extra ones flagged, and every goal cell swept around one level (a test).
Moving the whole of `hidden_by` would take over 100 lines and two private imports from `traxgen/validator.py`. The plate part is about 20.

## Gaps worth knowing

- **One pad can release two marbles** (D106). `earlier_frames` checks for one pad and one goal, not one marble. On a two-marble course, the last growth is one marble's. If that marble finished and the other missed, options 2 and 3 could verify a miss. The rules would also have to call it VALID. No labelled run has this shape.
- **A marble that bounces back along its own trail** grows nothing new. Earlier frames can then read its stop as inside the goal. `spiral_side5_rail` came close: 87% against the 90% bar (s57-t21). The rules reject all three bounce misses, so none was handed out. This gap exists today too.
- **The labelled set is small where it matters.** Only 5 runs with a goal under a level are read by the reader, and only 1 is a seen miss. The rule's real test is the first live night that plays such courses.
- **A planted level miss** (s58-t4) whose goal sits under a level would be judged by the new rule too. Under option 3 it fails the grader if the rules call it VALID. Under option 2 it fails only if earlier frames also see it come in.

## Three options

**1. Leave it.** A seen miss stays rejected, even under a level.
Cost: false misses like `E6YBPSFZ9B` are thrown away. That is 1 of the 5 readable runs with a goal under a level on disk.
Risk: none new. Nothing changes.

**2. Earlier frames only.** On a course with a goal under a level, a seen miss is re-read by the earlier frames.
If they see the trail come into the goal and stop there, and the rules call the course VALID, it is verified.
Otherwise the miss stands and the course is rejected.
Cost: a finish whose earlier frames miss the arrival is still thrown away.
Risk: to hand out a real miss, two checks must fail together. The rules must call it VALID, and the earlier frames must see it stop inside the goal.

**3. Cannot tell** (the question as asked). On such a course a seen miss becomes "cannot tell".
Earlier frames may verify it. If they cannot, the rules decide: VALID means unverified valid, handed out.
Cost: none on disk.
Risk: one check guards it, the rules. A wrong rule on a course with a goal under a level would hand out a miss marked unverified valid. Such goals sit in about 1 in 10 of the level courses deliver reads (272 of 2,665 in the sample). D134 already pays this price where the camera sees nothing. This option extends it to places where the camera did see something, just not clearly.

## My pick: option 2, earlier frames only

It rescues `E6YBPSFZ9B` the same way option 3 does.
It asks for direct evidence before it overrules what the camera saw.
It adds no misses caught only by the rules. On disk both new options keep that at 5 of 15. On new courses, option 3 moves every seen miss under a level that earlier frames cannot confirm into that group. Option 2 moves none.
Its price is that some real finishes under a level may stay rejected. That loses a course, which is the cheaper mistake.
Colby wants labels he can trust. A miss that two checks agree on is a stronger label than one the rules alone decide.

If option 2 throws away too many finishes later, option 3 is a one-line step from it.
