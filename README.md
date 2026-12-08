<div align="center">

<img src="assets/kl-kernel.svg" alt="KL-Kernel" width="100%">

# KL-Kernel • Realme 8 5G

**By Kaushal Labana | KL 06**

![Linux](https://img.shields.io/badge/Linux-4.19.236-7c3aed?style=for-the-badge)
![Device](https://img.shields.io/badge/Device-RMX3241-0891b2?style=for-the-badge)
![Firmware](https://img.shields.io/badge/Tested-RUI4%20F.11-15803d?style=for-the-badge)
![Release](https://img.shields.io/badge/Release-R1%20RC%20preparation-f59e0b?style=for-the-badge)

[**Releases**](../../releases) · [**Changelog**](CHANGELOG.md) · [**Credits & licensing**](NOTICES.md) · [**Report a bug**](../../issues)

</div>

> [!IMPORTANT]
> Public distribution is being prepared. A binary release will require the corresponding GPL kernel source, third-party redistribution review, and recovery validation. No public download is claimed yet.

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

KL-Kernel is a modified Linux kernel, **GPL-2.0-only**, not a proprietary replacement license. Corresponding source and compilation/installation scripts must be made available for distributed binaries. Original authors retain their copyrights. Private signing keys, personal logs and unrelated development work are not part of the public source delivery. See [NOTICES](NOTICES.md).

Independent project; not affiliated with Realme or MediaTek.
