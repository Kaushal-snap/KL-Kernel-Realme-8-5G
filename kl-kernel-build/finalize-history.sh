#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
test "$CI" = true
test "$(git rev-parse --is-shallow-repository)" = false
ev="$RUNNER_TEMP/final-evidence"
mkdir -p "$ev"
batch=$(git rev-parse HEAD)
main=ba6189c47de74976f7efa99cb47f6e4f3ff62255
kl=89412945d8068d63270fbcc8a1de52609bd102b0
linux=67aefbfee14b1f29cb4529911aef7322899ecc8b
oem=67969d76c14a5f567f31857beac6af2a98281318
vendor=cf1d62192c06bd2ff3729386acda1020db371074
ksu=e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a
git merge-base --is-ancestor "$main" "$batch"
test "$(git rev-parse "$kl^{tree}")" = a25c091fa51e10423a6be0e64dd10a63400a7cf3
git merge-base --is-ancestor "$linux" "$kl"
git merge-base --is-ancestor "$oem" "$kl"
git fetch --no-tags --no-recurse-submodules https://github.com/realme-kernel-opensource/realme_8-5G_8S-5G_9-5G_9i-5G_Narzo50-5G_Narzo30-5G_V13_Q3i_realme10_mt6833-AndroidT-vendor-source.git "$vendor"
test "$(git rev-parse FETCH_HEAD)" = "$vendor"
git update-ref refs/import/vendor "$vendor"
git fetch --no-tags --no-recurse-submodules https://github.com/KernelSU-Next/KernelSU-Next.git "$ksu"
test "$(git rev-parse FETCH_HEAD)" = "$ksu"
git update-ref refs/import/ksu "$ksu"
test "$(git rev-parse "$vendor^{tree}")" = 98d0b6a46b489b128d65f8fa2831711712878be6
test "$(git rev-parse "$ksu^{tree}")" = 9e6f5c310fb0d668f53da28e1933cb3c06176871
test "$(git rev-parse --is-shallow-repository)" = false
git rev-list --objects --missing=print "$vendor" "$ksu" | awk '/^\?/{print; missing=1} END {exit missing}' > "$ev/missing-objects.txt"
test ! -s "$ev/missing-objects.txt"
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git config commit.gpgsign false
# Provenance-only merge: do not replace a single file with external source.
# Existing downstream import modifications remain accurately attributed to the review history.
history=$(git commit-tree "$(git rev-parse "$kl^{tree}")" -p "$kl" -p "$vendor" -p "$ksu" -m "Preserve pinned original vendor and KernelSU Next ancestry" -m "Retrospective provenance merge. The complete reviewed KL tree is unchanged. Original component objects and authorship are preserved; this is not a claim of an original chronological subtree merge.")
git update-ref refs/import/full-history "$history"
candidate=$(git commit-tree "$(git rev-parse "$batch^{tree}")" -p "$history" -p "$batch" -m "Integrate verified upstream history into maintained KL-Kernel source" -m "First parent follows the genuine Linux/OEM history plus the explicitly reconstructed KL fixes. Second parent retains the existing public main history and build/release tooling. No published commit is rewritten.")
git update-ref refs/import/candidate "$candidate"
git switch --detach "$candidate"
test "$(git rev-parse HEAD^{tree})" = "$(git rev-parse "$batch^{tree}")"
for pin in "$linux" "$oem" "$vendor" "$ksu" "$main"; do git merge-base --is-ancestor "$pin" HEAD; done
# Only repository presentation/build tooling may differ from the previously tested main.
git diff --exit-code "$main" HEAD -- . ':!*.md' ':!.github' ':!kl-kernel-build'
{
  echo "candidate=$candidate"
  echo "tree=$(git rev-parse HEAD^{tree})"
  echo "exact_review_history=$history"
  echo "vendor_reachable=$(git rev-list --count "$vendor")"
  echo "kernelsu_reachable=$(git rev-list --count "$ksu")"
  echo "PASS: genuine original component ancestry, unchanged kernel source"
} | tee "$ev/provenance.txt"
git log --first-parent --format='%h %s' "$candidate" "^$oem" > "$ev/downstream-changelog.txt"
