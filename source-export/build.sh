#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(realpath -m "${1:-../kl-kernel-out}")
mkdir -p "$out"
test -n "${CLANG_DIR:-}" && test -x "$CLANG_DIR/bin/clang"
export PATH="$CLANG_DIR/bin:$PATH"
export ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_ARM32=arm-linux-gnueabi-
export KBUILD_BUILD_USER=KL-Kernel KBUILD_BUILD_VERSION=1-KL-Kernel
cp arch/arm64/configs/kl_kernel_f11_defconfig "$out/.config"
make O="$out" CC=clang LLVM=1 LLVM_IAS=1 olddefconfig
mkdir -p "$out/security/selinux" "$out/scripts/selinux/genheaders"
cc -I include/uapi -I include -I security/selinux/include scripts/selinux/genheaders/genheaders.c -o "$out/scripts/selinux/genheaders/genheaders"
"$out/scripts/selinux/genheaders/genheaders" "$out/security/selinux/flask.h" "$out/security/selinux/av_permissions.h"
make O="$out" CC=clang LLVM=1 LLVM_IAS=1 -j1 drivers/kernelsu/
make O="$out" CC=clang LLVM=1 LLVM_IAS=1 -j"$(nproc)" Image.gz modules
python3 kl-kernel-build/check-f11-radio-abi.py "$out/Module.symvers"
