#### s58

**What happened.** Claude Code on the Mac. Colby's "go crazy" night ran 2026-12-07 22:15 to 12-08 08:01 under D132: agents in worktrees under the task routine, and one live emulator job at a time under `scripts.night` (s58-t2). The coverage finish line, 95 placements, was met at 23:35 (s58-t19). Two self-stops fired as designed. D132's swap stop fired at 23:35 (5.9 GB). Colby then granted a one-night 10 GB exception, and the grader alarm stopped the night at 01:53 (s58-t33). s58-t63 traced the alarm to an unchecked screenshot catching a tutorial banner after the night's polling change; the fix waits on branch `s58-t63` for a live control render. The weekly usage limit stopped all work at about 02:30. s58-t65, t66 and t68 closed STOPPED on 2026-12-15. All 37 codes handed out end in the goal by eye: 20 in s58-t23 and 17 in s58-t67. **Token use** (D132's last open item), counted by `scripts.night_tokens` over 22:15 to 08:01: output 3.17M, cache write 16.84M and cache read 807.84M, over 3,151 messages. Weighted by price, each model at its own rate, the main session was 15.5% and the 56 other transcripts a median 1.86% each. On 2026-12-15 Colby moved traxgen to a second Claude account (Max; `environment.md`) and pushed main and the 12 review branches (`ef1a7ac..6d22222`). Allostatik was upgraded to v0.5.0 (`7d2808e`, with its two decision rows). That upgrade is why this entry carries the plan's last word above.

**Task reports**, in ledger order (`allostatik/knowledge/task_reports/`): t3, t5, t7, t11, t4, t8, t2, t10, t6, t14, t9, t1, t13, t15, t12 (STOPPED), t17, t22, t20, t18, t19, t25, t21, t27, t28, t23, t24, t26, t31, t32, t16, t36, t35, t34, t37, t38, t30, t41, t40, t29, t39, t43, t46, t45, t49, t47, t42, t44, t50, t48, t51, t52, t53, t54, t57, t55, t59, t60, t56, t33, t62, t64, t61, t63, t58, t67, t65 (STOPPED), t66 (STOPPED), t68 (STOPPED). That is 68 tasks: 64 DONE and 4 STOPPED. The reports for t16, t20, t42, t45, t48, t56, t58, t60 and t63 keep their close half on their unmerged branches. Their record items arrive when Colby merges them.

**Where the project stands.** This is kept short on purpose (#110); the order is `plan.md`'s, as of s58. Phase 2's generator, `deliver` and the night runner work end to end, and a night is the user story running unattended. Two things wait on Colby. The first is ten calls in `knowledge/docs/s58-decisions-for-colby.md`. The second is 19 unmerged branches: 12 from s58 and 7 from s54. Findings from the reports, by pointer:
- Run timing is read from the trail (s58-t18, t26, t52). The stop square ends about 4.5 s after the marble rests. A held-out run is predicted to about 0.38 s, and the floor is about 0.35 s.
- #39 is read as a rail-length rule, not a height rule (s58-t21, t43, t47). CELL is open between 12.075 and 12.647, and edge board `9JFXHJKODZ` would decide it; it is not played yet. The validator change is held.
- #31 is answered yes: a side-2 entry flips the lever (s58-t43). #46's height half is answered: a small level stands 1 higher (s58-t43). #12 is answered: only `Content-Type` is required (s58-t36). #44 is measured, and its options are in `knowledge/docs/hidden-goal-miss-proposal.md` (s58-t6).
- Race mode is app-only on Colby's palette (s58-t9). The first race search is `scripts.race_search` (s58-t44).
- A stacker tower is 14 small stackers (s58-t61). The proposal is `knowledge/docs/stacker-towers-in-the-checker.md`.
- The checker refuses every app-saved course: it reads the baseplate's -0.2 as raised (s58-t10). The fix is proposed, not applied.
- Earlier frames can verify a marble that only dropped into the CATCH, on the (-3,4)/(-3,5) layout (s58-t30). A fix awaits Colby's gate.
- D132's 5 GB swap line does not separate dead boots from good ones: p = 0.44 over 27 boots (s58-t24, `knowledge/docs/swap-rule-evidence.md`).
- The app draws a hidden marble as a dark see-through ball, and a hidden trail as a faint stripe (s58-t23).
- **Corrections to the record** (s58-t24):
  - s58-t1's round ended at 23:02, not about 23:30.
  - s58-t15's first load was refused (the build tutorial), not clean.
  - s52's "first launch 0 of 7" disagrees with s52-t20's five first-try loads, and no failed attempt from that window is on file.
  - The grader alarm was first put down to the polling regression (s58-t33); s58-t63 corrected it.
  - s58-t1's report was edited after its close.
  - The moved *Current state* above says "Every piece in the PRO Vertical Starter-Set now has a rule". It should say every tile: the set's 8 Bernoulli rails have none (s58-t35).

**Folded elsewhere, and what was left out.** Tools and gotchas went to `environment.md`, process candidates to `observations.md` (#103 to #110), and the one-night swap exception to `decisions.md`. Work in flight and the branch-merge notes (s58-t55) went to `plan.md`. Left out of the shared files are the proposals that wait for Colby's gate. They stay in their reports and on the decisions page:
- s58-t10's baseplate and pillar-top fixes;
- s58-t15's grader pin;
- the rules of s58-t17 and t29;
- the validator change of s58-t21 and t47;
- s58-t30's fix;
- s58-t61's options;
- s58-t2's reading of D132's dead boot (Colby's call whether it earns a row).

**Puzzles, s58's own:**
- t68's defects: `--rails` rounds place no rails, rounds replay earlier picks, and never-played codes are labelled rejected. *Worth chasing*: `plan.md` order step 3, before the next night.
- Does D132 keep a swap stop at all (s58-t24)? *Worth chasing*: Colby's call #1.
- Should earlier frames stop verifying when the drop piece is drawn inside the goal's circle (s58-t30)? *Worth chasing*: Colby's gate, before hidden-goal courses go out unattended.
- Are lanes worth a second routine that every session reads at its start? *A question for Colby*: s59's goal.
- On `5WJPCP7SHX` the burst came per goal, but on s46's ring board it came as one celebration (s58-t43). Why? *History.*
