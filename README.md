<div align="center">

<img src="assets/kl-kernel.svg" alt="KL-Kernel" width="100%">

# KL-Kernel • Realme 8 5G

**By Kaushal Labana | KL 06**

![Linux](https://img.shields.io/badge/Linux-4.19.236-7c3aed?style=for-the-badge)
![Device](https://img.shields.io/badge/Device-RMX3241-0891b2?style=for-the-badge)
![Firmware](https://img.shields.io/badge/Tested-RUI4%20F.11-15803d?style=for-the-badge)
![Release](https://img.shields.io/badge/Release-IMG%20RC1%20owner--tested-15803d?style=for-the-badge)
[![Original materials: Proprietary](https://img.shields.io/badge/Original%20materials-All%20Rights%20Reserved-9333ea?style=for-the-badge)](LICENSE-KL-MATERIALS.md)
[![Kernel: GPL-2.0-only](https://img.shields.io/badge/Kernel-GPL--2.0--only-64748b?style=for-the-badge)](NOTICES.md)

[**Full kernel source**](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/tree/main) · [**Source guide**](SOURCE.md) · [**Releases**](../../releases) · [**Changelog**](CHANGELOG.md) · [**IMG RC1 release notes**](RELEASE_NOTES.md) · [**Credits & licensing**](NOTICES.md) · [**Report a bug**](../../issues)

</div>

> **Release status:** Current IMG RC1 is reported stable and working by the device owner on RUI 4.0 F.11.

> [!WARNING]
> Supported firmware: Realme UI 4.0 F.11 on RMX3241 only. Do not flash on RUI 2 or RUI 3: incompatible firmware may cause a bootloop. Keep an off-device stock boot backup and a working rollback route.

[![Clean-clone build](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/workflows/kernel-build.yml/badge.svg?branch=main)](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/workflows/kernel-build.yml)

## What changed?

| Review option | Open |
| --- | --- |
| Original Linux and OEM Git history | [Upstream integration commits](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commits/kl-kernel-upstream/) · [Provenance](UPSTREAM_HISTORY.md) |
| Changes grouped by topic | **[Start here](REVIEW.md)** |
| Detailed stable upgrade review | **[Smaller subsystem commits](STABLE_REVIEW.md)** |
| Original OEM vs. KL-Kernel | [Full code comparison](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/compare/review-oem-4.19.191...review-kl-4.19.236) |
| Individual review commits | [13 review commits](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commits/review-kl-4.19.236/) |
| Original development record | [77 recorded commits](DEVELOPMENT_HISTORY.md) |

The original Linux and OEM history is available in kl-kernel-upstream (CI verified). The older review stages are reconstructed from actual code changes and verified against the exact exported source tree; they are not the original incremental upstream history. See [kernel configuration and development gates](KERNEL_CONFIGURATION.md).

## Download and exact source

The [existing IMG RC1 release](../../releases/tag/v1.0-img-rc1) is owner-tested on F.11. Its historical release tag predates the full source export, so use the [pinned complete kernel source](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/tree/2e62e0d373b766a30c5bbbd7644dc852a422dacc) rather than the automatic source archives attached to that old tag. Independent binary identity and redistribution review remain open. See [installation and recovery prerequisites](INSTALL.md), [ROM integration](ROM_INTEGRATION.md) and [build verification](kl-kernel-build/README.md).

## Build and ROM integration

```bash
git clone --branch main https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G.git kernel/realme/mt6833
```

Full reconstructed kernel tree is at the repository root. Use `arch/arm64/configs/kl_kernel_f11_defconfig` and [build instructions](KL-Kernel.md). Source-export CI passed compilation and 449/449 radio ABI checks; independent binary identity and direct ROM build remain unverified.

## Highlights

| Kernel | KL Manager |
| --- | --- |
| Linux 4.19.236 stable update | Five one-tap profiles |
| KernelSU Next | Live CPU/GPU readings |
| 449/449 radio ABI CRC checks | Battery temperature and RAM |
| 1083/1083 captured module imports | Automatic before/after logs |
| BBR / CUBIC TCP | Restore original settings |
| Preserved protection mechanisms | Original KL-06 launcher branding in v0.4.1 |

## Compatibility and verification

| Item | Status |
| --- | --- |
| RMX3241 / Realme UI 4 F.11 kernel boot | Owner reported PASS |
| Wi-Fi, Bluetooth, hotspot, SIM/calls/data | Owner reported PASS |
| Camera, fingerprint, audio, KernelSU | Owner reported PASS |
| Manager v0.4 profile readback | 25/25 PASS |
| Manager v0.4 action logs | 9/9 PASS |
| v0.4.1 branded launcher | Build and APK signature PASS; phone test pending |
| Current boot IMG | Owner reports stable and all features working; asset SHA-256 verified |

## Installation

The IMG RC1 release contains a complete boot image and two separate APKs, not a flashable recovery ZIP. A compatible unlocked RMX3241 running exact RUI 4 F.11, verified off-device boot backup, and known working recovery/fastbootd route are prerequisites for controlled validation. A standalone image does not run the previous ZIP installer's compatibility, backup or rollback checks automatically. Do not flash a locked bootloader, RUI 2/3 or unverified firmware; do not relock while using a modified boot image.

KL Manager and KernelSU Next are separate APKs for manual installation. Root access must be explicitly granted by the user. Owner-reported stability applies only to the current IMG on the supported firmware; independent validation is not implied.

## Licensing

**Copyright © 2026 Kaushal Labana (KL 06). All Rights Reserved.**

Original independently owned release materials are **Proprietary / All Rights Reserved**, subject to the scope and exceptions in [LICENSE](LICENSE-KL-MATERIALS.md). Unauthorized copying, modification, redistribution, sublicensing or commercial use of these materials requires prior written permission, except as otherwise permitted by applicable licenses, law or GitHub's terms.

The modified Linux kernel remains **GPL-2.0-only**. Corresponding source and compilation/installation scripts must be made available for distributed binaries. KernelSU Next and other third-party components retain their applicable licenses and copyrights. Previously granted open-source rights are not revoked. See [NOTICES](NOTICES.md). Private signing keys, personal logs and unrelated development work remain private.

Independent project; not affiliated with Realme or MediaTek.
