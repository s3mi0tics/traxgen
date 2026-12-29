<!-- BEGIN allostatik-routine-about v0.6.0 sha256:4ade1e11ec7c -->
# About the routines

*Moved word for word from Part 1 of `allostatik/workflow.md`, so "this file" here means `workflow.md`, and a section named here that is not in this file is there. Read before you change, skip or turn off anything in Part 1, or when the user asks why the routines are shaped as they are or how their firing is guarded.*

**This assumes local storage** — a repo or folder Claude can read and write (Claude Code, Cursor, or Claude Desktop with file access). A web / no-files "lite" path is a future addition, not covered here.

It comes in two parts:

- **Part 1 — Session routines.** The universal routines: session-open, drift-check, session-close, observation/decision capture, and handoff generation. They're the same shape in every project and ship as a working default.
- **Part 2 — This project's specifics.** The pieces those routines need from *this* project: which surfaces to drift-check, which files are canonical, any close steps unique here, handoff conventions, working notes. These are yours to fill in.

**Editing this file.** The Part 2 sections are yours — fill them in freely; that's the point of the file. The Part 1 routines are a different matter: they're the shared universal shape. To turn a routine *off*, log a skip row in `decisions.md` (a recorded decision, not a silent deletion). To supply project specifics a routine needs, use Part 2. Only edit a routine *body* when you genuinely need different universal behavior — and know that doing so forks your copy from the template's upstream version. Part 1 is a **stamped region** — the `BEGIN allostatik-part1` / `END allostatik-part1` marker lines around it carry the upstream version and a body hash — and the upgrade routine (`UPGRADING.md` in the tool's repo, run under the *Upgrade contract*) classifies an edited body as *customized* and walks a reconciliation instead of replacing it. If you ask Claude to change a Part 1 routine body, it will surface that tradeoff and confirm before editing.

**How these routines are written.** Each step says what is true, what it is for, and what done looks like, and trusts you with the how. It does not list the cases its reason already covers, because every listed case is text you re-read at every open, and a case closed by adding a sentence is a cost that never shows up again. Where a verdict must not be yours — whether a tree is clean, whether a region is as shipped — the step runs a script or reads a record, and your output shows what it said.

**Three layers of catching.** These checks protect the system at three levels, so a miss at one level gets caught at another:

1. **Per-routine** — each routine's own check fails loud in the moment (halt → surface → ask).
2. **Per-session** — the close's first step looks for this session's open, and the next open looks for the close.
3. **Across sessions** — the session-open drift-check catches anything the previous close missed.

The principles these routines put into practice — checkpoints, side notes, single- and double-loop correction — live in your global preferences (Layer 1). This file operationalizes them; it doesn't restate them.

## Enforcement — how routine firing is guarded

Instruction files are delivery, not enforcement: nothing in a markdown file can *make* a session run a routine. The floor here is **detection within one session** — the session ledger and the open's contract line make a skipped routine loud before its cost compounds — with the human as the last gate: two ten-second checks. Does the first reply show the open's output? Does the close show the routines followed, a session name, and a confirmed save/commit?

Some AI tools add optional *hard* enforcement through hooks, which can refuse a move before it happens; look up whether yours does. In Claude Code, a `SessionStart` hook can inject the open instruction deterministically, and a `PreToolUse` hook can refuse `Edit`/`Write` until `allostatik/session-ledger.md` holds this session's `OPENED` line (refuse-before-execution, deliberately not context-sensitive). With lanes on: the `PreToolUse` hook waits for the sitting's claim in its lane file, in place of the `OPENED` line. The ledger plus the contract line are the portable floor everywhere.
<!-- END allostatik-routine-about -->
