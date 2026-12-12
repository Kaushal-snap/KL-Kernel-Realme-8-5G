# KL-Kernel source and ROM integration

Target: Realme 8 5G (RMX3241), Realme UI 4.0 F.11, ARM64, Linux 4.19.236.

## Source status

The [complete kernel source tree](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/tree/main) is available on branch `main`. Export [CI](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48601278821) passed compilation and 449/449 radio ABI checks. Commit `7a92554a2c701df235eb092c88c2b4924607a590`, tree `a25c091fa51e10423a6be0e64dd10a63400a7cf3`. The final configuration is `arch/arm64/configs/kl_kernel_f11_defconfig`. The verified source tree is now at the root of main, with release documentation added; the original source snapshot commit remains unchanged in history. Independent binary identity, installation scripts, redistribution review and independent physical validation remain pending. Current IMG is reported stable by the device owner on RUI 4.0 F.11; RUI 2/3 are incompatible and may bootloop.

## Original upstream history

[kl-kernel-upstream](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commits/kl-kernel-upstream/) contains genuine Linux and OEM ancestry, with exact reviewed KL tree and successful compilation/449 ABI in [CI 48945981354](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48945981354). See [UPSTREAM_HISTORY.md](UPSTREAM_HISTORY.md) for component ancestry and integration scope. The original review snapshots remain available for audit.

## Code review

See [REVIEW.md](REVIEW.md) for the actual OEM-to-KL source diff and separate reconstructed review commits. [DEVELOPMENT_HISTORY.md](DEVELOPMENT_HISTORY.md) records the original input and build-recipe history without private session links.

## Release-to-source mapping

The historical `v1.0-img-rc1` tag points to `c89d359676c75e73932c1934ebb2c899ece04a1b`, before full source publication. Do not use its automatic source archives as the kernel source. Use [the pinned complete review snapshot](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/tree/2e62e0d373b766a30c5bbbd7644dc852a422dacc) (`review-kl-4.19.236`, Git tree `a25c091fa51e10423a6be0e64dd10a63400a7cf3`). This is the verified reconstructed source, not proof of byte-identical release IMG reproduction. Existing release assets and tag remain unchanged.

## Pinned inputs

| Component | Source | Commit |
| --- | --- | --- |
| OEM kernel | https://github.com/realme-kernel-opensource/realme_8-5G_8S-5G_9-5G_9i-5G_Narzo50-5G_Narzo30-5G_V13_Q3i_realme10_mt6833-AndroidT-kernel-source | `67969d76c14a5f567f31857beac6af2a98281318` |
| OEM kernel-side vendor modules | https://github.com/realme-kernel-opensource/realme_8-5G_8S-5G_9-5G_9i-5G_Narzo50-5G_Narzo30-5G_V13_Q3i_realme10_mt6833-AndroidT-vendor-source | `cf1d62192c06bd2ff3729386acda1020db371074` |
| Linux stable 4.19.191 | https://github.com/gregkh/linux | `1e986fe9ad15b8406034c504afc5ae76f0a8e852` |
| Linux stable 4.19.236 | https://github.com/gregkh/linux | `67aefbfee14b1f29cb4529911aef7322899ecc8b` |
| KernelSU Next | https://github.com/KernelSU-Next/KernelSU-Next | `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a` |

## Reconstruction and build

Use [KL-Kernel.md](KL-Kernel.md) and `kl-kernel-build/build.sh`. The original reconstruction inputs and archived build recipes are preserved at [historical kit commit](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/tree/26ed3546d3b654a5a6ce57d85e5fa9aaaa1f2a6d); the completed exporter is preserved at [export commit](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/tree/1ee21148d8e0c266d96f203a7b23bd83b71c74ac). These historical paths are not needed for cloning the assembled tree. The clean-clone CI recipe in `.github/workflows/kernel-build.yml` checks the assembled tree, without publishing or flashing binaries. See [build verification](kl-kernel-build/README.md).

## ROM integration

A ROM maintainer can clone main and place it at `kernel/realme/mt6833` (or the location required by their device tree), set the device tree's kernel source/config options to the actual exported config, and integrate the matching kernel-side vendor module sources. These are illustrative paths, not a tested Android 17 BoardConfig. Verify DTB/DTBO, module signatures, ABI, VINTF/HAL, RIL, SELinux and actual phone boot before distribution. Do not reuse on RUI 2/3 or a locked bootloader.

## Licensing

Kernel modifications retain applicable upstream licenses, including GPL-2.0-only with applicable Linux syscall exception. The original Linux [COPYING](COPYING) and [license texts](LICENSES/) are provided. Preserve all upstream notices. See [NOTICES.md](NOTICES.md); the repository's proprietary presentation license does not restrict GPL-covered code. Source availability does not establish physical compatibility or complete distribution compliance.
