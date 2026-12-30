# s61-t5 — a command that prints the handoff's exact forms

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** One command prints the handoff's file name, its title, the commit it names, the close's last lines and the session's `/rename` line, and prints the handoff's forms only once the push has gone through. This is place 3 of the load-cut playbook ("run"), candidate R3 in `knowledge/docs/s61-load-cut/places-1-3.md`, with a place 2 ("fire") part: the command says no before the push.
- **Scope:** `scripts/handoff_forms.py`, `tests/test_handoff_forms.py`, and `allostatik/knowledge/docs/s61-load-cut/` for the gaps list. No instruction text changes: the handoff conventions this could shorten are shown to Colby first, and land only at the close.
- **Budget:** 40 minutes. No render, no agents.
- **Done check:**
  1. *Step:* build the script and its tests.
  2. *True after:* `uv run python -m scripts.handoff_forms --name "<description>"` reads the session number from the ledger and the date from the clock. When HEAD and `origin/main` are the same commit it prints the file name, the title, that commit, and the three last lines, and exits 0. When they differ it prints `NOT PUSHED` with both commits and the count ahead, prints no handoff form, and exits 1. Either way it prints the `/rename` line when a name is given. It exits 2 when it could not read the ledger or git.
  3. *Miss cases:* (a) it prints the forms while commits are still unpushed, which is the s40 and s41 mistake; (b) it takes the session number from an older `OPENED` line, or from a task line; (c) a form differs from the convention's words by a character (the dash or the arrow in the title, the full stop after the file name in the kickoff line, the wording of the last line); (d) the tests pass on handed-in values while the real git calls are wrong, as the s52 commit command was; (e) a ledger with no `OPENED` line, or a repo with no `origin/main`, reads as pushed.
  4. *Reads:* `tests/test_handoff_forms.py`, run by `uv run pytest tests/test_handoff_forms.py`, which builds a throwaway git repo and so runs the real git calls; `uv run ruff check` on both files; the command run in this repo now, where main is ahead of `origin/main`; the command run in the worktree `traxgen-s61-k7`, which sits on `origin/main`'s commit.
  5. *Check:* the tests cover (a), (b), (c) and (e) by name and pass, on a real throwaway repo, which covers (d); this repo prints `NOT PUSHED` with the same two hashes and count that `git status -sb` and `git rev-parse` give, exit 1; the worktree prints the forms with its own commit, exit 0.
- **Outcomes declared before any live run:** none, because there is no render. Both runs of the command only read: the ledger, the clock and git.

## Close

_written at close_
