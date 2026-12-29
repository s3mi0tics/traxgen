# traxgen — Plan

This file holds the project's **direction**: what's in flight, where it's going, and in what order it gets there. Where things stand is the newest log entry's, `log/s<N>-outcomes.md` (since s58, Allostatik 0.3.16); s58's entry also holds this file's old *Current state* and *Open questions*, moved there verbatim. The architecture — what a layer is, how the pieces compose — lives in `CLAUDE.md` and the README. The project's purpose and direction live in `project-instructions.md` and `vision.md`. This file is the live state in between.

---

## Living document discipline

Keep this file current at session close, as part of the close routine in `workflow.md` — that routine owns the *how*; this is just what to touch here:

- **Item completed?** Remove it from Sequenced work in flight.
- **New work surfaced?** Add it to Sequenced work, naming its sequencing strategy.
- **Session done?** Write the session's entry: a new file, `log/s<N>-outcomes.md`.

This file is **operational state** only. Don't duplicate the session log (where things stand), the decisions (locked choices) or the observations (recurring process patterns) — point at them, and let each be the source of truth for its own domain.

## Phase 1 definition of done

`python -m traxgen generate --set vertical-starter` produces a `.course` binary that: (1) is accepted by the share-code upload endpoint, (2) loads in the official app via that code without errors, (3) uses only PRO Vertical Starter-Set (26832) pieces, (4) has a valid ball path from a starter to a goal, (5) fits on the set's 4 baseplates. Phase 1 closure is measured against this.

**Explicit v1 non-goals:** interesting tracks, variety, physics simulation, aesthetics, race mode, perpetual mode. Phase 1 proves the pipeline works end-to-end — nothing more.

**PHASE 1 CLOSED 2026-09-07 (s32).** On the command as written: `python -m traxgen generate --set vertical-starter` -> 177 bytes -> upload endpoint -> `KN6F459ZR3` -> rendered `active` by `render_course.py --fresh` on a cold boot with the main menu recognised before the first tap. Clauses (1)-(5) measured; (3) and (5) are true of `generate_minimal()` by construction. Closed rather than the DoD amended, per D070: moving the finish line to match a queue just shown to be pointed elsewhere would be the drift. **Phase 2's target is the generator** -- see Sequenced work.

**s42 (2026-10-22): clause (4) measured.** `KN6F459ZR3` finished by the app's finish burst, live by link (peak 1,115 vs threshold 30; s42-t5, D093). The closure stands on a measurement now, not on the play button.

**s41 (2026-10-08 to 18): by eye, `KN6F459ZR3`'s trail runs from the launch pad onto its goal rail and stops on it** (s41-t1). A read of one frame, not the check; clause (4) stays unmeasured until item 19's detector says so.

**s40 (2026-10-08): clause (4) was never measured.** It was read from the play button's triangle, which checks placement, not the path (*What is true now*). The closure stands until item 19's finish check runs on `KN6F459ZR3`; a reading that was never about the path is not grounds to reopen it either.

## Sequenced work in flight

**Order as of s60: (1) The load cut (Colby, 2026-12-28): his kickoff prompt is in the s60-to-s61 handoff, and `log/s60-outcomes.md`, *Carried to s61*, lists what rides with it. (2) The reader fix: a re-review of branch `s59-t78`, then its played control (`s59-t79`, three boards uploaded, not played), then Colby's merge call and his word on four codes (`T4345FD3PA`, `K2VFHAFPEO`, `3OF3VHZCM5`, `MH33G5AEOQ`). (3) The step rule: finish `s59-t77`, then Colby's call; main's rule is wrong on its open half, the cautious way. (4) `s59-t80` and `s59-t81`: a timed full run and a review before either merges. (5) Colby's queued calls, in `log/s59-outcomes.md` under *Waiting on Colby*. (6) Lanes (`knowledge/docs/s59-lanes-readiness.md`).** s59's step (1), the upgrade to Allostatik v0.6.0, is done (s60), and the conversion's step 8 with it. Where things stand is `log/s60-outcomes.md`, which points at s59's for traxgen's own state.

**Named, not fixed (s59):** the list is `knowledge/docs/s59-close-notes.md`. Two on main matter most: a closed side below a pad reads VALID outside the played shapes, and the rails round can hand those out (s59-t67); the reader does not count marbles (s59-t65).

