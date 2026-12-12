#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
test "$CI" = true
ev="$RUNNER_TEMP/final-evidence"
candidate=$(git rev-parse refs/import/candidate)
history=$(git rev-parse refs/import/full-history)
test "$(git rev-parse "$history^{tree}")" = a25c091fa51e10423a6be0e64dd10a63400a7cf3
grep -Fx '449/449 stock kernel import CRCs match' "$ev/radio-abi.txt"
auth=$(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)
echo "::add-mask::$auth"
g() { git -c "http.extraheader=AUTHORIZATION: basic $auth" "$@"; }
publish() {
  local sha="$1" ref="$2" existing
  existing=$(g ls-remote origin "$ref" | cut -f1)
  if test -n "$existing"; then
    test "$existing" = "$sha" || git merge-base --is-ancestor "$existing" "$sha"
  fi
  g push origin "$sha:$ref"
  test "$(g ls-remote origin "$ref" | cut -f1)" = "$sha"
  echo "$ref $sha" >> "$ev/published.txt"
}
publish "$(git rev-parse refs/import/vendor)" refs/heads/upstream/realme-vendor-android-t
publish "$(git rev-parse refs/import/ksu)" refs/heads/upstream/kernelsu-next
publish "$history" refs/heads/kl-kernel-upstream
publish "$candidate" refs/heads/development/full-history
# Only promote if main has not been changed by another developer.
test "$(g ls-remote origin refs/heads/main | cut -f1)" = ba6189c47de74976f7efa99cb47f6e4f3ff62255
publish "$candidate" refs/heads/main
tag=refs/tags/v1.0-img-rc1-source-full-history
existing=$(g ls-remote origin "$tag" | cut -f1)
test -z "$existing" || test "$existing" = "$candidate"
publish "$candidate" "$tag"
echo "PASS: main and new immutable full-history source tag published" | tee "$ev/publication-result.txt"
# Verify original release assets before editing only its descriptive body.
api="repos/Kaushal-snap/KL-Kernel-Realme-8-5G"
gh api "$api/releases/tags/v1.0-img-rc1" > "$ev/release-before.json"
jq -e '(.assets|length)==3 and any(.assets[]; .name=="KL-Kernel-RMX3241-F11-4.19.236-boot.img" and .digest=="sha256:45bd4456e1ade35bf231ee30166f0c80f16fa9769c1a6e83892588ad6b1700f5") and any(.assets[]; .name=="KL-Manager-0.4.1-RC1-signed.apk" and .digest=="sha256:42fc65eda17e7f2d5172186b9ce89d49e0ec8bdaa4c2090252dfbca4711aeacf") and any(.assets[]; .name=="KernelSU-Next-33758.apk" and .digest=="sha256:1a11d27dfe0351bfae33e7f1277dd163a8ec0fd8ad1f9a2f4eae06fdf8806bc5")' "$ev/release-before.json"
test "$(gh api "$api/git/ref/tags/v1.0-img-rc1" --jq .object.sha)" = c89d359676c75e73932c1934ebb2c899ece04a1b
id=$(jq -r .id "$ev/release-before.json")
cat > "$RUNNER_TEMP/release-body.md" <<'EOF'
## KL-Kernel 4.19.236 — standalone IMG RC1

Realme 8 5G RMX3241, exact Realme UI 4.0 F.11, unlocked bootloader only. RUI 2/3 are incompatible and may bootloop.

The original IMG and two separate APKs are unchanged. Current IMG stability is owner-reported; independent physical validation and original binary identity remain pending. No flashable installer ZIP or automatic APK installation. Keep verified stock/APatch backups and recovery access.

### Source and build
- [Complete kernel source with original Linux, Realme, vendor and KernelSU ancestry](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/tree/v1.0-img-rc1-source-full-history)
- [Source archive](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/archive/refs/tags/v1.0-img-rc1-source-full-history.tar.gz)
- [Commit history](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commits/kl-kernel-upstream/)
- [Installation prerequisites](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/blob/main/INSTALL.md)

The old binary tag is retained for compatibility. Its automatically generated archives are not the complete kernel source. The new source tag includes build/packaging tooling; independent original binary reproduction and complete corresponding-source/redistribution review are not certified.

### SHA-256
- boot IMG: 45bd4456e1ade35bf231ee30166f0c80f16fa9769c1a6e83892588ad6b1700f5
- KL Manager: 42fc65eda17e7f2d5172186b9ce89d49e0ec8bdaa4c2090252dfbca4711aeacf
- KernelSU Next: 1a11d27dfe0351bfae33e7f1277dd163a8ec0fd8ad1f9a2f4eae06fdf8806bc5
EOF
jq -n --rawfile body "$RUNNER_TEMP/release-body.md" '{body:$body}' > "$RUNNER_TEMP/release-patch.json"
gh api --method PATCH "$api/releases/$id" --input "$RUNNER_TEMP/release-patch.json" > "$ev/release-after.json"
diff <(jq -S '{tag_name,draft,prerelease,assets:[.assets[]|{id,name,size,digest}]}' "$ev/release-before.json") <(jq -S '{tag_name,draft,prerelease,assets:[.assets[]|{id,name,size,digest}]}' "$ev/release-after.json")
jq -e '.body|contains("v1.0-img-rc1-source-full-history")' "$ev/release-after.json" >/dev/null
# Release JSON contains temporary asset endpoints; only retain the digest summary.
jq '{tag_name,draft,prerelease,assets:[.assets[]|{id,name,size,digest}]}' "$ev/release-after.json" > "$ev/release-verified.json"
rm "$ev/release-before.json" "$ev/release-after.json"
echo "PASS: release source link updated, assets and status preserved" | tee -a "$ev/publication-result.txt"
