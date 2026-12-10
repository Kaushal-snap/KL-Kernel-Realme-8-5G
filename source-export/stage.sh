#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
git -C oem add -u
install -m 644 out/.config oem/arch/arm64/configs/kl_kernel_f11_defconfig
mkdir -p oem/kl-kernel-build
cp source-export/build.sh oem/kl-kernel-build/build.sh
cp source-export/KL-Kernel.md oem/KL-Kernel.md
cp kernel/check-f11-radio-abi.py kernel/f11-radio-crcs.json oem/kl-kernel-build/
cp evidence/radio-abi.txt oem/kl-kernel-build/
printf '%s\n' 'OEM 67969d76c14a5f567f31857beac6af2a98281318' 'Vendor cf1d62192c06bd2ff3729386acda1020db371074' 'Stable 67aefbfee14b1f29cb4529911aef7322899ecc8b' 'KSU e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a' 'Clang 252aba16f513a857bc923172f67b0e55e23de35f' 'Original Image.gz SHA256 48f6b50528c0c211dd4b69c16234f2f4de58cd4adb3efed61ab9534cc33ec243' > oem/kl-kernel-build/provenance.txt
cp merge-delta/{base.tree,result.tree,SHA256SUMS} oem/kl-kernel-build/
sha256sum out/arch/arm64/boot/Image.gz > oem/kl-kernel-build/rebuild-image.sha256
git -C oem add -f -- arch/arm64/configs/kl_kernel_f11_defconfig kl-kernel-build KL-Kernel.md
test -s oem/COPYING
for p in Makefile Kconfig arch drivers fs include init kernel mm net scripts security; do test -e "oem/$p"; done
git -C oem ls-files -s > evidence/source-index.txt
! grep -q '^160000 ' evidence/source-index.txt
git -C oem write-tree > evidence/source.tree
git -C oem ls-tree -rl "$(cat evidence/source.tree)" > evidence/source-tree.txt
awk '$2=="blob" && $4>104857600 {print; bad=1} END {exit bad}' evidence/source-tree.txt
test "$(wc -l < evidence/source-tree.txt)" -gt 10000
for option in 'CONFIG_MODULE_SIG_FORCE=y' 'CONFIG_MODVERSIONS=y' 'CONFIG_SECURITY_SELINUX=y'; do grep -Fx "$option" oem/arch/arm64/configs/kl_kernel_f11_defconfig; done
