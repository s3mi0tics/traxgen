#!/bin/sh
# BEGIN allostatik-ledger v0.6.0 sha256:c5e7d7c7b7c4
# ledger.sh -- writes one line to the session ledger, allostatik/session-ledger.md, or with lanes on
# to the lane file of the branch it runs on. It reads the clock and the commit itself: a session
# has no clock of its own, and never types one. It appends only, never rewrites a line, and prints
# the line it wrote. Run it from the project root; with lanes on, in the sitting's own folder, from
# the main checkout: ( cd FOLDER && sh allostatik/scripts/ledger.sh ... ).
#
# One call writes one line. The call's first word is the line's own (lower case is read as upper);
# the script fills the date, the time and the commit:
#
#   OPENED SESSION                          OPENED <session> <YYYY-MM-DD> <HH:MM> <commit>
#   REOPENED SESSION                        REOPENED <session> <YYYY-MM-DD> <HH:MM> <commit>
#   CLOSED SESSION                          CLOSED <session> <YYYY-MM-DD> <HH:MM>
#   STEP ROUTINE N/TOTAL [ITEM...]          STEP <routine> <n>/<total> [<item>]
#   STEP-DONE ROUTINE                       STEP-DONE <routine>
#   STEP-BLOCKED ROUTINE N/TOTAL REASON     STEP-BLOCKED <routine> <n>/<total> <reason>
#   STEP-DECLINED ROUTINE N/TOTAL REASON    STEP-DECLINED <routine> <n>/<total> <reason>
#   MERGE-OWED SITTING                      MERGE-OWED <sitting> <YYYY-MM-DD> <HH:MM>
#   PUSH-OWED REPO BRANCH                   PUSH-OWED <repo> <branch>
#   next                                    prints the next session's name, s<N>, and writes nothing
#   forms                                   prints the forms, one a line, and writes nothing
#
# <commit> is `git rev-parse --short HEAD`, the commit the close's written-once check starts from,
# and is left off where there is no repository or no commit yet. A session's name is a letter and
# a number, with more after it where a project uses more: s12, s32b, s050.1, s10-tail-2; a lane's
# sitting is the lane's name and a number, as alpha-1. A routine's name is lower-case words joined
# by hyphens, as first-run. N/TOTAL is a step of a routine whose steps run from 0 to TOTAL, as 3/7.
#
# What a field may hold is matched by its shape, never against a list of region, routine or class
# names, so an older copy of this script accepts a newer release's lines (rules form and text):
#   an ITEM is tokens, each one of: a name of letters, digits, ".", "_" and "-" (a region, a
#   class, a version, a hash, a count, or a word such as applied); a NAME:VALUE pair of two such
#   names, as sha256:3ab6cb5d63a7; or a file name inside allostatik/, names joined by "/", as
#   knowledge/environment.md or knowledge/, which first run and migrate resume by. None starts with ".", "-",
#   "/" or "~", and none holds "..".
#   a REASON is free text: one line of at most 200 characters, naming what is missing here. It is
#   refused only on marks a script can see: "://", a backtick, "$(" or "${", or a word starting
#   "/", "~/", "./", "../" or a drive, as "C:\".
# An instruction written in free text is still held by care: no script can tell one from an
# ordinary reason. And a line appended by hand gets past every check here.
#
# Where a line goes (rule where), decided in this order:
#   1. On lane/NAME: that lane's file, allostatik/lanes/NAME.md. Progress lines only while the lane
#      is held, its last claimed, resumed, ended or released line being claimed or resumed; the
#      owed lines while it is held and after its end. Never a session line: lanes.sh claim, end
#      and reopen write those.
#   2. With lanes on (the project holds allostatik/scripts/lanes.sh), on any other branch: nothing
#      on a worker's branch, task/ID or worktree-ID. Elsewhere the ledger, only until the first lane
#      is claimed, and only the lines of the session the ledger last opened, which turned lanes on
#      and closes without them (LANES.md): its progress, its CLOSED, then its close's own progress
#      or a REOPENED under its name. Never an OPENED: the claim stands in for it. From the first
#      claim on the ledger is frozen, and it refuses.
#   3. Without lanes: the ledger, made on first use. Never an owed line there.
#
# Pairing (rule pair) warns, and never refuses, since a skipped close leaves a session open on
# purpose: a CLOSED or REOPENED naming another session than the one the ledger last opened, a
# CLOSED with nothing open, a REOPENED with the session still open, an OPENED under a name the
# ledger already opened, and a MERGE-OWED naming another sitting than the lane's last.
#
# Where no shell runs, append the line by hand in its form above, which the upgrade contract's
# rule 8 also gives, with the date and time from the surface's own clock where it has one, and
# say so. Every run, and each refusal and warning naming its rule, goes to the trace file that
# session-check.sh keeps in git's common folder; `sh allostatik/scripts/session-check.sh list`
# counts them.
#
# Exit 0 written (a warning goes to stderr), 1 refused and nothing written, 2 usage. Shell and git
# only.