**Named, not fixed (s58):**
- `.claude/settings.json`'s three `Write(/traxgen-door/...)` deny rules never match: Claude Code enforces `Edit(...)` for file writes (its `/status` diagnostics, 2026-12-15). They guard the render door (D090, D091), so the fix is Colby's call (#109).
- `scripts/night_tokens.py` defaults to `~/.claude/projects/...`; on the Max account pass `--project-dir ~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen`.
- The start: Claude Code counts the instruction files (the global `~/.claude/CLAUDE.md` included) against a 150k-character limit; they stood at 272k before s58's close. Keep each log entry's *where the project stands* short (#110). s58's close moved this file's old order lines (s40 to s57) to `log.md`'s s58 entry; the next trims are `environment.md`'s dated tool lists and `workflow.md` Part 2's dated notes.
- `night.json` stores each round's folder as an absolute path inside the worktree that ran it, so it goes stale once the worktree is removed (s58-t25).
- `deliver --help` still says `--levels` courses go out only when finished by trail (s58-t35); under D134 they can go out unverified valid.
- `tests/test_frame_stability.py`'s docstrings still call the tolerance unmeasured (s58-t12).
- `race_search.walks` copies `route_search`'s moves rather than sharing one walk (s58-t44, t51).

**The finished items (4 to 7, 10 to 15, 17, 18, 21, 22, 23) and the history of every item below are in `knowledge/docs/plan-items-s61.md`, word for word as they stood at s61.** Read it before you work on an item below, and whenever someone asks what was done on an item, when, or why. Item 7 was not struck through, but both of its halves are marked done. Each line below keeps the item's title, its sequencing word and what is left, in the old item's own words.

16. **Harness extraction: campaigns adopt `emulator.session()` and `wait_for_main_menu`, and their own `SETTLE_SECONDS` sleeps retire** — A live `run_sweep_queue --fresh` is the first proof. *relatedness* — one harness batch. **s58:** `start_campaign`, `_arrival_record`, `test_graph`'s imports from `scripts/` (s58-t7), and `tap_time` and `frame_times` in `RenderResult` (s58-t49) are done. Left: campaigns on `by_link=True`.
1. **Design the port-taxonomy instrument** — the attack on open unknown #7. *learning*. **2026-08-18 (s20): instrument (a) is built, run at full corpus scale, and calibrated** — 43,375 observations / 74 kinds / 652 courses, zero renders; see the session-log row. Its calibration passed (both oracle fixtures parse to the certified geometry; `classify_pair` returns CONNECTED). Port-record storage shape and corpus policy are locked in `decisions.md`. What remains of item 1: the vision-channel gate (zoom probe), chain-probe oracle semantics (well-formed vs completes-the-run), and where the committed record store lives in the repo.
19. **The harness checks that the marble finishes** -- *blast radius* -- every claim the record makes about a path rests on it. **s43: wired and run over the record.** `render_course(detect_finish=True)` (D094); `MEASURED_FINISHES`, 17 of 20 finish (D095). Left: the other three goal pieces. Task reports s43-t1, t2. **s57:** GOAL_BASIN done (D113, D117); FINISH_TRIGGER and FINISH_ARENA left.
20. **An unattended loop: the work runs between Colby's gates** -- *dependency* -- needs 19 and 18. **s56: decided (D132)** -- all five [decisions]; the proposal is `knowledge/docs/unattended-loop-proposal.md`. **s58: the first live night ran under `scripts.night`** (s58-t2, D132): 37 codes handed out, all verified and in the goal by eye; coverage met at 23:35; its token use measured (output 3.17M, cache read 808M; the main session 15.5%, each agent a median 1.86%, price-weighted). Left: #47 and the swap rule (Colby's calls #4 and #1).
2. **M5.a proper: traversal over the track graph** — *dependency* — the next generation step (`generate --set vertical-starter` producing something bigger than two tiles) needs it. **s44: first build.** `traxgen/track_graph.py` (D096): doorway nodes with direction of travel, injectable piece rules, every route must end in a goal, three-valued. **s48: the switch landed for one marble per switch** (D103, D104); `tracks_rule` takes a side that holds the marble. Courses where a switch could see a second marble read UNMEASURED. **s55:** the checker walks rails and heights (D123), the THREEWAY (D124), a level's drop pieces into a catch (D125) and the cannon's climb (D126). Every piece in Colby's set has a rule.
3. **Wire polling into `render_course`** — *blast radius* — smallest change that retires the 2026-08-07 stopgap. **s58:** the link load and `after_render_load` are polls, at tolerance 0.05 (s58-t12, t22, t28); a sidecar names each polled step (s58-t32). Still fixed sleeps: `after_load` on the typed route (its screen is the animating main menu, so stillness cannot poll it), the keyboard steps, the cleanup waits and `after_tap`.
8. **Teach the library the SkyTrax era** — **s57-t4: done for types and parser**, at upstream `e5a3d692e132` (`8d7974a` is gone from upstream history); 31 of 31 v7 corpus files match murmelbahn's dump. `mine_ports.py` and the probe scripts are not committed yet. *relatedness* — one schema-fidelity batch, now real upstream-documented work rather than a byte-skip.
9. **Re-verify `local_hex_position` honoring under the harness** — promote the tentative finding to resolved or falsify it; the manual-loop evidence is tainted by the clipboard failure. *bake-time* — cheap now that sweeps are routine.
24. **Keep looking for other finish signals;** **s53: answered** -- (a) the phone's log is silent (s53-t6); (b) [where the trail ends; standard square only] is now the deciding check (D117, s53-t7, t8); the burst reads either celebration as a second opinion (D116). Left: the trail on harder cases (order step 2), and (c)/(d) only if the trail fails somewhere.

## Triggered reviews

- monthly → check the tool's CHANGELOG.md for a newer release

- When a milestone completes → refresh the README's status paragraph (it drifts otherwise). **Fired 2026-09-07 (Phase 1 closed) and missed at that close; discharged 2026-09-09 (s33).** **Fired again by s55's generator and discharged in s55-t25.**
- When murmelbahn's schema changes upstream → update `types.py` to match and note the source commit in the docstring (per `.cursorrules`). **Fired 2026-08-18** — upstream `8d7974a` (PR #28) adds the SkyTrax era: v7 body, generation ids through 13, TileKind through 126. Scoped into Sequenced work item 8 (SkyTrax; this said "item 5" until s32 -- the number was reused); retire this note when it lands. **Retired 2026-12-07 (s57-t4):** item 8 landed for types and parser, at upstream `e5a3d692e132`; `8d7974a` is gone from upstream history.
- When `ROTATION_OUT_OF_RANGE` appears to false-positive on an app-accepted course → revisit the modulo-normalization hypothesis (open unknown #11).
- ~~When rendering in the emulator gets laggy → upgrade the harness from fixed sleeps to polling-based waits.~~ **Fired 2026-08-07**; stopgap applied and the polling primitives built. **Fired again 2026-08-10** via a different route — GPU throttling of an occluded emulator window, not general lag. Retire this row once Sequenced work item 3 (polling) lands.
- When the two Unity-surface waits (`after_load`, `after_render_load`) start failing → they cannot be polled via `uiautomator` (the game surface is opaque to it); a pixel-stability predicate is the only route. Not yet triggered — the IME step is what failed. **Built ahead of the trigger 2026-08-24 (s26)**: `wait_for_stable_frame` exists and is tested offline, but the two waits still run on fixed sleeps until item 3 wires it in. Retire this row when that lands. **s58:** `after_render_load` is wired (s58-t12, t28). `after_load` cannot be polled by stillness, because its screen is the animating main menu; keep the row until it has a signature.
- Monthly → check Allostatik's `CHANGELOG.md` for a release newer than v0.6.0 (was v0.5.0 until s60; an upgrade is the `UPGRADING.md` walk under Part 1's *Upgrade contract* (placed 2026-08-27, s29).

## Session log

Session log → `allostatik/log/`, one file per entry (moved out of this file s31; one file per entry since s59).

## Cross-references

- `project-instructions.md` — identity, purpose, mode, and domain context (Layer 2).
- `workflow.md` — the session routines (open, drift-check, close, capture, handoff).
- `log/` — the session log, one file per entry; the close writes one per session and the next open reads the newest.
- `decisions/` — locked choices, with the reasoning behind them, one file each.
- `observations/` — recurring process patterns, one file each; what happens to an entry later is a file in `changes/`.
- `vision.md` — the project's longer-arc direction.
- `knowledge/` — project-scope reference material (Layer 3).
- `docs/refs/` (repo) — the project's committed reference corpus, indexed by its README.
- Archived: `docs/PLAN.md` — the pre-Allostatik living document; historical detail beyond what the files above carry.
