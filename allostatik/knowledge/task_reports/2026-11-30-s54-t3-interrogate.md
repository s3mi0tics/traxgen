# s54-t3 — interrogate the generate-from-search diff

**Status:** DONE

**In one paragraph:** four adversaries on four models (Opus on design, Fable on epistemics, Sonnet on mutation, Haiku on edges) attacked the diff. A Sonnet verifier reran every one of the 15 reported findings. Two survived. First, a run of several courses is not all-or-nothing on disk: an unwritable k-th target leaves courses 1..k-1 behind and crashes with a traceback, which contradicts the code's own comment. Second, nothing pins the default `--max-pieces 3`. Everything else was a confirmation, a docstring nuance, or a misuse the intent never covered. s54-t4 fixes both survivors, plus the directory `--out` case and the untested `order_key` pad tie-break that came up in the drops.

## Open (written before the work)

- **Goal:** adversaries try to break `0e92692..473d5fd` (s54-t1 and t2), and only findings proven by a run survive (pstack `interrogate`, plus this project's panel lenses: epistemics, mutation, design).
- **Scope:** none. This task changes no file in this checkout. Adversaries work in their own worktrees, and fixes become a later task.
- **Budget:** one workflow: 4 adversaries and a verify pass per finding.
- **Done check:**
  1. *Step:* run interrogate over the diff and rerun every reported finding's command.
  2. *True after:* every finding either has a rerun showing a failure that breaks the intent, or is dropped with a reason.
  3. *Miss cases:* a finding kept without a rerun; an adversary whose worktree sat on `0e92692` (the remote default branch) and so reviewed the old code.
  4. *Reads:* the workflow journal; each adversary's reported `git rev-parse HEAD`; each verifier's rerun output.
  5. *Check:* every adversary reports HEAD `473d5fd`, and each kept finding carries a verifier's rerun output that shows the failure.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** workflow `wf_a3dfd60e-07d`: 19 agents, ~3.3M subagent tokens, 20 min. Each adversary checked out `473d5fd` in its own worktree.
- **What changed:** nothing in this checkout.
- **Evidence:** Opus, Fable and Sonnet reported HEAD `473d5fd`. Haiku reported a sentence instead of a hash, so its HEAD is unverified. All 7 of its findings were confirmations of passing behaviour, and the verifiers dropped them on rerun, so no Haiku finding depends on which code it read.
  - **Kept:**
    1. `--count 3` with `p-2.course` an existing directory: `p-1.course` written, then `IsADirectoryError` traceback. `--count 2` into a missing parent: `FileNotFoundError` traceback. Both contradict `__main__.py`'s "a run writes all or nothing". The N=1 traceback predates the diff.
    2. Mutating `DEFAULT_MAX_PIECES` passes the scoped suite (68/68).
  - **Dropped, with reasons:**
    - `--out <dir>` with N>1 writes `adir-1`, `adir-2` beside the directory. It's outside the stated intent, but t4 fixes it in the same check anyway.
    - The checker's verdict is printed but doesn't gate the write. The guarantee lives in `generate_routes`, which raises rather than return a non-VALID route.
    - `--max-pieces` has no ceiling, and cost grows about 4x per piece. Allowed by the spec.
    - The "cheap to list, dear to check" docstring: listing is about 91% of the default 2.2 s. A wording point; t4 rewords it.
    - The `order_key` pad tie-break (y before x) is unpinned: 68/68 pass when it is swapped. Correct today; t4 pins it via the default bytes.
    - Haiku's 7 confirmations.
- **Decisions made inside the task:** fix the dropped directory `--out` case and pin the order along with the two kept findings, since one check and one test cover all of them.
- **For the record:** `observations.md` candidate: on a single spec, the arena's three builds agreed on behaviour. The surviving bugs were in what all three shared from the spec: the write loop's atomicity, and constants with no test. A same-spec arena can't find a spec-level gap; an adversary can.
- **Friction:** Haiku answered the HEAD field with a sentence instead of a hash. Schema-forced fields still need a format check.
- **Next:** s54-t4, the fixes.
