<!-- BEGIN allostatik-routine-files-shape v0.5.0 sha256:0444e1f00736 -->
# Session open step 4, states (a) to (c): the files shape

*Moved word for word from Part 1 of `allostatik/workflow.md`, so "this file" here means `workflow.md`, and a section named here that is not in this file is there. Read at the open, in step 4, when the project has no entry folders. Step 4's opening, state (d) and its check stay in that file.*

**(a) An index exists.** `allostatik/decisions-and-observations-index.md` is present. Read *it* rather than the two files, and look entries up on demand by the line addresses it carries. **Do not size the record in this state.** Generating an index never shrinks the record — the record is deliberately left whole — so a size check here would halt every open forever on a project that has already done the thing the halt asks for. What is checked instead is that the index still describes the record: it must carry exactly one line per entry, and an index built from an older record misdescribes what it indexes, with every lookup this session inheriting the error. Stale, or short by even one entry, **halts** — regenerate it before any work. (If the record has since shrunk back under budget and you would rather load it whole again, deleting the index is the entire reversal; nothing else was ever changed.)

**(b) No index, and the record is under budget.** Read both files. Nothing else happens. A project in the files shape lives here until it converts or its record outgrows the budget.

**(c) No index, and the record is over budget.** `wc -c allostatik/decisions.md allostatik/observations.md` totalling over **120,000 bytes halts the open** and offers the break-out: generate the index, and from the next session on it is what loads. The budget is 15% of a 200,000-token baseline window — about 30,000 tokens, roughly 120,000 characters. Bytes are the unit because they track tokens more closely than words do, and because a file size is readable on almost any surface. It covers the record **as a whole, not each file**: against a total, a lopsided pair cannot hide. Re-derive it when the baseline window moves, and never read it from whatever window the current session happens to have, or the gate silently un-fires on a larger model. The walkthrough — what the index is, what it does not touch, how to undo it — is `INDEXING.md` at the root of the tool's repo, fetched at the installed version when the gate fires rather than placed (*The record's two shapes*). Converting to the entries shape is the other way out (`CONVERTING.md`).

**A refusal is recorded, and it quiets the gate.** An adopter who declines gets a row written as the last row of the `decisions.md` table, in exactly this shape. From then on the open does not halt. It prints one line — the record's size against the budget, and the session the offer was declined in — and continues. It halts and offers again once the record passes the re-offer figure the row records, **60,000 bytes above the size at the decline** — half the budget:

```
| Record-index declined (<bytes> B, s<N>) | Record left loaded whole at <bytes> bytes; re-offer above <bytes + 60,000> B | <why> |
```

Check for that row *before* halting, and read its re-offer figure as the row states it — a row written by an earlier release may carry a different one. Without that row, a project that has said no is halted at every open — the most irritating failure this routine can produce, and the one most likely to get the whole gate deleted.

*If the surface cannot read a file size* — no shell and no file listing — the size check is **un-runnable, not passed**. Say so, carry it as a reconcile-before-work item, and read the record as in state (b); never treat an unmeasurable record as a passing one.
<!-- END allostatik-routine-files-shape -->
