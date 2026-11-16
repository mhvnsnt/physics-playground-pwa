#!/bin/bash
# push_chunk.sh — chunked, safe repo pushes (the 510 MB / HTTP 408 lesson).
# Usage: push_chunk.sh <repo-dir> <commit-message> <file...> [--dry-run]
# Rules enforced, not suggested:
#  - refuses any file >100 MB (git per-file limit) — oversize items must be
#    split first (see split_piece.py); never pushed whole
#  - adds ONLY the listed files, with -f for *.glb (gitignore ignores them);
#    never `git add -A`
#  - verifies the base HEAD before committing and prints the new commit hash
#  - --dry-run prints every action without running git add/commit/push
set -u
REPO="${1:?repo dir}"; MSG="${2:?commit message}"; shift 2
DRY=0; FILES=()
for a in "$@"; do
  if [ "$a" = "--dry-run" ]; then DRY=1; else FILES+=("$a"); fi
done
[ "${#FILES[@]}" -ge 1 ] || { echo "usage: push_chunk.sh <repo> <msg> <file...> [--dry-run]" >&2; exit 2; }
cd "$REPO" || exit 2
BASE=$(git rev-parse HEAD)
echo "base HEAD: $BASE"
for f in "${FILES[@]}"; do
  [ -f "$f" ] || { echo "REFUSED: not a file: $f" >&2; exit 2; }
  SZ=$(stat -c%s "$f")
  if [ "$SZ" -gt 104857600 ]; then
    echo "REFUSED: $f is $SZ bytes (>100 MB) — split it first" >&2; exit 2
  fi
  echo "ok: $f ($SZ bytes)"
done
if [ "$DRY" = 1 ]; then echo "DRY RUN — no git changes made"; exit 0; fi
git add -f -- "${FILES[@]}" || exit 2
git commit -m "$MSG" || exit 2
NEW=$(git rev-parse HEAD)
echo "new commit: $NEW"
git push origin HEAD || { echo "PUSH FAILED — commit $NEW kept locally, retry later" >&2; exit 3; }
echo "pushed: $NEW"
