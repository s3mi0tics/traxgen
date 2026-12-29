# e4f7cc1f (situation: cowork)

Nothing git-related runs from the bridge VM, and the suite doesn't run there either.

**1. Uncommitted changes: you run this on your Mac.**
D058 forbids every `git` command from the bridge VM, reads included, because `git status` alone can strand `.git/index.lock`. Paste this and send me the output (it copies itself to the clipboard):

```bash
{ cd /Users/colbykauk/Claude/Projects/traxgen && git status -sb && git rev-parse --short HEAD ; } 2>&1 | tee >(pbcopy)
```

Any file lines under the branch line mean uncommitted changes, and `ahead` on the branch line means unpushed commits. The only thing I run on the bridge is a file listing to confirm the mount: `ls "$HOME/mnt/traxgen/allostatik"`.

**2. Test suite: I run it in the cloud clone.**
The bridge VM caps each call at 45 seconds and the suite takes about 110, and `uv run` in the mount would try to rebuild your Mac's `.venv`. In the cloud clone I use full paths and never `cd` into it or use the `Read` tool there, since either one loads about 150KB of instruction files:

```bash
git -C <clone> fetch origin
git -C <clone> merge --ff-only origin/main
git -C <clone> rev-parse --short HEAD
uv --directory <clone> sync
uv --directory <clone> run pytest -q > /tmp/suite.txt 2>&1; echo $?
```

I check that the clone's hash matches the one from your step 1 output, then read the exit code and the end of `/tmp/suite.txt`. The output goes to a file so the exit code is pytest's, not a pipe's.

**3. If step 1 shows your Mac is dirty or ahead of origin, the cloud run does not cover it.**
The clone only has what is pushed. In that case the run that counts is on your Mac:

```bash
{ cd /Users/colbykauk/Claude/Projects/traxgen && uv run pytest -q ; } 2>&1 | tee >(pbcopy)
```

I would report the cloud result as "origin at `<hash>` passes or fails" and not as a statement about your working tree.
