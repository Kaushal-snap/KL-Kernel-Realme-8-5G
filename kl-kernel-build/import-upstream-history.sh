#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Reconstruct downstream integration transparently on genuine upstream ancestry.
# Run only in disposable CI checkout; no shallow fetch of Linux or OEM history.
set -euo pipefail
test "$CI" = true
test "$(git rev-parse --is-shallow-repository)" = false
ev="$RUNNER_TEMP/history-evidence"
mkdir -p "$ev"
base=1e986fe9ad15b8406034c504afc5ae76f0a8e852
stable=67aefbfee14b1f29cb4529911aef7322899ecc8b
oem=67969d76c14a5f567f31857beac6af2a98281318
review=2e62e0d373b766a30c5bbbd7644dc852a422dacc
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git config commit.gpgsign false
git fetch --no-tags --no-recurse-submodules https://github.com/gregkh/linux.git refs/tags/v4.19.191:refs/import/linux191 refs/tags/v4.19.236:refs/import/linux236
git fetch --no-tags --no-recurse-submodules https://github.com/realme-kernel-opensource/realme_8-5G_8S-5G_9-5G_9i-5G_Narzo50-5G_Narzo30-5G_V13_Q3i_realme10_mt6833-AndroidT-kernel-source.git "$oem"
test "$(git rev-parse FETCH_HEAD)" = "$oem"
git update-ref refs/import/oem "$oem"
test "$(git rev-parse 'refs/import/linux191^{commit}')" = "$base"
test "$(git rev-parse 'refs/import/linux236^{commit}')" = "$stable"
test "$(git rev-parse "$oem^{tree}")" = e3ac7cb485a28196246a0127a7b1a0d20615f1e6
test "$(git rev-parse "$review^{tree}")" = a25c091fa51e10423a6be0e64dd10a63400a7cf3
test "$(git rev-parse --is-shallow-repository)" = false
git merge-base --is-ancestor "$base" "$stable"
git rev-list --objects --missing=print "$stable" "$oem" | awk '/^\?/{print; missing=1} END {exit missing}' > "$ev/missing-objects.txt"
test ! -s "$ev/missing-objects.txt"
{
  echo "Linux base: $base"
  echo "Linux stable: $stable"
  echo "OEM: $oem"
  echo "Upstream ancestors: $(git rev-list --count "$stable")"
  echo "Original upstream commits 4.19.191..4.19.236: $(git rev-list --count "$base..$stable")"
  echo "OEM ancestors: $(git rev-list --count "$oem")"
  git rev-list --max-parents=0 "$stable"
} | tee "$ev/provenance.txt"
git log --format='%H %aI %an %s' "$base..$stable" > "$ev/original-stable-commits.txt"
# Start from the real OEM commit and attach the real upstream base where needed.
# This is a new, explicit reconciliation of the identical OEM tree, not a claim
# that the original OEM vendor imported Linux with this merge topology.
git switch --detach "$oem"
if ! git merge-base --is-ancestor "$base" HEAD; then
  join=$(git commit-tree "$(git rev-parse HEAD^{tree})" -p HEAD -p "$base" -m "Reconcile published Realme source snapshot with Linux v4.19.191 ancestry" -m "Retrospective provenance bridge. Tree is exactly the original OEM tree. No upstream or OEM commit was rewritten.")
  git switch --detach "$join"
fi
# Replay the existing reviewed logical changes, not subsystem-only slices.
git cherry-pick -x a378b08cba7c64c49a61a31cc7af307ab0d49ca5 e4e0a22270d2a771e76348c86783a8e1dbdf6b96
test "$(git rev-parse HEAD^{tree})" = e5aad5f184e4103c0ab90357cc494b8117f2289f
# Use the reviewed resolution of the earlier synthetic merge; now the genuine
# Linux v4.19.236 commit is the second parent. Never claim a conflict-free merge.
merge=$(git commit-tree be490487a6645602b1258287ffbf1a92333550ba -p HEAD -p "$stable" -m "Merge Linux v4.19.236 with reviewed F.11 ABI resolutions" -m "Retrospective integration using the reviewed tree from b97fa9e2507a075d6d55d5ca3da2f7f542049431. Original stable commits, author metadata and object IDs are retained; downstream resolutions are from the recorded KL source reconstruction.")
git switch --detach "$merge"
git cherry-pick -x 12362a78f37bf8507603d3302490a6c7b2a9529c cc0410c312102d8598dea33ec0bfa122829de79c 586a765417f7b221fcff109b883e20aa20efbb87 e8469cdc25f56aed71162a3e91e73cd8a2e3e687 7d29b51431ca6b70b9fbc85431b4a8ace9ea04fa 586d4312100a74baae494e9c48b3b4d3969213ff 383b24c6f90af1f558005a7170a32673f55690d8 169a96d394e4d615032831beeed404b9b1a5185c 2e62e0d373b766a30c5bbbd7644dc852a422dacc
candidate=$(git rev-parse HEAD)
git update-ref refs/import/candidate "$candidate"
git merge-base --is-ancestor "$stable" "$candidate"
git merge-base --is-ancestor "$oem" "$candidate"
test "$(git rev-parse HEAD^{tree})" = "$(git rev-parse "$review^{tree}")"
git diff --exit-code "$review" "$candidate"
{
  echo "Candidate: $candidate"
  echo "Candidate tree: $(git rev-parse HEAD^{tree})"
  echo "PASS: exact reviewed source tree and genuine upstream/OEM ancestry"
} | tee -a "$ev/provenance.txt"
git log --first-parent --format='%H %s' "$candidate" "^$oem" > "$ev/downstream-history.txt"
