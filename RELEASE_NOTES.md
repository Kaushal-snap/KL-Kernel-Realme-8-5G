# KL-Kernel — Release 1 RC3

**By Kaushal Labana | KL 06**  
**Linux:** 4.19.236-KL-Kernel+  
**Test target:** Realme 8 5G (RMX3241), Realme UI 4.0, RMX3241_11_F.11  
**Status:** Private validation / pre-release — not ready for public distribution.

> [!WARNING]
> The kernel payload has booted on the owner's F.11 device. RC2 physical recovery rejected the observed RE513CL1 identity before any boot write. RC3 adds the observed alias, read-only mount handling and branded banner; seven local guard tests passed, physical RC3 recovery remains untested. Other firmware and devices are not verified. Do not flash or redistribute this candidate until validation and corresponding-source requirements are complete.

## Changelog

- Linux 4.19.191 → 4.19.236 stable update with KL-Kernel branding.
- KernelSU Next integration; manager build 33758 included.
- Strict radio ABI CRC verification: 449/449; captured module imports: 1083/1083.
- BBR/CUBIC TCP selection; CPU governor controls.
- KL Manager: Balanced, Gaming, Performance, Cool and Battery Saver; automatic switching and original-settings restore.
- Live CPU/GPU readings, battery temperature, profile checks and automatic diagnostic logs.
- KL Manager v0.4.1: original KL-06 icon; same-signer APK update.
- RE513CL1 recovery identity support, exact F.11 verification and read-only recovery mounts; KL-Kernel ASCII title and developer credits.
- Guarded recovery installation, full boot backup and write-failure rollback. Existing compatible kernel bytes may differ; F.11 vendor and non-kernel boot checks remain mandatory.
- SELinux, module signatures and thermal/battery safeguards retained.

## Verification

| Item | Result |
| --- | --- |
| Kernel boot, Wi-Fi, Bluetooth, hotspot, SIM/calls/data, camera, fingerprint, sound, root | Owner reported PASS on RMX3241 F.11 |
| KL Manager v0.4 profiles and logs | Phone: 25/25 settings, 9/9 logs PASS |
| v0.4.1 icon and signer | Build/signature PASS; phone icon test pending |
| New recovery installer | RC2 device guard FAIL; RC3 guard fixtures 7/7 PASS, physical RC3 NOT TESTED |
| Sustained gaming/FPS, battery endurance, charging, thermal, other firmware | NOT TESTED |

## Flashing instructions (for controlled validation only)

1. Confirm RMX3241, RUI 4 F.11, unlocked bootloader and compatible custom recovery.
2. Back up the complete original boot partition off-device and confirm a recovery/rollback route.
3. Mount installed system/vendor and decrypt data in recovery.
4. Select the ZIP. The installer checks device, firmware, boot geometry, vendor modules and ramdisk/DTB compatibility. It creates a unique backup in Download/KL-Kernel-Backups before any write. On an already matching RC3 kernel, it should take the no-write path.
5. If recovery rejects the installation, stop and collect the recovery log. Do not force it or bypass checks. If a rollback fails, restore the backup before rebooting.
6. Reboot only after a verified successful install. Install the included Manager APKs manually as needed and grant root explicitly. Automatic APK installation is not guaranteed.

Never flash on unverified firmware or other devices. Recovery access following an incompatible flash is not guaranteed.

## Assets (SHA-256 verified)

| File | SHA-256 |
| --- | --- |
| KL-Kernel-RMX3241-RUI4-F11-R1-RC3.zip | `c0f09f0bcdc31597dbef6a3d3e6ab93b82b7becaae3184d795955e395edb6ba5` |
| KL-Manager-0.4.1-RC1-signed.apk | `42fc65eda17e7f2d5172186b9ce89d49e0ec8bdaa4c2090252dfbca4711aeacf` |
| KernelSU-Next-33758.apk | `1a11d27dfe0351bfae33e7f1277dd163a8ec0fd8ad1f9a2f4eae06fdf8806bc5` |

## Credits and licensing

KL integration and Manager: Kaushal Labana / KL 06. OEM base: Realme, Oplus, MediaTek and contributors. Linux stable and KernelSU Next contributors. All testers.

The modified Linux kernel remains GPL-2.0-only. Exact corresponding source, required configuration/build/install scripts and third-party redistribution review are pending. Original independently owned branding and release materials retain their applicable proprietary terms. See repository NOTICES.md and LICENSE.

**Release gate:** corresponding source and redistribution review, then physical recovery and rollback validation. Keep this release unpublished until the gates are complete.
