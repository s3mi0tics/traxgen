# s55-t53 — `deliver --levels` judged by s55-t40's level trail reader, live

**Status:** DONE

**In one paragraph:** s55-t40's level trail rule, on four fresh level courses: **2 finished by trail**, `P5X6ED4FYH` and `NKTHN5GQFC`, both handed out, the burst agreeing (30 and 34). On the other two, `WRHWR4OWJN` and `5G54M37F4X`, the reader saw two trails and judged one of them outside a goal, while the burst said finished (33 and 21). Those are false misses, so no wrong code was handed out. But **the declared outcome, at least 3 of 4, failed**: the rule has a false-miss mode on courses it was not built from. Most likely the second trail is not attributed to the CATCH, so it is judged against the pad. The frames are on disk for s56.

## Open (written before the work)

- **Goal:** the first run of s55-t40's level trail rule on level courses it was not built from: `deliver --levels --with DROP,SPIRAL --count 2 --candidates 4`, which hands out a level course only when it finishes by trail.
- **Scope:** none.
- **Budget:** one boot.
- **Outcomes declared before any live run:** at least 3 of 4 finish by trail, with the burst agreeing; 0 trail finishes the burst contradicts.
- **Done check:**
  1. *Step:* the run.
  2. *True after:* verdicts and bursts in the manifest.
  3. *Miss cases:* a trail finish the burst and frames contradict.
  4. *Reads:* the manifest, plus a frame for any disagreement.
  5. *Check:* the manifest.

## Close

- **Evidence:** `screenshots/deliver/20261201-055747/deliver.json`. Per code, the trail's verdict, then the burst:
  - c1 P5X6ED4FYH: finished; 30.
  - c2 WRHWR4OWJN: not finished, "1 of 2 trails end outside a goal"; burst finished, 33.
  - c3 NKTHN5GQFC: finished; 34.
  - c4 5G54M37F4X: not finished, "1 of 2 trails end outside a goal"; burst finished, 21.
- **Declared outcome:** at least 3 of 4 by trail: **not met**, 2 of 4. No trail finish contradicted by the burst: met.
- **For the record:** `plan.md`: the level trail rule (s55-t40) gives false misses on 2 of 4 fresh courses. Fix it against these frames before trusting it for `deliver --levels` volume. #42 is narrower but not closed: the reader can hand out level courses, conservatively.
- **Next:** the merges, then the re-close.
