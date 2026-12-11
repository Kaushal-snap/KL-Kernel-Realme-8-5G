# Review KL-Kernel source changes

**[Individual review commits](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commits/review-kl-4.19.236/)** · **[Complete OEM-to-KL diff](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/compare/review-oem-4.19.191...review-kl-4.19.236)** · **[Original development record](DEVELOPMENT_HISTORY.md)**

The review chain starts from the exact official Realme Android T 4.19.191 input tree and reconstructs the actual final source in logical steps. The OEM input is the pinned source used for this build, not independently proven to be the exact source for the shipped F.11 binary. The final review tag must have exactly the same tree SHA as the verified source snapshot: `a25c091fa51e10423a6be0e64dd10a63400a7cf3`.

## Review stages

1. Exact OEM kernel input snapshot (official commit and tree recorded).
2. OEM scheduler locking and memory reclaim compatibility ports.
3. OEM MMC host layout compatibility.
4. Linux 4.19.236 merge with F.11 conflict and ABI resolutions; exact CI delta verified.
5. Matching official OEM vendor source; then vendor compatibility patches.
6. KernelSU Next source; then legacy seccomp layout patch.
7. Portable driver links and vendor layout.
8. KernelSU build-time backports and version compatibility.
9. Final config, certificate, build instructions and remaining verified source differences.

These are **reconstructed review commits**, not backdated original commits or a claim of a linear upstream cherry-pick history. The original stable integration was a synthetic tree merge with explicit conflict resolvers. The upstream [stable changes](https://github.com/gregkh/linux/compare/v4.19.191...v4.19.236) are separately available from their original authors. The actual donor ports came from official Realme 11 MT6833 kernel and vendor source; see [NOTICES.md](NOTICES.md). All upstream copyright notices and original attribution are preserved.

## Local review

GitHub's large compare view may truncate file lists. For the complete diff, clone the repository and use:

```sh
git diff --stat review-oem-4.19.191 review-kl-4.19.236
git diff --binary --full-index review-oem-4.19.191 review-kl-4.19.236 > kl-kernel-changes.patch
git log --reverse --format=fuller review-kl-4.19.236
```

Export CI [48601278821](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48601278821) passed compile and 449/449 radio CRC checks. The review chain is checked for tree equality, not rebuilt separately. Fresh phone and direct ROM testing, independent binary identity and complete redistribution review remain pending.
