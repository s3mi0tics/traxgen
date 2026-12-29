#!/bin/sh
# BEGIN allostatik-state-check v0.6.0 sha256:6d4cfee31a2d
# state-check.sh — ask git whether every repository this project lists is as a session
# should find it. Part 1's open (Start clean) and close (commit, push, confirm) run it, and
# so does the upgrade routine before it writes anything. It reads; it never writes.
#
#   sh allostatik/scripts/state-check.sh          the project holding this file
#   sh path/to/state-check.sh path/to/project      any project root
#   ALLOSTATIK_PATH_MAP='~/Projects=/mnt' sh ...   rewrite a leading path prefix, for a
#                                                  surface that mounts the folders elsewhere
#
# One line per repository — OK, DIRTY (what is off) or BLOCKED (what could not be read) —
# then exit 0 if every line is OK, 1 if any is DIRTY, else 2 if any is BLOCKED.
#
# Which repositories: the rows of "## Repositories" in allostatik/workflow.md (Part 2),
# each a path and a storage value, `remote <name>` or `local-only`. The project's own
# repository is always checked, listed or not; with no section at all it is checked as
# `remote origin`.
#
# Why these reads and not `git status` alone. Two fresh readers broke the plain reads
# thirteen ways (allostatik-dev s127). Three rules closed every break; the reads below
# are those rules applied:
#   1. A read answers by its output and exit status, never by the words of an error
#      message. Exit 0 is an answer, and so is 1 to a yes-or-no question. Any other means git
#      could not run the read here, and that read is BLOCKED — never dirty, never clean. No
#      read goes straight into a pipe, whose exit is its last command's: a git that died there
#      read as a git with nothing to say (s188).
#   2. Clean is git's own definition, read with git's hiding switched off: untracked
#      files shown, submodule changes shown, every linked worktree counted, a stash ref
#      found even without a reflog, a merge, rebase, cherry-pick, revert or bisect left
#      half done found by the files git keeps while one is.
#   3. What git was told not to see is printed, never judged: paths under
#      assume-unchanged or skip-worktree, and settings that let git trust a cache over
#      the file.
# Lanes are read only in a repository that has them: one holding allostatik/scripts/lanes.sh,
# asked of each repository read, not of the project that runs the check (s172).
# There a lane in flight is not dirt (s162). A worktree, or a branch not
# on the remote, reads as a lane's own work when a live claim stands behind it: a lane/NAME
# branch whose lane file's last claimed, ended or released line is "claimed", or a
# task/ID or worktree-ID branch whose task file's header reads "state: claimed" or
# "state: review". Each is printed, never judged.
# The main worktree, which git lists first, is the one expected; every other worktree needs a
# claim behind it. Anything else with no claim behind it is judged as before. Every worktree is
# read for uncommitted paths and half-done operations, from whichever folder runs the check, and a
# lane's claim is read from whichever copy, this one or the remote's last fetched, git's history
# says is newer; copies that have split apart are DIRTY, naming both (s164).
# A held lane's own folder is the exception: what it has not committed, and a merge it is
# part way through, are that session's work in flight, printed, never judged (s166).
# A repository without lanes.sh has no lane to read. No claim is looked for there and no branch
# is excused: more than one worktree is DIRTY, counted as "N non-bare worktree(s), expected 1",
# and so is every branch not on the remote, whatever its name. Every worktree is still read for
# uncommitted paths and half-done operations.
# The remote is asked itself — `ls-remote` at every URL a push would reach — so a stale
# `origin/*` cannot pass, and every local branch must be there as the same object.
# A branch that is only behind is named as behind: with the remote's commit already fetched,
# it holds nothing the remote lacks. It is DIRTY when the checking folder is on it, since a
# pull is owed, and printed, never judged, when it is unused here (s164). A tag is never
# behind: one that differs from the remote's has moved, and is DIRTY. One the remote does not have
# is printed, never judged, since pushing a tag can publish a release and waits for the user (0.6.0).
# The repositories are read at the same time, and their lines come in the table's order: most of
# the wait is for the remotes, and one after another it was half of a clean start (s188). Run from
# a terminal, where git may stop to ask for a passphrase, they are read one at a time as before.

