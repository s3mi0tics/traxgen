# s59-t65 — the two-marble boards played: what they showed (reading and a note, no checker change)

**Status:** open

## Open (written before the work)

- **Goal:** Read the night's plays of s59-t59's 12 two-marble boards (night record 20261220-031251, 24 plays, all loaded) against the outcomes that plan declared, look at the frames wherever the judge says cannot tell or the two runs differ, and write what the boards showed into the note: which of the three predicted behaviours (held, passed, backward) the app showed on each board, what that says about the 750 undecided courses, and what is still unknown.
- **Scope:** `allostatik/knowledge/docs/s59-second-marble.md`
- **Budget:** one agent, no live run, no uploads; about 90 minutes
- **Done check:**
  1. *Step:* read round_01_judge.txt, round_02_judge.txt and each board's frames; add a section "What the boards showed (played 2026-12-20)" to the note
  2. *True after:* the note has a table of all 12 boards (code, what was declared, what each of the 2 runs read, by eye where the judge could not tell); it says per group whether the app did what the state search predicted; it says how many of the 750 courses the result speaks to and which way; every claim is labelled measured, inferred or guess
  3. *Miss cases:* a cannot-tell reading counted as a result; a board judged from the burst alone; a claim about all 750 resting on boards of one hand (left or right switch) or one goal kind; the two runs of a board reported as agreeing without both being read; a rule proposed and written as if decided
  4. *Reads:* screenshots/night/20261220-031251/night.json and round_0*_judge.txt and round_0*_probe.json; the boards' frames under screenshots/; scripts/probe_second_marble.py for what each board is; the plan scripts/night_plans/s59-second-marble.json for the declared outcomes
  5. *Check:* the table's rows are 12 and its runs 24, each naming the judge line it came from; every by-eye reading names its frame file; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run: the plays happened on 2026-12-20 under the outcomes declared in scripts/night_plans/s59-second-marble.json