A=allostatik
S=$A/scripts
TAB=$(printf '\t')
set -f                                    # no globbing: the form's [<item>] is a pattern to the shell
echo() { printf '%s\n' "$*"; }   # sh's own turns a \n in a file's text into a new line, which would read as this script's
g() { git --no-optional-locks -c safe.bareRepository=explicit "$@"; }   # never by the config of a repository committed as plain files (git 2.38 on; an older one ignores this)

# The forms. The line is built from its form, slot by slot, so the forms printed are the forms written.
form() {
  case "$1" in
    OPENED)        echo 'OPENED <session> <YYYY-MM-DD> <HH:MM> <commit>' ;;
    REOPENED)      echo 'REOPENED <session> <YYYY-MM-DD> <HH:MM> <commit>' ;;
    CLOSED)        echo 'CLOSED <session> <YYYY-MM-DD> <HH:MM>' ;;
    STEP)          echo 'STEP <routine> <n>/<total> [<item>]' ;;
    STEP-DONE)     echo 'STEP-DONE <routine>' ;;
    STEP-BLOCKED)  echo 'STEP-BLOCKED <routine> <n>/<total> <reason>' ;;
    STEP-DECLINED) echo 'STEP-DECLINED <routine> <n>/<total> <reason>' ;;
    MERGE-OWED)    echo 'MERGE-OWED <sitting> <YYYY-MM-DD> <HH:MM>' ;;
    PUSH-OWED)     echo 'PUSH-OWED <repo> <branch>' ;;
    *) return 1 ;;
  esac
}
VERBS="OPENED REOPENED CLOSED STEP STEP-DONE STEP-BLOCKED STEP-DECLINED MERGE-OWED PUSH-OWED"
forms() { for v in $VERBS; do form "$v"; done; }
usage() {
  { echo "usage: sh $S/ledger.sh VERB ARGS..., one line a call; the script fills the date, the time and the commit:"
    forms | sed 's/^/  /'; echo "  or: sh $S/ledger.sh next | forms"; } >&2
  exit 2
}

case "${1:-}" in
  forms) [ $# -eq 1 ] || usage; forms; exit 0 ;;
  ''|-h|--help) usage ;;
esac
[ -d "$A" ] || { echo "ledger.sh: no $A/ here: run it from the project root, or with lanes on in the sitting's own folder" >&2; exit 2; }

GIT=0; g rev-parse --git-dir >/dev/null 2>&1 && GIT=1
GITBAD=""                                  # git's own words, where a repository is here and git cannot read it: never "no version control"
if [ "$GIT" = 0 ]; then
  up=$(pwd -P)
  while :; do
    [ ! -e "$up/.git" ] || { GITBAD=$(g rev-parse --git-dir 2>&1 | head -n 1); GITBAD="a repository is here, at $up, and git cannot read it: ${GITBAD:-it gave no reason}"; break; }
    [ "$(dirname "$up")" != "$up" ] || break
    up=$(dirname "$up")
  done