set -u
export GIT_OPTIONAL_LOCKS=0 GIT_TERMINAL_PROMPT=0
echo() { printf '%s\n' "$*"; }   # sh's own turns a \n in a file's text into a new line, which would read as this script's
# A bare repository can be committed as plain files, its config among them, and git runs what a config names.
# So git is told to read none it was not pointed at (2.38 and newer), and no_bare, below, refuses a row that is one.
git() { command git -c safe.bareRepository=explicit "$@"; }

case ${1:-} in
  -h|--help) sed -n '3,/^$/p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
if [ $# -gt 1 ]; then echo "usage: state-check.sh [project-root]" >&2; exit 2; fi

here=$(CDPATH='' cd -- "$(dirname "$0")" && pwd) || exit 2
root=$(CDPATH='' cd -- "${1:-$here/../..}" 2>/dev/null && pwd) || { echo "state-check: no such directory: ${1:-$here/../..}" >&2; exit 2; }
rootp=$(cd "$root" && pwd -P)
wf=$root/allostatik/workflow.md

tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT; trap 'exit 2' INT TERM HUP

# One byte that is no text where this runs, an é from an old editor in a UTF-8 shell say, stops macOS's awk, sed and
# cut partway, and half a reading passed for a whole one: with one above the table, no other repository was read (s188).
# So they read by bytes. What they look for is ASCII, and is the same read so.
awk() { LC_ALL=C command awk "$@"; }
sed() { LC_ALL=C command sed "$@"; }
grep() { LC_ALL=C command grep "$@"; }
tr() { LC_ALL=C command tr "$@"; }
cut() { LC_ALL=C command cut "$@"; }

# ---- the rows of "## Repositories": one line per row — the path as stated, a bar, the storage value
rows() {   # as this shell's locale reads them, since a bar can be half of a letter in some
  command awk -F'|' '
    /^## Repositories/ { s = 1; next }
    /^## / { s = 0 }
    s && /^\|/ && NF >= 3 {
      p = $2; st = $3
      gsub(/^[ \t`]+|[ \t`]+$/, "", p); gsub(/^[ \t`]+|[ \t`]+$/, "", st)
      if (p == "" || p == "Repository" || p ~ /^-+$/) next
      print p "|" st
    }' "$wf"
}
if [ ! -f "$wf" ]; then : > "$tmp/rows"
else
  rows > "$tmp/rows" 2>/dev/null || ( LC_ALL=C; export LC_ALL; rows ) > "$tmp/rows" ||   # by bytes only where that stopped
    { printf '%-7s %s\n' BLOCKED "allostatik/workflow.md: could not read its table of repositories, so none was checked"; exit 2; }
fi

map_from=''; map_to=''
if [ -n "${ALLOSTATIK_PATH_MAP:-}" ]; then
  map_from=${ALLOSTATIK_PATH_MAP%%=*}; map_to=${ALLOSTATIK_PATH_MAP#*=}
  case $map_from in "~"|"~/"*) map_from=$HOME${map_from#"~"} ;; esac
fi

# ---- resolve each row to a directory: directory, bar, storage value, bar, path as stated
seen_root=0
: > "$tmp/plan"
while IFS='|' read -r stated storage; do
  dir=$stated
  case $dir in
    "~"|"~/"*) dir=$HOME${dir#"~"} ;;
    /*) ;;
    ./*|../*) dir=$root/$dir ;;
    *) dir=$root ;;                      # a cell that is not a path names this project
  esac
  if [ -n "$map_from" ]; then
    case $dir in "$map_from"|"$map_from"/*) dir=$map_to${dir#"$map_from"} ;; esac
  fi
  [ "$(cd "$dir" 2>/dev/null && pwd -P)" = "$rootp" ] && seen_root=1
  printf '%s|%s|%s\n' "$dir" "$storage" "$stated" >> "$tmp/plan"
done < "$tmp/rows"
if [ $seen_root -eq 0 ]; then
  { printf '%s|%s|%s\n' "$root" "remote origin" "$root"; cat "$tmp/plan"; } > "$tmp/plan2"
  mv "$tmp/plan2" "$tmp/plan"
fi

# ---- one repository
g() {  # git in $repo: stdout to $tmp/out, first stderr line to $err, status to $rc
  git -C "$repo" "$@" >"$tmp/out" 2>"$tmp/err" </dev/null; rc=$?
  err=$(head -n 1 "$tmp/err" | no_secret)
}
no_secret() { sed 's#://[^/ ]*@#://#g'; }   # a URL as printed: without the user name or token it may carry
no_bare() {  # the folder, or one above it, is a repository with no .git of its own: git's own test, met before git runs there
  up=$(cd "$repo" 2>/dev/null && pwd -P) || return 0
  while [ ! -e "$up/.git" ]; do
    if [ -f "$up/HEAD" ] || [ -L "$up/HEAD" ]; then
      { [ -e "$up/objects" ] && [ -e "$up/refs" ]; } || [ -e "$up/commondir" ] && return 1
    fi
    [ "$(dirname "$up")" != "$up" ] || return 0
    up=$(dirname "$up")
  done
}
run() {  # run LABEL GIT-ARGS... — 0 if git ran the read (rule 1), 1 if BLOCKED
  label=$1; shift
  g "$@"
  [ "$rc" -eq 0 ] || { blocked_add "$label: exit $rc${err:+ ($err)}"; return 1; }
}
ask() {  # ask LABEL GIT-ARGS... — as run, of a question whose no is exit 1: $rc is the answer
  label=$1; shift
  g "$@"
  [ "$rc" -le 1 ] || { blocked_add "$label: exit $rc${err:+ ($err)}"; return 1; }
}
blocked_add() { blocked="${blocked:+$blocked; }$1"; }
dirty_add() { dirty="${dirty:+$dirty; }$1"; }
note_add() { notes="${notes:+$notes; }$1"; }
commas() { tr '\n' ',' | sed 's/,$//; s/,/, /g'; }
file_at() {  # file_at REF PATH — the file as REF holds it, nothing where REF has none; fails where git could not say
  git -C "$repo" rev-parse -q --verify "$1:$2" >/dev/null 2>&1; fa=$?
  [ $fa -ne 1 ] || return 0
  [ $fa -eq 0 ] && git -C "$repo" show "$1:$2" 2>/dev/null
}
holds() {    # holds REF REF — 0 where the first is in the second's history, 1 where it is not; else git could not say
  git -C "$repo" merge-base --is-ancestor "$1" "$2" 2>/dev/null
}
claimed() {  # claimed REF — names the lane when a live claim stands behind the branch, else fails;
             # exit 2, naming both sides, when the remote's copy and this one have split apart;
             # exit 3 when git could not say. A repository without lanes holds no claim, whatever a branch is named (s172)
  [ "$lanes" -eq 1 ] || return 1
  case $1 in
    refs/heads/lane/*)
      cn=${1#refs/heads/lane/}; cr=$1; rr=refs/remotes/${name:-origin}/lane/$cn
      git -C "$repo" rev-parse -q --verify "$rr" >/dev/null 2>&1; there=$?
      [ $there -le 1 ] || return 3
      if [ $there -eq 0 ]; then
        holds "$1" "$rr"; up=$?; [ $up -le 1 ] || return 3
        if [ $up -eq 0 ]; then cr=$rr
        else
          holds "$rr" "$1"; down=$?; [ $down -le 1 ] || return 3
          if [ $down -eq 1 ]; then
            ct=$(file_at "$rr" "allostatik/lanes/$cn.md") && more=$(git -C "$repo" rev-list --count "$1" --not "$rr" 2>/dev/null) || return 3
            rs=$(printf '%s\n' "$ct" | grep -E '^(claimed|ended|released) ' | tail -n 1)
            echo "lane/$cn has split from ${rr#refs/remotes/}, whose lane file last reads \"$rs\", and holds $more commit(s) not there"
            return 2
          fi
        fi
      fi
      ct=$(file_at "$cr" "allostatik/lanes/$cn.md") || return 3
      cs=$(printf '%s\n' "$ct" | grep -E '^(claimed|ended|released) ' | tail -n 1)
      case $cs in "claimed "*) echo "lane $cn, held by $(echo "$cs" | cut -d' ' -f2)"; return 0 ;; esac ;;
    refs/heads/task/*|refs/heads/worktree-*)
      cn=${1#refs/heads/}; cn=${cn#task/}; cn=${cn#worktree-}
      # the header's state alone, claimed or in review: a finished worker's folder waits for its merge (s165)
      ct=$(file_at "$1" "allostatik/tasks/$cn.md") || return 3
      cs=$(printf '%s\n' "$ct" | awk 'NR == 1 && $0 == "---" { h = 1; next } h && $0 == "---" { exit } h' | sed -n 's/^state: //p')
      case $cs in claimed|review) echo "task $cn, $cs"; return 0 ;; esac ;;
  esac
  return 1
}

plain() { case $1 in *[!A-Za-z0-9._/-]*) return 1 ;; esac; }   # a name that is safe in a command shown: git allows ; and $ in one

# held_nothing REF — every commit on REF is already on a branch of the remote, as last fetched; exit 3 when git could not say
held_nothing() {
  on=$(git -C "$repo" for-each-ref --contains "$1" --format=x "refs/remotes/${name:-origin}" 2>/dev/null) || return 3
  [ -n "$on" ]
}
# A session the surface started on a branch of its own (claude -w, the desktop app) is not yet in a
# lane, and claims one at its open's step 7, after this check: so the branch the checking folder is
# on, other than the main branch and a lane's, a task's or a worker's, is excused while it holds
# nothing of its own (s164). A lane's or task's branch merged in full is finished.
excused() {  # excused REF — prints why REF is not dirt, else fails, with 3 when git could not say; without lanes nothing is excused (s172)
  [ "$lanes" -eq 1 ] || return 1
  case $1 in
    refs/heads/lane/*|refs/heads/task/*|refs/heads/worktree-*)
      held_nothing "$1"; hn=$?; [ $hn -ne 3 ] || return 3
      [ $hn -ne 0 ] || { b=${1#refs/heads/}; echo "$b holds nothing not on ${name:-origin} already: delete it$(plain "$b" && echo " with git branch -d $b")"; return 0; } ;;
  esac
  [ "$1" = "${cur_ref:-}" ] || return 1
  case $1 in refs/heads/main|refs/heads/master) return 1 ;; esac
  held_nothing "$1"; hn=$?; [ $hn -eq 0 ] || return $hn
  echo "on ${1#refs/heads/}, a session not yet in a lane: it claims one at its open"
}

check_repo() {
  dirty=''; blocked=''; notes=''; name=''
  if ! no_bare; then verdict=BLOCKED; detail="could not read: a repository with no .git folder of its own, whose config could run a command here, so git was not run in it"; return; fi
  lanes=0; [ -f "$repo/allostatik/scripts/lanes.sh" ] && lanes=1   # lanes are on where lanes.sh is (Part 1; s172)
  if ! run remote remote; then verdict=BLOCKED; detail="could not read: $blocked"; return; fi
  remotes=$(cat "$tmp/out")
  g symbolic-ref -q HEAD; head_rc=$rc; head_err=$err; cur_ref=$(cat "$tmp/out")   # read once: judged below, and asked which branch is the folder's own
  listed=$(printf '%s' "$remotes" | tr '\n' ' ')

  # storage, read against git
  case $storage in
    "remote "*)
      name=${storage#remote }
      if ! printf '%s\n' "$remotes" | grep -qx -- "$name"; then
        dirty_add "declared \`remote $name\` but git remote lists ${listed:-nothing}"; name=''
      fi ;;
    local-only)
      if [ -n "$remotes" ]; then dirty_add "declared \`local-only\` but git remote lists $listed"; else note_add "local-only"; fi ;;
    *) dirty_add "storage value '$storage' is neither \`remote <name>\` nor \`local-only\`" ;;
  esac

  # clean, with hiding switched off (rule 2); what git was told not to see, printed (rule 3)
  if run status status --porcelain --untracked-files=normal --ignore-submodules=none; then
    [ -s "$tmp/out" ] && dirty_add "$(grep -c '' "$tmp/out") uncommitted path(s)"
  fi
  if run ls-files ls-files -v :/; then
    hidden=$(grep -v '^H' "$tmp/out" | cut -c3-)
    if [ -n "$hidden" ]; then
      n=$(printf '%s\n' "$hidden" | grep -c '')
      first=$(printf '%s\n' "$hidden" | head -n 5 | commas)
      [ "$n" -gt 5 ] && first="$first ..."
      note_add "$n path(s) under hide bits: $first"
    fi
  fi
  if ask config config --get-regexp '^core\.(trustctime|checkstat|fsmonitor)$'; then
    [ -s "$tmp/out" ] && note_add "stat-trust settings: $(tr '\n' ';' < "$tmp/out" | sed 's/;$//; s/;/; /g')"
  fi
  if run git-dir rev-parse --git-dir; then
    gd=$(cat "$tmp/out"); case $gd in /*) ;; *) gd=$repo/$gd ;; esac
    half=''
    for f in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD BISECT_LOG rebase-apply rebase-merge sequencer; do
      [ -e "$gd/$f" ] && half="${half:+$half, }$f"
    done
    [ -n "$half" ] && dirty_add "half-done operation: $half"
  fi
  if ask stash rev-parse --verify --quiet refs/stash; then
    [ "$rc" -eq 0 ] && dirty_add "a stash ref exists"
  fi
  if run worktree worktree list --porcelain; then
    if [ $lanes -eq 0 ]; then            # without lanes a second worktree is judged by the count, as shipped (s172)
      n=$(awk 'BEGIN { RS = ""; n = 0 } !/(^|\n)bare(\n|$)/ { n++ } END { print n + 0 }' "$tmp/out")
      [ "$n" -ne 1 ] && dirty_add "$n non-bare worktree(s), expected 1"
    fi
    awk 'BEGIN { RS = "" } !/(^|\n)bare(\n|$)/ {
      p = ""; b = ""; k = split($0, L, "\n")
      for (i = 1; i <= k; i++) {
        if (L[i] ~ /^worktree /) p = substr(L[i], 10)
        if (L[i] ~ /^branch /) b = substr(L[i], 8)
      }
      print b "|" p }' "$tmp/out" > "$tmp/wt"
    first=1                              # git lists the main worktree first: it is the expected one
    self=$(cd "$repo" && pwd -P)
    while IFS='|' read -r b p; do
      l=$(claimed "$b"); lc=$?
      # every other worktree is read as this one is, from whichever folder runs the check (s164),
      # except a held lane's own folder: what it has not committed is that session's work in flight,
      # and no session waits on another (s166)
      if [ "$(cd "$p" 2>/dev/null && pwd -P)" != "$self" ] && [ -d "$p" ]; then
        ws=$(git -C "$p" status --porcelain --untracked-files=normal --ignore-submodules=none 2>/dev/null) || blocked_add "worktree $p: its status"
        wu=0; [ -z "$ws" ] || wu=$(printf '%s\n' "$ws" | grep -c '')
        wg=$(git -C "$p" rev-parse --absolute-git-dir 2>/dev/null) || blocked_add "worktree $p: its git-dir"
        wh=''
        for f in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD BISECT_LOG rebase-apply rebase-merge sequencer; do
          [ -n "$wg" ] && [ -e "$wg/$f" ] && wh="${wh:+$wh, }$f"
        done
        if [ $lc -eq 0 ] && [ $first -eq 0 ]; then
          [ "$wu" -gt 0 ] && note_add "worktree $p: $wu uncommitted path(s), work in flight of $l"
          [ -n "$wh" ] && note_add "worktree $p: half-done operation: $wh, work in flight of $l"
        else
          [ "$wu" -gt 0 ] && dirty_add "worktree $p: $wu uncommitted path(s)"
          [ -n "$wh" ] && dirty_add "worktree $p: half-done operation: $wh"
        fi
      fi
      if [ $lc -eq 3 ]; then blocked_add "worktree $p: whether a claim stands behind it"
      elif [ $lc -eq 2 ]; then dirty_add "$l"
      elif [ $lc -eq 0 ]; then note_add "$l, in worktree $p"
      elif [ $first -eq 0 ]; then
        xc=1; [ "$(cd "$p" 2>/dev/null && pwd -P)" != "$self" ] || { l=$(excused "$b"); xc=$?; }
        if [ $xc -eq 0 ]; then note_add "$l"
        elif [ $xc -eq 3 ]; then blocked_add "worktree $p: whether its branch holds work of its own"
        elif [ $lanes -eq 1 ]; then
          br=${b#refs/heads/}; [ -n "$br" ] || br="a detached HEAD"
          dirty_add "worktree $p, on $br, has no lane's claim behind it"
        fi
      fi
      first=0
    done < "$tmp/wt"
  fi
  case $head_rc in
    0) case $cur_ref in refs/heads/*) ;; *) dirty_add "HEAD is on $cur_ref, not a branch" ;; esac ;;
    1) dirty_add "HEAD is detached" ;;
    *) blocked_add "HEAD: exit $head_rc${head_err:+ ($head_err)}" ;;
  esac

  # every local branch, wherever a push would put it, as the same object, and every tag that is there too
  if [ -n "$name" ]; then
    if run push-urls remote get-url --push --all "$name"; then
      cp "$tmp/out" "$tmp/urls"
      if run for-each-ref for-each-ref '--format=%(objectname) %(refname)' refs/heads refs/tags; then
        cp "$tmp/out" "$tmp/local"
        while read -r url; do
          [ -n "$url" ] || continue
          su=$(printf '%s\n' "$url" | no_secret)
          if run "ls-remote $su" ls-remote --heads --tags "$url"; then
            missing=$(awk -v R="$tmp/out" '
              FILENAME == R { if ($2 !~ /\^\{\}$/) have[$2] = $1; next }
              { new = !($2 in have) }
              have[$2] != $1 { print (new && $2 ~ /^refs\/tags\// ? "+" : "") $2 }' "$tmp/out" "$tmp/local")
            left=''; behind=''; tags=''
            for ref in $missing; do
              case $ref in +*) tags="$tags${ref#+refs/tags/}
"; continue ;; esac   # a tag the remote does not have: named, never judged
              # only behind: a branch whose remote commit is here (the last fetch) and holds this one.
              # A tag is never read so: one that differs from the remote's has moved, and is named below
              ro=''; case $ref in refs/heads/*) ro=$(awk -v R="$ref" '$2 == R { print $1 }' "$tmp/out") ;; esac
              if [ -n "$ro" ] && git -C "$repo" merge-base --is-ancestor "$ref" "$ro" 2>/dev/null; then
                n=$(git -C "$repo" rev-list --count "$ref..$ro" 2>/dev/null) || n="some commits, a count git could not give"
                if [ "$ref" = "${cur_ref:-}" ]; then behind="$behind${ref#refs/*/} by $n
"
                else note_add "${ref#refs/*/} is behind $su by $n, unused here"; fi
                continue
              fi
              l=$(claimed "$ref"); lc=$?
              if [ $lc -eq 1 ]; then l=$(excused "$ref"); xc=$?; else xc=1; fi
              if [ $lc -eq 0 ]; then note_add "$l, not at $su yet"
              elif [ $lc -eq 2 ]; then dirty_add "$l"
              elif [ $lc -eq 3 ] || [ $xc -eq 3 ]; then blocked_add "${ref#refs/*/}: whether a claim, or a branch already on the remote, stands behind it"
              elif [ $xc -eq 0 ]; then note_add "$l"
              else left="$left$ref
"; fi
            done
            [ -n "$tags" ] && note_add "tags not at $su: $(printf '%s' "$tags" | commas)"
            [ -n "$behind" ] && dirty_add "behind $su: $(printf '%s' "$behind" | commas)"
            [ -n "$left" ] && dirty_add "not at $su as the same object: $(printf '%s' "$left" | sed 's#^refs/[^/]*/##' | commas)"
          fi
        done < "$tmp/urls"
      fi
    fi
  fi

  if [ -n "$dirty" ]; then verdict=DIRTY; elif [ -n "$blocked" ]; then verdict=BLOCKED; else verdict=OK; fi
  detail=$dirty
  [ -n "$blocked" ] && detail="${detail:+$detail; }could not read: $blocked"
  [ -n "$notes" ] && detail="${detail:+$detail; }$notes"
}

