# Upstream and repository maintenance — 2026-12-12

- Genuine Linux and OEM history published and verified in CI 48945981354; exact original review tree and strict 449/449 ABI PASS.
- Vendor/KernelSU original ancestry, tested main promotion, new immutable full-history source tag and release mapping: CI 48959676453 PASS.
- Add configuration guidance, build badge, raw kernel artifacts and upstream 4.19.325 patch inventory. No kernel code or stable IMG/APK change. Consolidate redundant branches after archive reachability checks; retain original OEM and exact upstream review refs.

# Reproducibility and release-source maintenance — 2026-12-11

- Add offline IMG packaging and exact-reference roundtrip test; no change to existing release assets.
- Add paired clean-build comparison with shared ephemeral signing key and fixed metadata; historical binary identity and cross-run reproducibility remain open.
- Add workflow to create a separate pinned complete-source tag and link it from the historical binary release without retagging it. CI result pending.

# Repository maintenance — 2026-12-11

- Link the existing IMG RC1 to the pinned reconstructed kernel source; historical release tag and assets retained.
- Add clean-clone build CI and documentation, correct the live checksum manifest, and document ROM integration and installation prerequisites.
- No kernel, config, certificate, APK or boot image changes. Fresh CI and independent phone/binary verification pending until measured.

# R1 RC4 — private validation candidate

- RC3 phone firmware-string guard failed before boot write.
- Removed model and firmware text gates; exact vendor binary hashes, boot layout, unlocked bootloader, backup and rollback remain mandatory.
- Full partition padded write and full readback verification; 5/5 local simulations PASS. Physical recovery and new rollback fault injection NOT TESTED.
- Kernel and APK payloads unchanged. Not universal device or firmware support.

# Changelog

## R1 RC3 — validation candidate

- RC2 physical recovery failed at device guard before any write; observed RE513CL1 alias supported with exact mounted RMX3241 F.11 proof.
- Read-only recovery mount handling and branded KL-Kernel / Kaushal Labana ASCII banner.
- Seven local identity/mount guard tests PASS; physical RC3 recovery NOT TESTED.
- Identical kernel and Manager APK payloads; no arbitrary device or firmware support.

## R1 RC — preparation (2026-12-08)

- Linux 4.19.236 with KL-Kernel branding and KernelSU Next integration.
- Strict 449/449 radio ABI CRC matching; 1083/1083 captured stock module imports verified.
- KL Manager v0.4: five modes, live telemetry, automatic switching, restore, self-test and before/after Downloads logs.
- Phone evidence: 25/25 profile settings and 9/9 logs; SELinux Enforcing.
- v0.4.1: original KL-06 icon for launcher/dashboard; CI and same-signer verification passed, phone test pending.
- Guarded recovery package: host simulations passed; new recovery installer on-phone validation pending.
- Test target: RMX3241, realme UI 4.0, RMX3241_11_F.11. No universal firmware/device claim.

IMG RC1 is publicly listed; complete distribution review and fresh physical validation remain pending.
