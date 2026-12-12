# Upstream provenance and maintenance
2026-12-12 IST | CI 48945981354 PASS; remote publication verified. Linux v4.19.236: 805,695 reachable commits; OEM Android T: 811,777 reachable commits; stable v4.19.191..v4.19.236: 3,162 original commits. Counts overlap. Final integrated commit 89412945d8068d63270fbcc8a1de52609bd102b0, exact review tree a25c091fa51e10423a6be0e64dd10a63400a7cf3. Strict 449/449 radio ABI, module signature enforcement, SELinux and thermal gates PASS (CI). Physical boot of newly compiled binary NOT TESTED. Evidence: https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48945981354/artifacts/16606745896 . Drive backup: https://drive.google.com/file/d/1C1SlRHkSYaLzuAAHZZ9Xw0UzIG7WQnyU/view SHA256 f54d56d86c30b5c647fd2211f8f22d9b0ab2ba207ab832ce86c1f860ed76a4e5 (remote metadata verified).

Original branches:
- upstream/linux-4.19.236: 67aefbfee14b1f29cb4529911aef7322899ecc8b
- upstream/realme-android-t: 67969d76c14a5f567f31857beac6af2a98281318
- kl-kernel-upstream: verified exact KL integration; new component ancestry batch may advance it without changing its tree.

The OEM history and Linux stable range retain original SHA, authors, messages and graph. KL downstream commits are retrospective logical reconstruction, not recovered original individual development commits. See DEVELOPMENT_HISTORY.md for historical work. Old snapshot review branches and tags remain immutable for audit. The prior synthetic merge and missing archival stable236.patch manifest failure are documented in maintenance/import-upstream-history/UPSTREAM_HISTORY.md.

Finalization batch: fetch all reachable ancestors of pinned vendor and KernelSU Next, attach them with an explicit provenance-only merge, retain unchanged exact KL source and existing public history; only promote tested candidate by non-force fast-forward if main remains unchanged. New full-history source tag and release link are contingent on CI. No stable IMG, APK, old tag or kernel protection change. Historical review manifest remains as archival evidence; maintained main already has corrected live manifest.

Pending: actual release binary identity; independently reproduced builds across environments with an authorized persistent signing key; GPL corresponding-source and third-party license review; actual ROM/device tests; repository settings requiring admin UI. No private signing keys or private development logs are published.
