# Colby's calls, s59 (2026-12-16 to 17)

The ten calls from `s58-decisions-for-colby.md`, asked one at a time on 2026-12-16 and 17. Each line gives his words, verbatim, for the *Who* cell of the decision row the s59 close writes. The tasks that carry each call out are named in the s59 ledger.

| # | Call | Answer | Who cell | What it sets in motion |
|---|---|---|---|---|
| 1 | The swap stop (D132) | Dropped. After three dead boots in a row, check swap every 5 minutes for 1 hour, then stop if it is still too high. | Colby: "if there are three dead boots in a row check the swap every 5 min for 1 hour and then stop if it is too hight" | `night.py`: `--swap-limit-gb` goes. Decided inside his rule (AI alone, inside the s59 plan): "too high" means over 10 GB, the figure of his one-night exception; each check logs swap and free memory; swap under the line resumes the night and resets the dead-boot count; a dead boot is never a grader alarm, or his rule could never fire. |
| 2 | Planted level miss in every boot (`s58-t20`) | Yes, with `grader_alarm` reading `planted_level_miss`. | Colby approved the AI's pick: "sure" | Merge `s58-t20` with the three-line fix and its test. |
| 3 | Earlier frames stop verifying a vanishing marble (`s58-t45`) | Yes, and a course whose goal the camera cannot see goes into its own bucket. | Colby: "a course where the goal cannot be seen gets put into a bucket. it can only be verified by rules, as long as it follows all the other rules that the other verified courses follow then it can be verified but we will save the verification for that one once we have determined all the rules." | Merge `s58-t45`. Hidden-goal courses are labelled unverified valid with a *goal hidden* mark, so the later verification by rules finds them in one step. |
| 4 | Coverage counts unverified-valid placements (#47) | Yes, marked `~`. | Colby approved the AI's pick: "yes" | No code change; `night_coverage` already does it. |
| 5 | A seen miss under a level (#44) | Option 3: a "miss" where the goal sits under a level is "cannot tell", and the course goes into the goal-hidden bucket. The AI's pick moved from option 2 to option 3 after his answer to call 3. | Colby approved the AI's pick: "it is also possible that we can verify those courses by moving the course where we can see it later but lets just keep them in their bucket for now" | `trail.py`. Idea for later: verify a hidden-goal course by moving it to where the camera sees the goal. |
| 6 | The checker reads app-saved courses (`s58-t16`) | Split: the app-saved baseplate at -0.2 reads as ground now; the CURVE-on-a-pillar-top rule waits for one render of it. | Colby approved the AI's pick: "sounds good" (after "I think so but I dont know how to answer this one") | Merge the baseplate half with the `STANDARD_SQUARE` import fix; build and play a CURVE-on-a-pillar board. |
| 7 | THREEWAY rails, SPIRAL 6 above its CATCH (`s58-t42`, `t42-followups`) | Yes, with each board replayed once so each rule is seen twice. | Colby approved the AI's pick: "yes" | Merge after call 6; replay both boards on the s59 night; D124 and D125 gain a line. |
| 8 | Two marbles at a switch (`s58-t48`) | Option 1, narrow D104's guard to a switch a second marble can reach, and the courses it lets back in go into their own bucket. | Colby approved the AI's pick: "option 1 and put them in a bucket" | One task; a *switch, one marble* mark; the state search stays on its branch. |
| 9 | Race mode on the table or app only | Neither yet. Finish the rules for ordinary courses first, then derive the race modes, table races from the set included. | Colby overruled the AI (AI's pick: app only, then race boards from the set tonight): "there are other types of goals including one that has three entries." / "lets figure out the non race mode everything first and then we can derive the race modes." | Nothing tonight. s58-t9's "a race needs three launch pads" missed D106 (one pad releases one marble per exit) and the set's other goals. |
| 10 | Small level against `transparent_levels` (#46) | Keep D131. | Colby approved the AI's pick: "agree" | None. |

## Morning answers (2026-12-17 to 18)

The twelve items waiting in `Claude outputs/traxgen-s59-morning-report-2026-12-17.md`, asked one at a time.

| # | Item | Answer | Who cell | What it sets in motion |
|---|---|---|---|---|
| 1 | Free memory before the control render and the night | Done: the Mac restarted, swap 0 GB, 44% free at 11:57 on 2026-12-18. | Colby: "ok I think I cleared up a ton of memory and I want you to work with out me for a while." | The control render for `s58-t63`, then the night. |
| 2 | Push main | Pushed by Colby, `c363da4..a3886cc`. | Colby: "push now" | None. |
| 3 | The second-wait guard on the swap rule (s59-t11) | Keep it. | Colby approved the AI's pick: "for question 3 keep it." | None; it is on main. |
