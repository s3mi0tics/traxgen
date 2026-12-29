# Changes

Each change to an entry is its own small file, written once: an observation fired, held, was promoted or archived; a decision was amended. The index adds them up, so no entry is ever edited, but to take out what may never be kept.

A change file is `key: value` lines: `entry` (the entry's file name without `.md`), `what`, `date` and `sitting`, the session that wrote it. Its file name starts with its sitting, as every entry's does, so two sessions never pick the same name.

- `fired`, `held`, `applied`, `cited`, `named` and `broken` are events. The index counts each in sessions, not files: two files from one session count once, and a file that names no sitting counts as its own.
- `first-seen` dates an observation's beginning: the index counts an open observation's events from there.
- `archived`, `merged`, `promoted`, `revived` and `unused` are statuses. For each entry the latest dated status counts; two different statuses on one day are shown, not picked. A `merged` file names the surviving entry in `into`. An entry whose latest status is `archived` or `merged` has no line in the index, and the index's last line counts those left out.
- `amended`, `superseded`, `retired` and `corrected` say the entry is not safe to act on alone. The index flags the entry's own line with the latest of them and its sitting, as `[AMENDED s15]`. The change itself is in the file: `detail` says what an amendment changed, and `into` names the entry that replaces or corrects this one. Two such files on one date that differ are shown as a `CLASH`, not picked.
- `redacted` says that a password, a key or a private detail that the work does not need came out of the entry. Each word that held it became `[removed]`, and nothing else in the entry changed. `detail` says what kind of thing it was, never the thing. Here `entry` is the entry's path, as `allostatik/observations/s12-a-key.md`, since two folders can hold one name. Where the word stood in the entry's line in the index, the check asks for one line more, `approved`. It prints that line, for the user's name and their own words.

A rule from a personal layer outside this project can have change files too: its `entry` is `L1-` and the rule's name.
