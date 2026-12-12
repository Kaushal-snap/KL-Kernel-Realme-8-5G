# Upstream provenance and maintenance
2026-12-12 IST | CI 48945981354 PASS; remote publication verified. Linux v4.19.236: 805,695 reachable commits; OEM Android T: 811,777 reachable commits; stable v4.19.191..v4.19.236: 3,162 original commits. Counts overlap. Final integrated commit 89412945d8068d63270fbcc8a1de52609bd102b0, exact review tree a25c091fa51e10423a6be0e64dd10a63400a7cf3. Strict 449/449 radio ABI, module signature enforcement, SELinux and thermal gates PASS (CI). Physical boot of newly compiled binary NOT TESTED. Evidence: https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48945981354/artifacts/16606745896 . Drive backup: https://drive.google.com/file/d/1C1SlRHkSYaLzuAAHZZ9Xw0UzIG7WQnyU/view SHA256 f54d56d86c30b5c647fd2211f8f22d9b0ab2ba207ab832ce86c1f860ed76a4e5 (remote metadata verified).

Original pinned commits (independent of branch names):
- upstream/linux-4.19.236: 67aefbfee14b1f29cb4529911aef7322899ecc8b
- upstream/realme-android-t: 67969d76c14a5f567f31857beac6af2a98281318
- kl-kernel-upstream: 003c64cbf249d259bc30d5028ac5dd2dd97dc9d7, verified exact KL tree including component ancestry.

The OEM history and Linux stable range retain original SHA, authors, messages and graph. KL downstream commits are retrospective logical reconstruction, not recovered original individual development commits. See DEVELOPMENT_HISTORY.md for historical work. Old snapshot review commit IDs and existing tags are preserved for audit; redundant branches may be retired after reachability verification. The prior synthetic merge and missing archival stable236.patch manifest failure are documented in [the import workflow checkpoint](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/blob/5d9b7d910d4f28ee5b93d9bc896d53dd467f2bcb/UPSTREAM_HISTORY.md).

Finalization batch: fetch all reachable ancestors of pinned vendor and KernelSU Next, attach them with an explicit provenance-only merge, retain unchanged exact KL source and existing public history; only promote tested candidate by non-force fast-forward if main remains unchanged. The new full-history source tag and release link were published after successful CI. No stable IMG, APK, old tag or kernel protection change. Historical review manifest remains as archival evidence; maintained main already has corrected live manifest.

Pending: actual release binary identity; independently reproduced builds across environments with an authorized persistent signing key; GPL corresponding-source and third-party license review; actual ROM/device tests; repository settings requiring admin UI. No private signing keys or private development logs are published.

## Finalization result — 2026-12-12 IST

CI [48959676453](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48959676453) SUCCESS. Main 198356f710127370e68b5d133425ebaedbf51ef3, tree d00d6ec9c562139a79397d2a2c5ffc8c7bcae254. All pinned original Linux/OEM/vendor/KernelSU Next ancestors present, original vendor history 2 commits and KernelSU Next history 3,038 commits, exact reviewed KL tree a25c091fa51e10423a6be0e64dd10a63400a7cf3 at 003c64cbf249d259bc30d5028ac5dd2dd97dc9d7. 449/449 radio ABI and security config gates PASS. Release assets/status unchanged; new tag v1.0-img-rc1-source-full-history points to tested main. Security inventory 8,142 upstream commits from v4.19.236 to v4.19.325, no patches applied. [Build evidence](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48959676453/artifacts/16611676735) and [inventory](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48959676453/artifacts/16610732518).

## Branch consolidation

Retain main (default, complete source and tooling), stock-oem (original Realme commit 67969d76c14a5f567f31857beac6af2a98281318), and kl-kernel-upstream (exact reviewed kernel tree and existing shared review URL). Keep all existing release/review tags immutable. Before retiring redundant refs, verify every previous tip is reachable from a single archive tag `archive/branch-history-2026-12-12`; no force-push or kernel change. Branch list prior to consolidation:

| Branch | Commit |
| --- | --- |
| development/full-history | `198356f710127370e68b5d133425ebaedbf51ef3` |
| kl-kernel | `2e62e0d373b766a30c5bbbd7644dc852a422dacc` |
| kl-kernel-detailed | `0e8a5217b23084543d04e68a6888dc3090556754` |
| kl-kernel-upstream | `003c64cbf249d259bc30d5028ac5dd2dd97dc9d7` |
| main | `198356f710127370e68b5d133425ebaedbf51ef3` |
| maintenance/finalize-history | `d5d1c3862aaaa6fc7ec13d88c966f4395fd6a73a` |
| maintenance/import-upstream-history | `5d9b7d910d4f28ee5b93d9bc896d53dd467f2bcb` |
| maintenance/release-build | `5796213f20166ad98b2055b4d6a0ec4786418051` |
| maintenance/reproducible-img | `ba6189c47de74976f7efa99cb47f6e4f3ff62255` |
| stock | `762c86a63e0fbc1812c03f92cae5539c9ca62008` |
| upstream/kernelsu-next | `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a` |
| upstream/linux-4.19.236 | `67aefbfee14b1f29cb4529911aef7322899ecc8b` |
| upstream/realme-android-t | `67969d76c14a5f567f31857beac6af2a98281318` |
| upstream/realme-vendor-android-t | `cf1d62192c06bd2ff3729386acda1020db371074` |

The archive is a provenance-only merge, not an original development commit sequence. The earlier subsystem review remains available by its exact commit ID. Archive and ref retirement are gated by the cleanup CI; final remote branch list must be verified separately.
