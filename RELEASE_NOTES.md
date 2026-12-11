# KL-Kernel — IMG RC1

**By Kaushal Labana | KL 06**  
**Linux:** 4.19.236-KL-Kernel+  
**Test target:** Realme 8 5G (RMX3241), Realme UI 4.0, RMX3241_11_F.11  
**Status:** Experimental validation candidate — publicly listed, not validated as stable.

> [!WARNING]
> The same kernel payload previously booted on the owner's F.11 device. A subsequent custom-kernel bootloop was reported; the exact flashed ZIP and root cause are not established. The device was recovered using its historical APatch boot image. IMG RC1 is packaging-only: three unchanged payloads, no new kernel build. Fresh physical boot, hardware and rollback validation remains pending. Do not flash or redistribute until validation and corresponding-source requirements are complete.

## Changelog

- Linux 4.19.191 → 4.19.236 stable update with KL-Kernel branding.
- KernelSU Next integration; manager build 33758 included.
- Strict radio ABI CRC verification: 449/449; captured module imports: 1083/1083.
- BBR/CUBIC TCP selection; CPU governor controls.
- KL Manager: Balanced, Gaming, Performance, Cool and Battery Saver; automatic switching and original-settings restore.
- Live CPU/GPU readings, battery temperature, profile checks and automatic diagnostic logs.
- KL Manager v0.4.1: original KL-06 icon; same-signer APK update.
- Standalone complete Android boot IMG (20,756,480 bytes), unchanged from the previously validated candidate; no flashable ZIP or automatic APK installation.
- Exact firmware, vendor and boot-layout compatibility checks, verified off-device backups and a working rollback route remain prerequisites. The standalone IMG does not automate the previous installer's guards or rollback.
- SELinux, module signatures and thermal/battery safeguards retained.

## Verification

| Item | Result |
| --- | --- |
| Kernel boot, Wi-Fi, Bluetooth, hotspot, SIM/calls/data, camera, fingerprint, sound, root | Owner reported PASS on RMX3241 F.11 |
| KL Manager v0.4 profiles and logs | Phone: 25/25 settings, 9/9 logs PASS |
| v0.4.1 icon and signer | Build/signature PASS; phone icon test pending |
| IMG and both APK assets | Remote SHA-256/size 3/3 PASS; fresh IMG phone validation NOT TESTED |
| Sustained gaming/FPS, battery endurance, charging, thermal, other firmware | NOT TESTED |

## Distribution and controlled validation

Three separate files only. The kernel is a complete boot image, not a recovery ZIP; the two APKs are installed manually. Do not install this candidate until the current bootloop cause and compatibility prerequisites have been checked. Preserve the exact stock and known-working APatch images off-device, confirm the current firmware and unlocked status, and establish a working rollback route. No automatic backup or rollback is provided by the standalone IMG. Never use it on RUI 2, a locked device or unverified firmware. Do not relock with modified boot installed.

## Assets (SHA-256 verified)

| File | SHA-256 |
| --- | --- |
| KL-Kernel-RMX3241-F11-4.19.236-boot.img | `45bd4456e1ade35bf231ee30166f0c80f16fa9769c1a6e83892588ad6b1700f5` |
| KL-Manager-0.4.1-RC1-signed.apk | `42fc65eda17e7f2d5172186b9ce89d49e0ec8bdaa4c2090252dfbca4711aeacf` |
| KernelSU-Next-33758.apk | `1a11d27dfe0351bfae33e7f1277dd163a8ec0fd8ad1f9a2f4eae06fdf8806bc5` |

## Credits and licensing

KL integration and Manager: Kaushal Labana / KL 06. OEM base: Realme, Oplus, MediaTek and contributors. Linux stable and KernelSU Next contributors. All testers.

The modified Linux kernel remains GPL-2.0-only. Reconstructed kernel source, final config and build instructions are available at the repository root. Independent binary identity, complete installation scripts and third-party redistribution review remain pending. Original independently owned branding and release materials retain their applicable proprietary terms. See repository NOTICES.md, COPYING and LICENSE-KL-MATERIALS.md.

**Release gate:** corresponding source and redistribution review, then physical recovery and rollback validation. General distribution and installation should remain on hold until the gates are complete.
