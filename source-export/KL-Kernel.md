# KL-Kernel 4.19.236 — RMX3241 F.11

Reconstructed kernel source snapshot for Realme 8 5G, RUI 4.0 F.11. The branch is rooted at the Linux source tree with matching OEM kernel-side vendor modules and pinned KernelSU Next sources. Original upstream copyrights and licenses remain in effect. This is a snapshot, not complete upstream Git history.

## Build and ROM integration

Use Android Clang r383902 (pinned compiler commit in kl-kernel-build/provenance.txt), ARM64 and ARM32 GNU cross tools and standard Linux build dependencies. Set CLANG_DIR to the Clang installation and run `bash kl-kernel-build/build.sh`. Use `arch/arm64/configs/kl_kernel_f11_defconfig` for the original final configuration.

ROM maintainers can clone the source/f11-4.19.236 branch into their device tree's kernel path and select kl_kernel_f11_defconfig. ROM integration, DTB/DTBO, HAL, installation and physical boot are not validated by source-export CI. Do not flash on RUI 2/3 or locked bootloaders.

Vendor links have been relocated inside the tree. KernelSU version defaults preserve the original CI's reported value (30290, empty tag) without nested Git metadata. Fresh kernel bytes may differ due to build metadata. Boot-image packaging/installation scripts and third-party redistribution review remain outstanding.

Credits: Linux, Realme, Oplus, MediaTek, KernelSU Next and contributors; KL-Kernel integration by Kaushal Labana. See COPYING and upstream license files.
