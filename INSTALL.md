# Installation and recovery prerequisites

Supported target: Realme 8 5G RMX3241, exact Realme UI 4.0 RMX3241_11_F.11, unlocked bootloader only. RUI 2/3 are incompatible and may bootloop. Do not relock with a modified boot image.

The [IMG RC1 release](../../releases/tag/v1.0-img-rc1) contains one complete boot image and two separately installed APKs. No flashable ZIP, automatic APK installation, automatic backup or rollback. Owner-reported stability is not independent validation.

Before any write:
- Verify the model, actual firmware, unlocked bootloader and exact vendor compatibility. Save a verified off-device full stock boot backup and any known-working current boot backup.
- Establish a working recovery/fastbootd rollback route. Do not proceed if USB/recovery access is unreliable.
- Verify the three SHA-256 digests in [release notes](RELEASE_NOTES.md). Linux: `sha256sum FILE`; Windows PowerShell: `Get-FileHash -Algorithm SHA256 FILE`.
- Disable prior root modules through their supported manager before migration where applicable. Do not mix root implementations blindly.

The standalone IMG is not a generic kernel, recovery ZIP or ROM. Use a device-specific, verified boot-partition installation route only after the prerequisites are met; the exact flash command depends on the device's working recovery/fastboot path. Do not write vbmeta, preloader, modem or other partitions, bypass verification, or change lock state. Install the APKs manually after a successful boot and grant root explicitly.

Record cold boot, radio (SIM/calls/data, Wi-Fi, Bluetooth and hotspot), camera, audio, fingerprint, charging/thermal behavior, SELinux state and root functionality. If boot fails, use the established rollback route and restore the exact known-working backup. No automatic fallback is provided.
