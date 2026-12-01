# s55-t52 — #39 live: is a piece on a transparent level 1 small stacker higher than layer_height / 0.36?

**Status:** DONE

**In one paragraph:** **#39 is answered for the one-past rails: a piece on a transparent level stands 1 small stacker above `round(layer_height / 0.36)`.** s55-t39's repro (`38OYU2XAEC`) has a pad 12 up and a short rail to a basin on a level at 2.16. That is a drop of 6 by today's heights, one past the limit the app refuses to draw, yet the rail was drawn and the marble finished: trail 19.7 px in the basin, burst 33. The control (`PZXTMLLHVZ`, a drop of 5) finished too, trail 20.2 px. Under +1, s55-t28's "a rail onto a level must fall at least 1" is just the ordinary rail rule: the flat rail that bounced was climbing 1. The +1 correction ripples through `heights.py`, `track_graph` (DROP_GAP, BOUNCES), `route_search` (level heights and falls), `trail` (raised points) and the validator. It is left as s56's first job, because two parallel tasks own `heights.py`, `validator.py` and `route_search.py` right now. The four 21-22 rails (s55-t39) remain unexplained.

## Open (written before the work)

- **Goal:** Play s55-t39's repro (`screenshots/corpus_rails/repro.course`: a pad 12 up, a short rail to a GOAL_BASIN on a level at 2.16, a drop of 6 by today's reading and 5 under +1) and its control (`repro_drop5.course`), in one boot. Third wave of parallel work after Colby's "use it all".
- **Scope:** none.
- **Budget:** one boot, two codes.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* A verdict on +1: the repro drawn and finished means level pieces stand at +1.
  3. *Miss cases:* a claim without evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** the repro drawn and finished means +1; not drawn means the offset is under 1 and the six corpus rails are saved-but-undrawn; the control must finish or the repro says nothing.

## Close

- **Evidence:**
  - `38OYU2XAEC`: placement active, finished by trail (19.7 px, heading 2) and by burst (33). The frame `screenshots/corpus_rails/repro_last.png` shows the rail drawn from the tall pad to the basin on the level.
  - `PZXTMLLHVZ`: active, finished by trail (20.2 px) and by burst (glow, 1 sparkle).
- **Declared outcomes:** (a), drawn and finished, held: +1.
- **For the record:**
  - `decisions.md`, new: a piece on a LARGE_LAYER stands at `round(layer_height/0.36) + 1` small stackers (s55-t39 corpus: clears the six one-past rails and flags none of 11,169; live here).
  - `plan.md`: s56's first job is the +1 correction through heights, the checker (DROP_GAP becomes 7, the BOUNCES rule folds into rising), route_search, trail and the validator, re-checked against every s55 level record.
- **Next:** s55-t53, `deliver --levels` live with s55-t40's reader.
