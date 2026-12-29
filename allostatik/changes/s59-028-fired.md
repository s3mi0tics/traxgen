entry: 028-a-canonical-environment-note
what: fired
date: 2026-12-22
sitting: s59
detail: `environment.md` says agent worktrees refuse compound shell commands and heredocs. In s59 they ran: s59-t33, t37, t44, t58, t59, t60 and t65 each report it. `cd ... &&` chains were refused for s59-t7 and not tried by s59-t58.
