#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Read-only upstream inventory, not a vulnerability or applicability verdict.
set -euo pipefail
ev="$RUNNER_TEMP/security-inventory"
mkdir -p "$ev"
base=67aefbfee14b1f29cb4529911aef7322899ecc8b
tip=a67e7cdde7cc7984ae24c3c81a70dc1aa34424b1
git fetch --no-tags --no-recurse-submodules https://github.com/gregkh/linux.git refs/tags/v4.19.325:refs/import/linux325
test "$(git rev-parse 'refs/import/linux325^{commit}')" = "$tip"
git merge-base --is-ancestor "$base" "$tip"
git log --format='%H%x09%aI%x09%an%x09%s' "$base..$tip" > "$ev/upstream-patches.tsv"
git diff --stat "$base" "$tip" > "$ev/upstream-diff-stat.txt"
git log --format='%H %s' --grep='CVE-' "$base..$tip" > "$ev/explicit-cve-mentions.txt"
{
 echo "base=$base"
 echo "target=$tip"
 echo "commits=$(git rev-list --count "$base..$tip")"
 echo "STATUS: inventory only; no patches applied, applicability and CVE coverage unverified"
} | tee "$ev/status.txt"
