# Upstream history import

2026-12-12: Requested genuine Linux upstream Git history in the public repository. The existing stock and KL review branches are snapshot-based reconstructed histories. The historical Game merge used shallow fetches and synthetic merge parents; those are not original upstream commits.

This workflow fetches all Git ancestors reachable from the pinned Linux v4.19.236 and OEM Android T commits (not every branch/tag of upstream repositories, nor pre-Git Linux history). It preserves original commit objects, authors, dates, messages and parent topology. The OEM-to-upstream-base bridge and reviewed stable merge are explicitly retrospective integration commits, followed by the existing logical review changes, not invented chronological development or original upstream authorship claims.

Expected final source tree: a25c091fa51e10423a6be0e64dd10a63400a7cf3 (exact kl-kernel review tree). The original upstream v4.19.191 and v4.19.236 commits must be ancestors of the candidate. The actual OEM commit must also be an ancestor. No shallow boundaries or missing objects. CI compile and strict 449/449 radio CRC checks required before final branch publication.

The public import branches are upstream/linux-4.19.236, upstream/realme-android-t and kl-kernel-upstream. Large history transfer uses non-force fast-forward checkpoints. An interrupted transfer may leave a partial upstream branch; only the verified final integration ref is the completed result. Do not merge into main, rewrite published branches, replace release tags, or flash anything. Physical validation is not part of this CI.

Status at commit: workflow prepared; import, compile and publication NOT TESTED until CI completes. Record the resulting commit, original ancestor counts, CI run and evidence artifact after verification.
