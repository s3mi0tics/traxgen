# traxgen: the two Claude accounts on this Mac

**Read this before you change or check a settings file or a login, before you look for or copy memory notes or conversation records, and when someone asks which account a terminal is on.**

Moved word for word from `allostatik/knowledge/environment.md` in s61's load cut (the fifth build, 2026-12-30). It is not loaded at the start. New entries of this kind go here. The note's last bullet, on usage limits, stays in `environment.md`.

Like `environment.md`, only the session close writes this page.

## From `environment.md`

- **Two Claude accounts on this Mac, one per terminal (s58).** traxgen moves to a second account (Claude Max) from s59.
  - `claude-max` is an alias in `~/.zshrc`, `CLAUDE_CONFIG_DIR=$HOME/.claude-max claude`; plain `claude` stays on the old account (Ultra). Each settings folder keeps its own login, conversation records, prompt history and plugins; `/status` shows which account a terminal is on.
  - In `~/.claude-max`, `settings.json` and `CLAUDE.md` are symlinks to `~/.claude`'s, so there is one copy, tracked in `~/.claude`'s git. `ls -l ~/.claude-max/settings.json` must still show `->`: a save that replaces the file would quietly turn the link into a copy. The old one-line settings file is kept as `settings.json.bak-s58`.
  - Claude's auto-memory notes for traxgen were copied to `~/.claude-max/projects/-Users-colbykauk-Claude-Projects-traxgen/memory/`, so the two copies drift from here. The old account's conversation records (traxgen back to 2026-11-24, about 500 MB) stay in `~/.claude/projects/`, kept by `cleanupPeriodDays` 36500, which the linked settings give the new account too.
  - An exported `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` would override both logins; neither is set (checked 2026-12-15).
