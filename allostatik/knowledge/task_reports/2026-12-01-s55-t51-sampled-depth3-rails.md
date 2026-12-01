# s55-t51 — depth-3 routes with a rail, picked by `sample_routes`, live

**Status:** DONE

**In one paragraph:** `sample_routes` (s55-t41) picked 8 depth-3 routes with a rail in 21.5 s, which listing could not reach in useful time. **8 of 8 finished by trail.** On XS6ZQR9M7W the burst read 5 sparkles, under its threshold, and said not finished while the trail said finished: the burst's known miss again (#42's evidence). All 8 picks were three curves and a goal rail with a flat rail. The sampler's per-start first route favours the kinds that sort first, so its picks are not varied in kind (a note for t41's sampler).

## Open (written before the work)

- **Goal:** the first live use of s55-t41's `sample_routes`: 8 routes with three middle pieces and a rail, which listing could not reach in useful time. They are judged through deliver's own `run` (upload, one boot, trail), driven from a scratch script, because deliver's wiring belongs to s55-t40.
- **Scope:** none. The driver lives in the scratchpad; output goes to gitignored `screenshots/deliver/`.
- **Budget:** one boot.
- **Outcomes declared before any live run:** at least 6 of 8 finish by trail.
- **Done check:**
  1. *Step:* sample, build, `deliver.run`.
  2. *True after:* 8 verdicts.
  3. *Miss cases:* a pick that is not VALID; burst-only counted.
  4. *Reads:* the manifest.
  5. *Check:* the manifest.

## Close

- **Evidence:** `screenshots/deliver/20261201-054524/deliver.json`. Codes: G9OI4V4LTT, L7V5EGGF6V, KXTO8SAI3K, XS6ZQR9M7W, S5MIP4J2UC, 87D6D8WV49, ENCUXX24WQ, LL454XXQUF. Bursts: 29, 29, 33, 5, 4, 28, 20, 13.
- **Declared outcome:** at least 6 of 8: met, 8 of 8.
- **For the record:** `sample_routes` works live. Its picks all use the first-sorting kinds; spreading picks over kinds is the follow-up.
- **Next:** deliver wired to `sample_routes`.
