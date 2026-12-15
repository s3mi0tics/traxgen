#!/bin/sh
# BEGIN allostatik-state-check v0.5.0 sha256:d869f30ccaac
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
#      message. Exit 0 or 1 is an answer. Exit 128 means git could not run the read
#      here, and that read is BLOCKED — never dirty, never clean.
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
# `origin/*` cannot pass, and every local branch and tag must be there as the same object.
# A branch that is only behind is named as behind: with the remote's commit already fetched,
# it holds nothing the remote lacks. It is DIRTY when the checking folder is on it, since a
# pull is owed, and printed, never judged, when it is unused here (s164). A tag is never
# behind: one that differs from the remote's has moved, and is DIRTY.

set -u
export GIT_OPTIONAL_LOCKS=0 GIT_TERMINAL_PROMPT=0

case ${1:-} in
  -h|--help) sed -n '3,/^$/p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
esac
if [ $# -gt 1 ]; then echo "usage: state-check.sh [project-root]" >&2; exit 2; fi

here=$(cd "$(dirname "$0")" && pwd) || exit 2
root=$(cd "${1:-$here/../..}" 2>/dev/null && pwd) || { echo "state-check: no such directory: ${1:-$here/../..}" >&2; exit 2; }
rootp=$(cd "$root" && pwd -P)
wf=$root/allostatik/workflow.md

tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT INT TERM HUP

# ---- the rows of "## Repositories": one line per row — the path as stated, a bar, the storage value
if [ -f "$wf" ]; then
  awk -F'|' '
    /^## Repositories/ { s = 1; next }
    /^## / { s = 0 }
    s && /^\|/ && NF >= 3 {
      p = $2; st = $3
      gsub(/^[ \t`]+|[ \t`]+$/, "", p); gsub(/^[ \t`]+|[ \t`]+$/, "", st)
      if (p == "" || p == "Repository" || p ~ /^-+$/) next
      print p "|" st
    }' "$wf" > "$tmp/rows"
else
  : > "$tmp/rows"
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
  err=$(head -n 1 "$tmp/err")
}
run() {  # run LABEL GIT-ARGS... — 0 if git ran the read (rule 1), 1 if BLOCKED
  label=$1; shift
  g "$@"
  if [ "$rc" -ge 128 ]; then blocked="${blocked:+$blocked; }$label: exit $rc${err:+ ($err)}"; return 1; fi
  return 0
}
dirty_add() { dirty="${dirty:+$dirty; }$1"; }
note_add() { notes="${notes:+$notes; }$1"; }
commas() { tr '\n' ',' | sed 's/,$//; s/,/, /g'; }
claimed() {  # claimed REF — names the lane when a live claim stands behind the branch, else fails;
             # exit 2, naming both sides, when the remote's copy and this one have split apart.
             # A repository without lanes holds no claim, whatever a branch is named (s172)
  [ "$lanes" -eq 1 ] || return 1
  case $1 in
    refs/heads/lane/*)
      cn=${1#refs/heads/lane/}; cr=$1; rr=refs/remotes/${name:-origin}/lane/$cn
      if git -C "$repo" rev-parse -q --verify "$rr" >/dev/null; then
        if git -C "$repo" merge-base --is-ancestor "$1" "$rr"; then cr=$rr
        elif ! git -C "$repo" merge-base --is-ancestor "$rr" "$1"; then
          rs=$(git -C "$repo" show "$rr:allostatik/lanes/$cn.md" 2>/dev/null | grep -E '^(claimed|ended|released) ' | tail -n 1)
          echo "lane/$cn has split from ${rr#refs/remotes/}, whose lane file last reads \"$rs\", and holds $(git -C "$repo" rev-list --count "$1" --not "$rr") commit(s) not there"
          return 2
        fi
      fi
      cs=$(git -C "$repo" show "$cr:allostatik/lanes/$cn.md" 2>/dev/null | grep -E '^(claimed|ended|released) ' | tail -n 1)
      case $cs in "claimed "*) echo "lane $cn, held by $(echo "$cs" | cut -d' ' -f2)"; return 0 ;; esac ;;
    refs/heads/task/*|refs/heads/worktree-*)
      cn=${1#refs/heads/}; cn=${cn#task/}; cn=${cn#worktree-}
      # the header's state alone, claimed or in review: a finished worker's folder waits for its merge (s165)
      cs=$(git -C "$repo" show "$1:allostatik/tasks/$cn.md" 2>/dev/null | awk 'NR == 1 && $0 == "---" { h = 1; next } h && $0 == "---" { exit } h' | sed -n 's/^state: //p')
      case $cs in claimed|review) echo "task $cn, $cs"; return 0 ;; esac ;;
  esac
  return 1
}

# held_nothing REF — every commit on REF is already on a branch of the remote, as last fetched
held_nothing() {
  [ -n "$(git -C "$repo" for-each-ref --contains "$1" --format=x "refs/remotes/${name:-origin}" 2>/dev/null | head -n 1)" ]
}
# A session the surface started on a branch of its own (claude -w, the desktop app) is not yet in a
# lane, and claims one at its open's step 7, after this check: so the branch the checking folder is
# on, other than the main branch and a lane's, a task's or a worker's, is excused while it holds
# nothing of its own (s164). A lane's or task's branch merged in full is finished.
excused() {  # excused REF — prints why REF is not dirt, else fails; without lanes nothing is excused (s172)
  [ "$lanes" -eq 1 ] || return 1
  case $1 in
    refs/heads/lane/*|refs/heads/task/*|refs/heads/worktree-*)
      held_nothing "$1" && { echo "${1#refs/heads/} holds nothing not on ${name:-origin} already: delete it with git branch -d ${1#refs/heads/}"; return 0; } ;;
  esac
  [ "$1" = "${cur_ref:-}" ] || return 1
  case $1 in refs/heads/main|refs/heads/master) return 1 ;; esac
  held_nothing "$1" && { echo "on ${1#refs/heads/}, a session not yet in a lane: it claims one at its open"; return 0; }
  return 1
}

check_repo() {
  dirty=''; blocked=''; notes=''; name=''
  cur_ref=$(git -C "$repo" symbolic-ref -q HEAD 2>/dev/null)
  lanes=0; [ -f "$repo/allostatik/scripts/lanes.sh" ] && lanes=1   # lanes are on where lanes.sh is (Part 1; s172)
  if ! run remote remote; then verdict=BLOCKED; detail="could not read: $blocked"; return; fi
  remotes=$(cat "$tmp/out")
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
  if run config config --get-regexp '^core\.(trustctime|checkstat|fsmonitor)$'; then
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
  if run stash rev-parse --verify --quiet refs/stash; then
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
        wu=$(git -C "$p" status --porcelain --untracked-files=normal --ignore-submodules=none 2>/dev/null | grep -c '')
        wg=$(git -C "$p" rev-parse --absolute-git-dir 2>/dev/null); wh=''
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
      if [ $lc -eq 2 ]; then dirty_add "$l"
      elif [ $lc -eq 0 ]; then note_add "$l, in worktree $p"
      elif [ $first -eq 0 ] && [ "$(cd "$p" 2>/dev/null && pwd -P)" = "$self" ] && l=$(excused "$b"); then note_add "$l"
      elif [ $first -eq 0 ] && [ $lanes -eq 1 ]; then
        br=${b#refs/heads/}; [ -n "$br" ] || br="a detached HEAD"
        dirty_add "worktree $p, on $br, has no lane's claim behind it"
      fi
      first=0
    done < "$tmp/wt"
  fi
  if run HEAD symbolic-ref -q HEAD; then
    if [ "$rc" -eq 1 ]; then dirty_add "HEAD is detached"
    else h=$(cat "$tmp/out"); case $h in refs/heads/*) ;; *) dirty_add "HEAD is on $h, not a branch" ;; esac
    fi
  fi

  # every local branch and tag, wherever a push would put it, as the same object
  if [ -n "$name" ]; then
    if run push-urls remote get-url --push --all "$name"; then
      cp "$tmp/out" "$tmp/urls"
      if run for-each-ref for-each-ref '--format=%(objectname) %(refname)' refs/heads refs/tags; then
        cp "$tmp/out" "$tmp/local"
        while read -r url; do
          [ -n "$url" ] || continue
          if run "ls-remote $url" ls-remote --heads --tags "$url"; then
            missing=$(awk -v R="$tmp/out" '
              FILENAME == R { if ($2 !~ /\^\{\}$/) have[$2] = $1; next }
              have[$2] != $1 { print $2 }' "$tmp/out" "$tmp/local")
            left=''; behind=''
            for ref in $missing; do
              # only behind: a branch whose remote commit is here (the last fetch) and holds this one.
              # A tag is never read so: one that differs from the remote's has moved, and is named below
              ro=''; case $ref in refs/heads/*) ro=$(awk -v R="$ref" '$2 == R { print $1 }' "$tmp/out") ;; esac
              if [ -n "$ro" ] && git -C "$repo" merge-base --is-ancestor "$ref" "$ro" 2>/dev/null; then
                n=$(git -C "$repo" rev-list --count "$ref..$ro" 2>/dev/null)
                if [ "$ref" = "${cur_ref:-}" ]; then behind="$behind${ref#refs/*/} by $n
"
                else note_add "${ref#refs/*/} is behind $url by $n, unused here"; fi
                continue
              fi
              l=$(claimed "$ref"); lc=$?
              if [ $lc -eq 0 ]; then note_add "$l, not at $url yet"
              elif [ $lc -eq 2 ]; then dirty_add "$l"
              elif l=$(excused "$ref"); then note_add "$l"
              else left="$left$ref
"; fi
            done
            [ -n "$behind" ] && dirty_add "behind $url: $(printf '%s' "$behind" | commas)"
            [ -n "$left" ] && dirty_add "not at $url as the same object: $(printf '%s' "$left" | sed 's#^refs/[^/]*/##' | commas)"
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

any_dirty=0; any_blocked=0
while IFS='|' read -r repo storage stated; do
  check_repo
  printf '%-7s %s%s\n' "$verdict" "$stated" "${detail:+: $detail}"
  case $verdict in DIRTY) any_dirty=1 ;; BLOCKED) any_blocked=1 ;; esac
done < "$tmp/plan"
[ $any_dirty -eq 1 ] && exit 1
[ $any_blocked -eq 1 ] && exit 2
exit 0
# END allostatik-state-check
