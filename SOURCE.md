# KL-Kernel source and ROM integration

Target: Realme 8 5G (RMX3241), Realme UI 4.0 F.11, ARM64, Linux 4.19.236.

## Source status

This repository publishes the source changes, base config, merge resolvers, ABI checks and build recipes for the pinned candidate. It is a reconstruction kit, not a complete checkout of the modified kernel. A ROM build cannot yet use this repository directly as its kernel tree. A full corresponding-source export, final generated configuration, installation scripts and independent rebuild comparison remain pending.

## Pinned inputs

| Component | Source | Commit |
| --- | --- | --- |
| OEM kernel | https://github.com/realme-kernel-opensource/realme_8-5G_8S-5G_9-5G_9i-5G_Narzo50-5G_Narzo30-5G_V13_Q3i_realme10_mt6833-AndroidT-kernel-source | `67969d76c14a5f567f31857beac6af2a98281318` |
| OEM kernel-side vendor modules | https://github.com/realme-kernel-opensource/realme_8-5G_8S-5G_9-5G_9i-5G_Narzo50-5G_Narzo30-5G_V13_Q3i_realme10_mt6833-AndroidT-vendor-source | `cf1d62192c06bd2ff3729386acda1020db371074` |
| Linux stable 4.19.191 | https://github.com/gregkh/linux | `1e986fe9ad15b8406034c504afc5ae76f0a8e852` |
| Linux stable 4.19.236 | https://github.com/gregkh/linux | `67aefbfee14b1f29cb4529911aef7322899ecc8b` |
| KernelSU Next | https://github.com/KernelSU-Next/KernelSU-Next | `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a` |

## Reconstruction

Clone this repository. Review [merge recipe](build-recipes/f11-merge-diagnostic.yml) and [kernel recipe](build-recipes/f11-kernel.yml). The former fetches pinned sources, applies OEM patches, replays the ten merge resolvers and exports a verified delta; the latter applies that delta, integrates the matching vendor modules and KernelSU Next, configures and builds the kernel, and checks radio ABI. The archived recipes are not active GitHub Actions. To run them in a separate build checkout, restore their original paths under `.github/workflows/`, adapt branch triggers, and review all dependencies. The original paths inside the recipes are preserved. The public module verification certificate is not a private signing key.

## ROM integration

Once an assembled kernel tree is exported and validated, a ROM maintainer can place it at `kernel/realme/mt6833` (or the location required by their device tree), set the device tree's kernel source/config options to the actual exported config, and integrate the matching kernel-side vendor module sources. These are illustrative paths, not a tested Android 17 BoardConfig. Do not point a ROM build at this patch kit as if it were the kernel tree. Verify DTB/DTBO, module signatures, ABI, VINTF/HAL, RIL, SELinux and actual phone boot before distribution. Do not reuse on RUI 2/3 or a locked bootloader.

## Licensing

Kernel modifications retain applicable upstream licenses, including GPL-2.0-only with applicable Linux syscall exception. The original Linux [COPYING](kl-pixel-17/kernel/COPYING) and [license texts](kl-pixel-17/kernel/LICENSES/) are provided. Preserve all upstream notices. See [NOTICES.md](NOTICES.md); the repository's proprietary presentation license does not restrict GPL-covered code. No binary release is authorized by this source-kit publication.