fi
LANES=0; [ -f "$S/lanes.sh" ] && LANES=1
LEDGER=$A/session-ledger.md

# The next session's name: one past the highest s<N> the ledger or the log's entry files hold.
if [ "$1" = next ]; then
  [ $# -eq 1 ] || usage
  [ "$LANES" = 0 ] || { echo "ledger.sh: lanes are on here, and the session lane's next sitting is lanes.sh's to name: sh $S/lanes.sh next session" >&2; exit 1; }
  { [ -f "$LEDGER" ] && awk '{ sub(/\r$/, "") } ($1 == "OPENED" || $1 == "REOPENED" || $1 == "CLOSED") && $2 ~ /^s[0-9]/ { print substr($2, 2) }' "$LEDGER"
    ls "$A/log" 2>/dev/null | sed -n 's/^s\([0-9][0-9]*\)-.*/\1/p'; } |
    awk -v f="$A/log.md" '{ n = $0; sub(/[^0-9].*$/, "", n); if (n + 0 > m) m = n + 0 }
      END { if (!m && (getline l < f) >= 0) { print "ledger.sh: the ledger names no session, and this project keeps its log in " f ": take one past the newest session there" > "/dev/stderr"; exit 1 }
        print "s" (m + 1) }'
  exit $?
fi

NOW=$(date '+%Y-%m-%d %H:%M')
TRACE=""; [ "$GIT" = 1 ] && TRACE="$(g rev-parse --git-common-dir)/allostatik-trace"
trace() { [ -n "$TRACE" ] && { printf '%s ledger %s\n' "$NOW" "$*" >> "$TRACE"; } 2>/dev/null; return 0; }
src() {
  case "$1" in
    form|text) echo "the upgrade contract's rule 8, and this script's header" ;;
    where) echo "workflow.md open step 7, the lane routine's The claim, and this script's header" ;;
    pair) echo "routines/close.md step 5, and this script's header" ;;
  esac
}
refuse() { echo "ledger.sh: refused by rule $1 ($(src "$1")): $2. Nothing written." >&2; trace "FAIL $1"; exit 1; }
warn() { echo "ledger.sh: WARN rule $1 ($(src "$1")): $2" >&2; trace "WARN $1"; }

V=$(printf '%s' "$1" | tr 'a-z' 'A-Z'); shift
trace run
F=$(form "$V") || refuse form "no line starts '$V': the forms are $VERBS"

