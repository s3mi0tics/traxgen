# s59-t47 — how often a seen finish is verified while the rules say the course is not VALID

**Status:** DONE

**In one paragraph:** I re-labelled every run on disk that has its course bytes with today's code, 416 runs in all. 306 are verified by a trail end in the last frame. The rules call 278 of those VALID, 0 INVALID and 28 UNMEASURED. All 28 are boards with several launch pads (26) or old balcony courses (2), and none is a hand-out. Every hand-out verified by the last frame reads VALID, because deliver plays only routes the checker calls VALID. So requiring VALID for a clear-view finish would move no hand-out today. It would move 8 finished runs in the labelled set from verified to rejected. The only INVALID case anyone has built is s59-t30's synthetic one. The doc is `allostatik/knowledge/docs/s59-seen-finish-vs-rules.md`.

## Open (written before the work)

- **Goal:** Count, read-only, for the question waiting on Colby (day report item 8): every labelled or handed-out run on disk whose label is verified by a seen trail end while `track_graph.check_course` says INVALID or UNMEASURED for its course; name each, with the rule that refuses it, and say whether the eye agrees with the trail in its last frame. Write `allostatik/knowledge/docs/s59-seen-finish-vs-rules.md`.
- **Scope:** `allostatik/knowledge/docs/s59-seen-finish-vs-rules.md`
- **Budget:** 60 minutes; read-only; no renders, no adb.
- **Done check:**
  1. *Step:* walk `screenshots/deliver/*/deliver.json` rows, `screenshots/finish_frames/*` with known courses, and `MEASURED_FINISHES`; for each verified-by-trail run, rebuild or load its course and run the checker; tabulate.
  2. *True after:* the doc lists every such run (code, where, the rules' verdict and reason, the trail reading), with totals, labelled measured/inferred/guess; if there are none on disk, it says so and names the synthetic case from s59-t30.
  3. *Miss cases:* a run counted from a stale stored verdict instead of re-running the checker; a course whose bytes can't be found counted as either.
  4. *Reads:* `traxgen/trail.py` `label_run` (the `trail.frame is None or valid` path); `scripts/deliver.py`; s59-t30's report.
  5. *Check:* the doc's totals add up to the runs read.

## Close

- **What happened:**
  - I wrote a scratch scan (`t47-scan.py` in the session scratchpad). It finds every run folder under `screenshots/deliver/` and `screenshots/finish_frames/` with a `frames.json`. For each run it finds the course bytes the run was uploaded from: deliver's own `cN.course`, `uploads.json`, or a manifest anywhere under `screenshots/` that names the code and a `.course` file. It checks the sha256 wherever a manifest gives one. Then it runs `read_run`, `judge_finish`, `check_course` and `label_run`, as `deliver.judge` does. It trusts no stored label or verdict.
  - 563 folders: 110 have no course bytes (24 control runs, 86 unsaved `finish_frames` boards), and 37 have no frames after play. That leaves 416 read, at 2026-12-18 15:51, while a night was running.
  - `MEASURED_FINISHES`: I rebuilt all 20 courses with `finish_record.build_cell_course`, and all 20 sha256s matched. The rules agree with the burst on 20 of 20. None has frames on disk, so none can be verified by a trail.
  - I looked at the last frame of all 28 hits on 14 labelled contact sheets. In every one, each trail I can see ends in or on a goal.
- **What changed:** `allostatik/knowledge/docs/s59-seen-finish-vs-rules.md` (new) and this report.
- **Evidence:**
  - The scan agrees with the existing scorer. On `eval_hidden_miss`'s 142 runs, with `E6YBPSFZ9B` relabelled as that script does, it gives finished 114 / 13 / 0 and missed 0 / 0 / 15. That is s59-t30's "before" row exactly.
  - The totals add up. Labels: 307 verified + 23 unverified valid + 86 rejected = 416. Verified: 306 by the last frame + 1 by an earlier frame. Last frame: 278 VALID + 0 INVALID + 28 UNMEASURED = 306. 0 sha256 mismatches, 0 errors.
  - Deliver candidates: 267 read, 253 verified by the last frame, all VALID. `route_search._is_valid` (line 577) keeps only VALID routes.
  - Only `scripts/deliver.py`, `scripts/eval_hidden_miss.py` and `scripts/render_course.py` call `label_run` (grep).
  - `task_check`: `s59-t47: in scope -- 2 files changed since open commit a97eb35, all declared`.
- **Decisions made inside the task:**
  - I counted every run with course bytes, probe boards included, not only hand-outs and the labelled set. The doc splits them into four groups, so a reader can keep only the groups they care about.
  - The control `KN6F459ZR3` is not counted, because its uploaded bytes are not on disk. The doc gives its rebuilt course's verdict (VALID) as inferred.
  - I counted the running night's round as far as it had got at scan time, and the doc says so.
  - The eye readings come from cropped, downscaled last frames, and the doc labels them as eye readings.
- **For the record:**
  - Colby's question (day report item 8) has its count. Requiring VALID for a clear-view seen finish moves 0 hand-outs on disk. It moves 8 labelled finishes (`6ZX7WEFRTJ`, `95LZ9N3ISO`, `OGIVHBFRK7` x2, `PROBOOK12`, `T8BHWZYO9R`, `THIIEUH35Z`, `TKLKNFJGT3`) from verified to rejected, and 20 probe-board runs that no pipeline labels. No run on disk is verified while the rules say INVALID.
  - Named, not fixed: on a board with several pads, a pad with no trail does not count against the run. So `QUQF9P52HG` reads verified on 1 of 7 pads. This is by design in `judge_trail` (a pad with no trail loaded no marble), and it cannot reach a hand-out while hand-outs have one pad.
  - Named, not fixed: `OGIVHBFRK7` run 1's reader found 4 trail ends where the eye sees 6.
  - Seen on the way: 5 hand-outs from s58's first night (`GMLEHTJNTT`, `MZUAK96LU6`, `VJ4CM76ARU`, `TV7WBR7QUI`, `XM353ZDJNJ`) were stored and handed out as verified. Today's code reads them as unverified valid (goal under the raised route; rules VALID).
- **Friction:**
  - Over budget, about 100 minutes against 60. The scan itself took 11 minutes on 2 workers, kept low because a night was running on the emulator. The rest went on finding course bytes across a dozen manifest shapes and on the eye readings.
  - No single index maps a share code to its course bytes. `score_trail_maps.labelled_runs` covers the labelled set, and no manifest names a course file for the 86 `finish_frames` runs without one. Most look like probe boards built in code and never saved (guess). A probe that saved its course, and named it in its manifest, would let later counts include them.
  - The scan scripts stay in the scratchpad, because the scope is the doc alone. The doc names them.
- **Next:** Colby's answer on whether a clear-view seen finish should also need VALID. A yes is a one-condition change in `label_run`, and it would move the 8 labelled runs above.
