<div align="center">

<img src="assets/kl-kernel.svg" alt="KL-Kernel" width="100%">

# KL-Kernel • Realme 8 5G

**By Kaushal Labana | KL 06**

![Linux](https://img.shields.io/badge/Linux-4.19.236-7c3aed?style=for-the-badge)
![Device](https://img.shields.io/badge/Device-RMX3241-0891b2?style=for-the-badge)
![Firmware](https://img.shields.io/badge/Tested-RUI4%20F.11-15803d?style=for-the-badge)
![Release](https://img.shields.io/badge/Release-R1%20RC3%20validation-f59e0b?style=for-the-badge)
[![Original materials: Proprietary](https://img.shields.io/badge/Original%20materials-All%20Rights%20Reserved-9333ea?style=for-the-badge)](LICENSE)
[![Kernel: GPL-2.0-only](https://img.shields.io/badge/Kernel-GPL--2.0--only-64748b?style=for-the-badge)](NOTICES.md)

[**Releases**](../../releases) · [**Changelog**](CHANGELOG.md) · [**RC3 release notes**](RELEASE_NOTES.md) · [**Credits & licensing**](NOTICES.md) · [**Report a bug**](../../issues)

</div>

> [!IMPORTANT]
> RC3 is a validation candidate, not a public-ready release. Do not redistribute or flash it until the corresponding source, third-party redistribution review and physical recovery validation are complete. See [RC3 release notes](RELEASE_NOTES.md).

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
| New recovery installer | Host simulation PASS; physical recovery pending |
| Other devices or firmware | NOT VERIFIED |
| FPS, battery endurance, sustained thermal/charging | NOT VERIFIED |

## Installation

An unlocked bootloader and compatible custom recovery are required. Save the original boot image off-device. The planned recovery release preserves compatibility checks and verifies the backup before writing. Do not force a rejected installation. Recovery access after an incompatible flash is not guaranteed.

The release will include a separate KL Manager APK. Install it manually if necessary; automatic installation is not guaranteed. Root access must be explicitly granted by the user.

## Licensing

**Copyright © 2026 Kaushal Labana (KL 06). All Rights Reserved.**

Original independently owned release materials are **Proprietary / All Rights Reserved**, subject to the scope and exceptions in [LICENSE](LICENSE). Unauthorized copying, modification, redistribution, sublicensing or commercial use of these materials requires prior written permission, except as otherwise permitted by applicable licenses, law or GitHub's terms.

The modified Linux kernel remains **GPL-2.0-only**. Corresponding source and compilation/installation scripts must be made available for distributed binaries. KernelSU Next and other third-party components retain their applicable licenses and copyrights. Previously granted open-source rights are not revoked. See [NOTICES](NOTICES.md). Private signing keys, personal logs and unrelated development work remain private.

Independent project; not affiliated with Realme or MediaTek.