# ---- the shapes
x() {   # x PATTERN WORD: WORD is all of PATTERN, and one line: grep reads each line by itself, and one call writes one line
  case "$2" in *"
"*) return 1 ;; esac
  printf '%s\n' "$2" | grep -Eqx -- "$1"
}
N='[A-Za-z0-9_][A-Za-z0-9._-]*'                    # a name: letters, digits, ".", "_" and "-"
is_session() { x '[a-z][a-z0-9]*([.-][a-z0-9]+)*' "$1" && x '.*[0-9].*' "$1"; }
is_routine() { x '[a-z][a-z0-9]*(-[a-z0-9]+)*' "$1"; }
is_step() { x '[0-9]+/[0-9]+' "$1" && [ "${1#*/}" -ge 1 ] && [ "${1%/*}" -le "${1#*/}" ]; }
is_token() { case "$1" in *..*) return 1 ;; esac; x "[a-z][a-z0-9-]*:$N|$N(/$N)*/?" "$1"; }
reason_ok() {   # sets WHY where the reason is refused
  WHY=""
  [ -n "$1" ] || { WHY="no reason given: name what is missing here"; return 1; }
  [ "${#1}" -le 200 ] || { WHY="the reason is ${#1} characters, over 200: name what is missing in a short phrase"; return 1; }
  case "$1" in *"
"*) WHY="the reason runs onto a second line"; return 1 ;; esac
  case "$1" in
    *://*) WHY="the reason holds a URL"; return 1 ;;
    *'`'*) WHY="the reason holds a backtick"; return 1 ;;
    *'$('*|*'${'*) WHY="the reason holds a shell expansion"; return 1 ;;
  esac
  for w in $1; do
    case "$w" in [\(\"\'\[]*) w=${w#?} ;; esac
    case "$w" in /*|'~/'*|./*|../*|[A-Za-z]:[\\/]*) WHY="the reason holds a path, $w"; return 1 ;; esac
  done
  return 0
}
need() { [ "$1" -ge 1 ] || refuse form "the line ends where its form wants $2: $F"; }

# ---- the line, slot by slot from its form
LINE=$V; NAME=""
for slot in ${F#* }; do
  case "$slot" in
    '<session>'|'<sitting>')
      need $# "$slot"
      is_session "$1" || refuse form "'$1' is not a session's name, as s12, s32b, s050.1, or a lane's sitting, as alpha-1"
      NAME=$1; LINE="$LINE $1"; shift ;;
    '<routine>')
      need $# "$slot"
      is_routine "$1" || refuse form "'$1' is not a routine's name, lower-case words joined by hyphens, as first-run"
      LINE="$LINE $1"; shift ;;
    '<n>/<total>')
      need $# "$slot"
      is_step "$1" || refuse form "'$1' is not a step, N/TOTAL with N from 0 to TOTAL and TOTAL at least 1, as 3/7"
      LINE="$LINE $1"; shift ;;
    '<YYYY-MM-DD>') LINE="$LINE ${NOW% *}" ;;
    '<HH:MM>') LINE="$LINE ${NOW#* }" ;;
    '<commit>')
      c=$(g rev-parse -q --verify --short HEAD 2>/dev/null)   # nothing with no repository or no commit
      [ -z "$c" ] || LINE="$LINE $c" ;;
    '<repo>')
      need $# "$slot"
      x "$N" "$1" || refuse text "'$1' is not a repository's name, as allostatik-dev: a name, never a path"
      LINE="$LINE $1"; shift ;;
    '<branch>')
      need $# "$slot"
      case "$1" in *..*) refuse text "'$1' is not a branch's name" ;; esac
      x "$N(/$N)*" "$1" || refuse text "'$1' is not a branch's name, as lane/session"
      LINE="$LINE $1"; shift ;;
    '[<item>]')
      for t in "$@"; do
        is_token "$t" || refuse text "'$t' is not a position: an item holds names, versions, hashes, counts, NAME:VALUE pairs and file names inside $A/, never a path, a URL or prose; free text goes in a STEP-BLOCKED or STEP-DECLINED reason"
      done
      [ $# -eq 0 ] || LINE="$LINE $*"
      shift $# ;;
    '<reason>')
      reason_ok "$*" || refuse text "$WHY"
      LINE="$LINE $*"; shift $# ;;
  esac
done
[ $# -eq 0 ] || refuse form "more than its form holds, '$*' after '$LINE': the form is $F"

# ---- where it goes
case "$V" in OPENED|REOPENED|CLOSED) KIND=session ;; MERGE-OWED|PUSH-OWED) KIND=owed ;; *) KIND=step ;; esac
if [ -n "$GITBAD" ]; then
  [ "$LANES" = 0 ] || refuse where "with lanes on, the branch says which file takes the line, and $GITBAD"
  [ "$KIND" != session ] || [ "$V" = CLOSED ] || warn form "$GITBAD, so this line carries no commit"
fi
BR=""; [ "$GIT" = 1 ] && BR=$(g symbolic-ref -q --short HEAD 2>/dev/null)
lastopen() {   # the ledger's last session line, as "VERB SESSION", and the session it last opened
  [ -f "$LEDGER" ] || return 0
  awk '{ sub(/\r$/, "") } $1 == "OPENED" || $1 == "REOPENED" || $1 == "CLOSED" { last = $1 " " $2 }
    $1 == "OPENED" || $1 == "REOPENED" { o = $2 } END { print last; print o }' "$LEDGER"
}
lane_claimed() {   # a lane is claimed, so the ledger is frozen: a claimed line in a lane file here or on a lane's branch,
                   # unless the commit on the ledger's last OPENED line held it already, as where a project turned
                   # lanes off and on again. No two clocks are compared: two surfaces' may be hours apart.
  c=$(awk '{ sub(/\r$/, "") } $1 == "OPENED" { c = $5 } END { print c }' "$A/session-ledger.md" 2>/dev/null); was=""
  [ -z "$c" ] || was=$(g ls-tree -r --name-only "$c" -- "$A/lanes" 2>/dev/null | while IFS= read -r f; do g show "$c:$f"; done | tr -d '\r' | grep '^claimed ')
  { find "$A/lanes" -name '*.md' -exec cat {} +
    g for-each-ref --format='%(refname)' refs/heads/lane refs/remotes/origin/lane | while IFS= read -r r; do g show "$r:$A/lanes/${r#*/lane/}.md"; done
  } 2>/dev/null | tr -d '\r' | grep '^claimed ' | grep -vxF -- "${was:-none}" | grep -q .
}
held_in() {   # each sitting that holds a lane now, and its folder, one a line
  g worktree list --porcelain 2>/dev/null | awk '/^worktree / { p = substr($0, 10) } /^branch refs\/heads\/lane\// { print substr($0, 24) "\t" p }' |
    while IFS="$TAB" read -r n p; do
      l=$(tr -d '\r' < "$p/$A/lanes/$n.md" 2>/dev/null | grep -E '^(claimed|resumed|ended|released) ' | tail -n 1)
      case "$l" in claimed*|resumed*) l=${l#* }; printf '%s\t%s\n' "${l%% *}" "$p" ;; esac
    done
}
case "$BR" in
  lane/*)
    lane=${BR#lane/}; DEST=$A/lanes/$lane.md
    [ -f "$DEST" ] || refuse where "this folder is on $BR, and holds no lane file $DEST: the claim writes it (lanes.sh claim)"
    st=$(tr -d '\r' < "$DEST" | grep -E '^(claimed|resumed|ended|released) ' | tail -n 1)
    case "$KIND:$st" in
      session:*) refuse where "a lane file takes no session line: in a lane, lanes.sh claim writes its claimed line in place of OPENED, lanes.sh end its ended line in place of CLOSED, and lanes.sh reopen its claimed line in place of REOPENED" ;;
      step:claimed*|step:resumed*|owed:claimed*|owed:resumed*|owed:ended*) ;;
      step:ended*) refuse where "lane $lane has ended ($st): after its end the lane file takes only the owed lines, so a push that cannot run here is PUSH-OWED <repo> <branch>" ;;
      *) refuse where "lane $lane is not held (${st:-no claimed line}): a lane file takes progress lines only while its sitting holds it" ;;
    esac
    if [ "$V" = MERGE-OWED ]; then
      s=$(printf '%s\n' "$st" | cut -d' ' -f2 | sed 's/\.[0-9]*$//')
      [ "$NAME" = "$s" ] || warn pair "MERGE-OWED names $NAME, and the lane's last sitting is $s"
    fi ;;
  *)
    DEST=$LEDGER
    if [ "$LANES" = 1 ]; then
      worker=$BR; case "$BR" in worktree-*) [ -f "$A/tasks/${BR#worktree-}.md" ] || worker="" ;; esac   # a tool names its own worktrees so too
      case "$worker" in task/*|worktree-*) refuse where "this folder is on $BR, a worker's branch: a worker writes no ledger or lane file line; what it would record goes in its report (the lane routine, A worker's steps)" ;; esac
      [ "$KIND" != owed ] || refuse where "an owed line goes in a lane file: run it in the sitting's own folder, on its lane/NAME branch"
      [ "$V" != OPENED ] || refuse where "lanes are on, so the claim stands in for OPENED: sh $S/lanes.sh next session, then sh $S/lanes.sh claim session <that sitting> (the lane routine, The claim)"
      if lane_claimed; then
        frozen="lanes are on, this folder is on ${BR:-no branch}, and a lane is claimed, so the ledger stands frozen"
        [ "$KIND" != session ] || refuse where "$frozen. In a lane, lanes.sh end writes its ended line in place of CLOSED, and lanes.sh reopen its claimed line in place of REOPENED"
        held=$(held_in | while IFS="$TAB" read -r s p; do printf ' %s: ( cd "%s" && sh %s/ledger.sh %s ... )' "$s" "$p" "$S" "$V"; done)
        refuse where "$frozen. Before your own claim, say it in your output instead. After it, the line goes in your lane's file, from your own sitting's folder and no other's. Held now:${held:- none here}"
      fi
      on=$(lastopen | sed -n 2p); was=$on  # until the first claim, the lines of the session that turned lanes on
      case "$KIND:$(lastopen | sed -n 1p)" in
        *:) on="" ;;                       # no session line: none turned lanes on under this ledger
        step:CLOSED\ *) case "$LINE " in "$V close "*) ;; *) on="" ;; esac ;;   # closed: its close's own lines, or a REOPENED first
      esac
      hint=$was; is_session "$was" || hint=""   # the name goes in a command shown
      [ -n "$on" ] || refuse where "lanes are on, this folder is on ${BR:-no branch}, and no session is open in the ledger, which stands frozen: no lane is claimed yet. Say it in your output instead, and write a lane's line in its file after the claim${hint:+. Only if you are $was, picked up again to finish its work, reopen it first: sh $S/ledger.sh REOPENED $was}"
      [ "$KIND" = step ] || [ "$NAME" = "$on" ] || refuse where "lanes are on, and until the first claim the ledger takes only $on's lines: it is the session that turned them on"
    else
      [ "$KIND" != owed ] || refuse where "an owed line goes in a lane file, and lanes are off here: a push that cannot run here is STEP-BLOCKED close 6/8 (routines/close.md, step 6)"
    fi
    if [ "$KIND" = session ]; then   # one warning at most, the first that fits
      last=$(lastopen | sed -n 1p); opened=$(lastopen | sed -n 2p)
      case "$V:$last" in
        CLOSED:|CLOSED:CLOSED\ *) warn pair "CLOSED $NAME with nothing open: the ledger's last session line is ${last:-none}; work after a close writes REOPENED first" ;;
        REOPENED:OPENED\ *|REOPENED:REOPENED\ *) warn pair "REOPENED $NAME with ${last#* } still open: a reopen follows that session's CLOSED" ;;
        OPENED:*) [ -f "$LEDGER" ] && awk -v n="$NAME" '{ sub(/\r$/, "") } $1 == "OPENED" && $2 == n { f = 1 } END { exit !f }' "$LEDGER" &&
                    warn pair "the ledger already opened $NAME: a session picked up again writes no new OPENED, and a new one takes the next name (sh $S/ledger.sh next)" ;;
        *) [ -z "$opened" ] || [ "$opened" = "$NAME" ] || warn pair "$V $NAME, and the ledger last opened $opened" ;;
      esac
    fi ;;
esac

# ---- append, on a line of its own
for f in "$DEST" "$A/lanes"; do   # git carries links: one here would have this write outside the project
  [ ! -L "$f" ] || refuse where "$f is a link, and a line goes only in a file of the project's own"
done
if [ -s "$DEST" ] && [ -n "$(tail -c 1 "$DEST")" ]; then echo >> "$DEST"; fi
printf '%s\n' "$LINE" >> "$DEST" || { echo "ledger.sh: could not write $DEST" >&2; exit 1; }
printf '%s\n' "$LINE"
exit 0
# END allostatik-ledger
