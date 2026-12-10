#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Based on owner-supplied independent review. Diagnostic synthetic-base merge;
# not real shared ancestry and not a release or proof of semantics.
set -euo pipefail
kit=$(realpath "$1")
work=$(realpath -m "$2")
evidence=$(realpath -m "$3")
test ! -e "$work" || { echo "Refusing existing work directory" >&2; exit 2; }
mkdir -p "$evidence"
oem=https://github.com/realme-kernel-opensource/realme_8-5G_8S-5G_9-5G_9i-5G_Narzo50-5G_Narzo30-5G_V13_Q3i_realme10_mt6833-AndroidT-kernel-source
pin=67969d76c14a5f567f31857beac6af2a98281318
stable=https://github.com/gregkh/linux
git init -q "$work"
cd "$work"
git config user.name KL-Merge
git config user.email kl-merge@localhost
git config merge.conflictStyle diff3
git config rerere.enabled true
git config rerere.autoupdate false
git fetch --depth=1 "$oem" "$pin"
test "$(git rev-parse FETCH_HEAD)" = "$pin"
git tag oem FETCH_HEAD
git fetch --depth=1 "$stable" refs/tags/v4.19.191:refs/tags/v4.19.191 refs/tags/v4.19.236:refs/tags/v4.19.236
git checkout --detach oem
for p in f11-radio-kernel f11-mmc-host-ops; do
    git apply --check --index "$kit/kernel/patches/$p.patch"
    git apply --index "$kit/kernel/patches/$p.patch"
done
sha256sum "$kit/kernel/patches/f11-radio-kernel.patch" "$kit/kernel/patches/f11-mmc-host-ops.patch" > "$evidence/oem-patches.sha256"
base=$(git commit-tree 'v4.19.191^{tree}' -m 'Synthetic base: upstream v4.19.191 tree')
ours=$(git commit-tree "$(git write-tree)" -p "$base" -m 'Synthetic OEM plus F11 compatibility patches')
theirs=$(git commit-tree 'v4.19.236^{tree}' -p "$base" -m 'Synthetic upstream v4.19.236 tree')
{
    printf 'oem=%s\nbase=%s\nours=%s\ntheirs=%s\n' "$pin" "$base" "$ours" "$theirs"
    for ref in v4.19.191 v4.19.236; do
        printf '%s commit=%s tree=%s\n' "$ref" "$(git rev-parse "$ref^{commit}")" "$(git rev-parse "$ref^{tree}")"
    done
} > "$evidence/provenance.txt"
git checkout -B kl-stable-review "$ours"
rc=0
git merge --no-commit --no-ff "$theirs" > "$evidence/merge.log" 2>&1 || rc=$?
git diff --name-only --diff-filter=U > "$evidence/conflicts.txt"
# A fatal merge failure must never be mistaken for a successful inventory.
if (( rc != 0 )); then
    test "$rc" -eq 1
    test -s "$evidence/conflicts.txt"
fi
test "$(git rev-parse MERGE_HEAD)" = "$theirs"
git diff --cc --no-ext-diff > "$evidence/conflict-diff.txt"
git diff --cached --stat "$ours" > "$evidence/auto-merge-stat.txt"
python3 "$kit/kernel/export-merge-conflicts.py" "$evidence"
printf 'DIAGNOSTIC ONLY: %s unresolved files; no compilation or ABI test\n' "$(wc -l < "$evidence/conflicts.txt")"
