# traxgen: the two Claude accounts on this Mac

**Read this before you change or check a settings file or a login, before you look for or copy memory notes or conversation records, before you export a key or token for Claude or run it headless, and when someone asks which account a terminal is on.**

Moved word for word from `allostatik/knowledge/environment.md` in s61's load cut (the fifth build, 2026-12-30). It is not loaded at the start. New entries of this kind go here. The note's last bullet, on usage limits, stays in `environment.md`. One bullet was cut, not moved: a flag for `night_tokens`. Run from a `claude-max` session, the script finds the Max folder by itself (s59). From a plain terminal it reads the old account's folder unless `--project-dir` names the other.

The bullet *Open at s58's close* was settled on 2026-12-30 (Colby, s61): the Max folder is signed in to the Max account, and pstack is loaded there. It stays for the `/login` fix it names.

Like `environment.md`, only the session close writes this page.

## From `environment.md`

- **Two Claude accounts on this Mac, one per terminal (s58).** traxgen moves to a second account (Claude Max) from s59.
  - `claude-max` is an alias in `~/.zshrc`, `CLAUDE_CONFIG_DIR=$HOME/.claude-max claude`; plain `claude` stays on the old account (Ultra). Each settings folder keeps its own login, conversation records, prompt history and plugins; `/status` shows which account a terminal is on.
  - In `~/.claude-max`, `settings.json` and `CLAUDE.md` are symlinks to `~/.claude`'s, so there is one copy, tracked in `~/.claude`'s git. `ls -l ~/.claude-max/settings.json` must still show `->`: a save that replaces the file would quietly turn the link into a copy. The old one-line settings file is kept as `settings.json.bak-s58`.
  - Claude's auto-memory notes for traxgen were copied to `~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/`, so the two copies drift from here. The old account's conversation records (traxgen back to 2026-11-24, about 500 MB) stay in `~/.claude/projects/`, kept by `cleanupPeriodDays` 36500, which the linked settings give the new account too.
  - An exported `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` would override both logins; neither is set (checked 2026-12-15).
  - **Open at s58's close:** the `claude-max` folder was still signed in with the old email, because `/login`'s browser page used the browser's own claude.ai account; the fix is `/login` with the link pasted into a private window. pstack's plugin install there was not confirmed.

## Added since the move

- **The Max account ends on 2027-01-13** (Colby, 2026-12-30, s61: he has it for one month). Before then the memory notes go back to the old account. The command is in `log/s61-outcomes.md`, under *Waiting on Colby*, and Colby runs it: a traxgen session does not write under `~/.claude/`.