# ---- each repository in a process and a folder of its own, then their lines in the table's order.
# "verdict" is written last, so a check that stopped partway has none and is BLOCKED, never missing.
one_by_one=0; ( : < /dev/tty ) 2>/dev/null && one_by_one=1
k=0
while IFS='|' read -r repo storage stated; do
  k=$((k + 1)); mkdir "$tmp/$k" || exit 2
  ( tmp=$tmp/$k; check_repo
    printf '%-7s %s%s\n' "$verdict" "$stated" "${detail:+: $detail}" > "$tmp/line" && echo "$verdict" > "$tmp/verdict" ) </dev/null &
  [ $one_by_one -eq 0 ] || wait
done < "$tmp/plan"
wait
any_dirty=0; any_blocked=0; k=0
while IFS='|' read -r repo storage stated; do
  k=$((k + 1))
  if [ -s "$tmp/$k/verdict" ]; then verdict=$(cat "$tmp/$k/verdict"); cat "$tmp/$k/line"
  else verdict=BLOCKED; printf '%-7s %s\n' BLOCKED "$stated: could not read: its check stopped partway"; fi
  case $verdict in OK) ;; DIRTY) any_dirty=1 ;; *) any_blocked=1 ;; esac   # an answer nobody knows, as when the cat above died, is never a pass
done < "$tmp/plan"
[ $any_dirty -eq 1 ] && exit 1
[ $any_blocked -eq 1 ] && exit 2
exit 0
# END allostatik-state-check
