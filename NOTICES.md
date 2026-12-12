# Credits and licensing

- **KL-Kernel integration, compatibility fixes, packaging and KL Manager:** Kaushal Labana / KL 06.
- **Linux stable:** Linux kernel contributors and maintainers; [Linux stable source](https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git/).
- **OEM base and device-specific work:** Realme, Oplus, MediaTek and their upstream contributors; [Realme kernel open source](https://github.com/realme-kernel-opensource).
- **KernelSU Next:** [project contributors](https://github.com/KernelSU-Next/KernelSU-Next).
- **OEM donor ports:** official Realme 11 MT6833 Android T kernel ([`90aaf973`](https://github.com/realme-kernel-opensource/realme_11_MT6833-AndroidT-kernel-source/tree/90aaf973612e26413b66353d4fb9023f545100c5)) and vendor ([`04b65ad`](https://github.com/realme-kernel-opensource/realme_11_MT6833-AndroidT-vendor-source/tree/04b65adf0c70fdeb51e6d41c52c74ac6c89fe579)) supplied scheduler locking and memory reclaim compatibility ports. Preserve original Oplus/OEM and upstream notices. Community reference inspection was not a pinned build dependency; previous reference records remain in Git history.
- **Testing:** KL 06 and device testers.

## Original KL 06 materials

Copyright (c) 2026 Kaushal Labana (KL 06). All Rights Reserved. [LICENSE](LICENSE-KL-MATERIALS.md) sets proprietary terms only for original independently owned materials not subject to existing grants. It does not replace the kernel or third-party licenses.

## Distribution requirements

The Linux kernel is GPL-2.0-only (with applicable syscall exception); see [kernel licensing rules](https://www.kernel.org/doc/html/latest/process/license-rules.html) and [GPL v2](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html). The corresponding source for the exact distributed kernel, configuration and compilation/installation scripts must be available under applicable terms. Original copyright and license notices must be preserved. Do not add a no-copy restriction to GPL-covered code.

KL Manager and branding are separate from the kernel. Existing component licenses and attribution apply; no new license or ownership claim overrides prior grants. Third-party APKs and firmware-derived material require their own redistribution review. No signing key, personal logs, or device backups should be published.

## Release status

The reconstructed kernel source and final configuration are available at the repository root; see [SOURCE.md](SOURCE.md). Compilation and 449/449 radio ABI checks passed. IMG RC1 is publicly listed and reported stable by the device owner on RUI 4.0 F.11. Independent binary identity, complete installation scripts, redistribution review and independent physical validation remain pending.
