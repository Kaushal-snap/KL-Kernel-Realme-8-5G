# KL-Kernel — what changed?

**[View all changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/compare/review-oem-4.19.191...review-kl-4.19.236)** · **[Browse individual commits](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commits/review-kl-4.19.236/)** · [Original development record](DEVELOPMENT_HISTORY.md)

Realme 8 5G (RMX3241) · Linux 4.19.191 → 4.19.236 · RUI 4 F.11 target

**[Detailed review branch](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commits/0e8a5217b23084543d04e68a6888dc3090556754/)** — the stable update is split into 390 review commits.

## Changes by topic

Click a change to see its actual Git diff. Start with the category you want to review; there is no need to scroll through the entire history.

| Area | Change | Code diff |
| --- | --- | --- |
| Base | Official Realme Android T kernel input | [OEM source tree](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/tree/762c86a63e0fbc1812c03f92cae5539c9ca62008) |
| Kernel update | Linux 4.19.236 and F.11 merge/ABI resolutions | **[Detailed stable changes](STABLE_REVIEW.md)** |
| CPU / memory | OEM locking and memory reclaim ports | [View changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/a378b08cba7c64c49a61a31cc7af307ab0d49ca5) |
| Storage | Preserve MMC host operations layout | [View changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/e4e0a22270d2a771e76348c86783a8e1dbdf6b96) |
| Vendor | Matching OEM vendor kernel sources | [View import](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/12362a78f37bf8507603d3302490a6c7b2a9529c) |
| Vendor | Scheduler locking compatibility | [View changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/cc0410c312102d8598dea33ec0bfa122829de79c) |
| Sensors | F.11 Kbuild version detection | [View changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/586a765417f7b221fcff109b883e20aa20efbb87) |
| Root | Pinned KernelSU Next source | [View import](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/e8469cdc25f56aed71162a3e91e73cd8a2e3e687) |
| Root | Stock seccomp layout compatibility | [View changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/7d29b51431ca6b70b9fbc85431b4a8ace9ea04fa) |
| Drivers | Driver paths and portable vendor links | [View changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/586d4312100a74baae494e9c48b3b4d3969213ff) |
| Root / build | KernelSU build-time compatibility backports | [View changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/383b24c6f90af1f558005a7170a32673f55690d8) |
| Configuration | Final defconfig and public verification certificate | [View changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/169a96d394e4d615032831beeed404b9b1a5185c) |
| Final source | Remaining build and source differences | [View changes](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/commit/2e62e0d373b766a30c5bbbd7644dc852a422dacc) |

## Verification

| Check | Result |
| --- | --- |
| OEM baseline tree | Exact match to official input |
| Final review tree | Exact match to verified source export |
| Source-export compilation | PASS |
| Stock radio import CRCs | 449/449 match |
| Current IMG on RUI 4 F.11 | Stable / all features working (owner report) |
| Independent phone / direct ROM validation | NOT TESTED |

[Review reconstruction CI](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48714567027) · [Source-export build CI](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48601278821)

## Provenance and limitations

The 13 review commits are reconstructed source stages, not backdated original commits. Original author/commit records (77 kernel-input and build-recipe commits) are indexed separately in [DEVELOPMENT_HISTORY.md](DEVELOPMENT_HISTORY.md). Linux stable integration was a synthetic tree merge, not a linear upstream cherry-pick history. See [upstream stable commits](https://github.com/gregkh/linux/compare/v4.19.191...v4.19.236), [pinned sources](SOURCE.md) and [credits](NOTICES.md). The actual OEM input is official Realme family source, not independently proven to be the exact shipped F.11 binary source. Review final tree SHA: `a25c091fa51e10423a6be0e64dd10a63400a7cf3`. No kernel code changes were made during review publication. Independent binary identity, direct ROM/rollback validation and distribution review remain pending.

## Complete local diff

GitHub may truncate large diffs. For every changed file and line:

```sh
git clone https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G.git
cd KL-Kernel-Realme-8-5G
git diff --stat review-oem-4.19.191 review-kl-4.19.236
git diff --binary --full-index review-oem-4.19.191 review-kl-4.19.236 > kl-kernel-changes.patch
```
