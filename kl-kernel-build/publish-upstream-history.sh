#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Publish only after source identity and compilation have passed. No force pushes.
set -euo pipefail
test "$CI" = true
ev="$RUNNER_TEMP/history-evidence"
stable=$(git rev-parse 'refs/import/linux236^{commit}')
oem=$(git rev-parse refs/import/oem)
candidate=$(git rev-parse refs/import/candidate)
test "$stable" = 67aefbfee14b1f29cb4529911aef7322899ecc8b
test "$oem" = 67969d76c14a5f567f31857beac6af2a98281318
test "$(git rev-parse "$candidate^{tree}")" = a25c091fa51e10423a6be0e64dd10a63400a7cf3
grep -Fx '449/449 stock kernel import CRCs match' "$ev/radio-abi.txt"
git merge-base --is-ancestor "$stable" "$candidate"
git merge-base --is-ancestor "$oem" "$candidate"
auth=$(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)
echo "::add-mask::$auth"
g() { git -c "http.extraheader=AUTHORIZATION: basic $auth" "$@"; }
# Import via fast-forward checkpoints to avoid GitHub's 2 GiB single-push limit.
# These public branches contain genuine upstream and OEM ancestry only.
publish_history() {
  local tip="$1" ref="$2" remote checkpoint
  remote=$(g ls-remote --heads origin "$ref" | cut -f1)
  if test -n "$remote"; then
    g fetch --no-tags origin "$ref"
    git merge-base --is-ancestor "$remote" "$tip"
  fi
  git rev-list --first-parent --reverse "$tip" | awk 'NR==1 || NR%1500==0 {print} END {if(NR%1500!=0 && NR!=1)print}' > "$ev/$(basename "$ref")-checkpoints.txt"
  while IFS= read -r checkpoint; do
    if test -n "$remote" && git merge-base --is-ancestor "$checkpoint" "$remote"; then
      continue
    fi
    if test -n "$remote"; then git merge-base --is-ancestor "$remote" "$checkpoint"; fi
    g push origin "$checkpoint:$ref"
    remote=$(g ls-remote --heads origin "$ref" | cut -f1)
    test "$remote" = "$checkpoint"
    echo "$ref $checkpoint" >> "$ev/published-checkpoints.txt"
  done < "$ev/$(basename "$ref")-checkpoints.txt"
  test "$(g ls-remote --heads origin "$ref" | cut -f1)" = "$tip"
}
publish_history "$stable" refs/heads/upstream/linux-4.19.236
publish_history "$oem" refs/heads/upstream/realme-android-t
ref=refs/heads/kl-kernel-upstream
existing=$(g ls-remote --heads origin "$ref" | cut -f1)
if test -n "$existing"; then
  # Idempotent retries never overwrite a published integration branch.
  g fetch --no-tags origin "$ref"
  git merge-base --is-ancestor "$stable" "$existing"
  git merge-base --is-ancestor "$oem" "$existing"
  test "$(git rev-parse "$existing^{tree}")" = "$(git rev-parse "$candidate^{tree}")"
  candidate="$existing"
else
  g push origin "$candidate:$ref"
fi
test "$(g ls-remote --heads origin "$ref" | cut -f1)" = "$candidate"
echo "PASS: published $ref at $candidate" | tee "$ev/publish-result.txt"
