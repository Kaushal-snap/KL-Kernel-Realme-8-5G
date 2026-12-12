# ROM integration

Target: RMX3241 / MT6833, ARM64, OEM Android 13 F.11 vendor baseline. This is an example integration, not a validated Android 17 or newer ROM device tree.

```sh
git clone --branch main https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G.git kernel/realme/mt6833
```

The maintained main is the recommended integration entrypoint. For original upstream history see [kl-kernel-upstream](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commits/kl-kernel-upstream/). For a fixed verified source snapshot, checkout `review-kl-4.19.236` (commit `2e62e0d373b766a30c5bbbd7644dc852a422dacc`). Example BoardConfig options, subject to the ROM build system:

```makefile
TARGET_KERNEL_SOURCE := kernel/realme/mt6833
TARGET_KERNEL_CONFIG := kl_kernel_f11_defconfig
TARGET_KERNEL_ARCH := arm64
```

Use the pinned toolchain and final defconfig in [build verification](kl-kernel-build/README.md). Match boot image header, compression, DTB/DTBO, ramdisk and partition layout to the exact device. These values must come from the matching stock firmware/device tree; do not guess them. Keep matching kernel-side vendor modules and validate their signatures and ABI; do not substitute arbitrary modules.

Before distributing a ROM: verify 449/449 radio CRCs, all required module imports, VINTF/HAL, RIL, Binder, SELinux enforcing, charging/thermal and actual boot/rollback on the target. Test Wi-Fi, Bluetooth, hotspot, calls/data, camera, fingerprint and audio. No full ROM compilation or independent device boot has been performed by this integration guide.
