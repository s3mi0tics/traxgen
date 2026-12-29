# Session log

The project's whole story, one file per session entry, written once. The close writes one entry per session, and the next open reads the newest (`sh allostatik/scripts/check-entries.sh fresh`).

An entry is named by its session and its kind: `s12-outcomes.md` is session 12's account. Work done after a close is a reopen's account, `s12-tail.md`, and `s12-tail-2.md` for a second reopen, since an entry is never edited. The one exception is what may never be kept, which comes out (*Never kept*, in `allostatik/workflow.md`). Blocks retired from `plan.md` go here too, as `s12-retired.md`, and `s12-retired-2.md` for a second retirement in one session (`RETIRING.md` in the tool's repo). The newest session is the highest number among the `-outcomes` files, compared as numbers.

A log converted from an old `log.md` keeps each entry under its session's name (`CONVERTING.md` in the tool's repo).
