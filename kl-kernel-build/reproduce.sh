#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Only in an isolated disposable CI checkout; no private keys are uploaded.
set -euo pipefail
umask 077
test -n "$RUNNER_TEMP" && test -n "$CLANG_DIR"
test "$CI" = true
test "$(git rev-parse --show-toplevel)" = "$PWD"
test -z "$(git status --porcelain)"
out="$RUNNER_TEMP/repro-out"
ev="$RUNNER_TEMP/repro-evidence"
keydir=$(mktemp -d "$RUNNER_TEMP/kl-key.XXXXXXXX")
trap 'rm -rf "$keydir" "$out/certs/signing_key.pem"' EXIT
mkdir -p "$ev"
test ! -e "$out"
export LC_ALL=C TZ=UTC
export SOURCE_DATE_EPOCH=1796688000
export KBUILD_BUILD_TIMESTAMP="$(date -u -d "@$SOURCE_DATE_EPOCH" '+%a %b %e %T UTC %Y')"
export KBUILD_BUILD_HOST=kl-kernel-build LOCALVERSION=+
export KBUILD_BUILD_USER=KL-Kernel KBUILD_BUILD_VERSION=1-KL-Kernel
printf '%s\n' "$KBUILD_BUILD_TIMESTAMP" > "$ev/build-timestamp.txt"
git rev-parse HEAD > "$ev/source-commit.txt"
"$CLANG_DIR/bin/clang" --version > "$ev/compiler.txt"
build() {
  local name="$1"
  bash kl-kernel-build/build.sh "$out" 2>&1 | tee "$ev/$name.log"
  python3 kl-kernel-build/check-f11-radio-abi.py "$out/Module.symvers" > "$ev/$name-abi.txt"
  grep -Fx '449/449 stock kernel import CRCs match' "$ev/$name-abi.txt"
  for opt in MODVERSIONS MODULE_SIG MODULE_SIG_FORCE SECURITY_SELINUX THERMAL; do
    grep -Fx "CONFIG_$opt=y" "$out/.config"
  done
  (cd "$out" && sha256sum arch/arm64/boot/Image arch/arm64/boot/Image.gz Module.symvers certs/signing_key.x509) > "$ev/$name.sha256"
  cp "$out/.config" "$ev/$name.config"
  cp "$out/include/generated/compile.h" "$ev/$name-compile.h"
}
build first
test -s "$out/certs/signing_key.pem" && test -s "$out/certs/x509.genkey"
cp -p "$out/certs/signing_key.pem" "$out/certs/x509.genkey" "$keydir/"
git reset --hard HEAD
git clean -fdx
rm -rf "$out"
mkdir -p "$out/certs"
cp -p "$keydir/x509.genkey" "$keydir/signing_key.pem" "$out/certs/"
touch "$out/certs/signing_key.pem"
build second
cmp "$keydir/signing_key.pem" "$out/certs/signing_key.pem"
diff -u "$ev/first.config" "$ev/second.config"
diff -u "$ev/first-compile.h" "$ev/second-compile.h"
diff -u "$ev/first.sha256" "$ev/second.sha256"
printf '%s\n' 'PASS: two clean builds with identical inputs and same ephemeral signing key' | tee "$ev/repro-result.txt"
