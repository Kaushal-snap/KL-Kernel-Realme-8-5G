# Upstream history import

2026-12-12: Requested genuine Linux upstream Git history in the public repository. The existing stock and KL review branches are snapshot-based reconstructed histories. The historical Game merge used shallow fetches and synthetic merge parents; those are not original upstream commits.

This workflow fetches all Git ancestors reachable from the pinned Linux v4.19.236 and OEM Android T commits (not every branch/tag of upstream repositories, nor pre-Git Linux history). It preserves original commit objects, authors, dates, messages and parent topology. The OEM-to-upstream-base bridge and reviewed stable merge are explicitly retrospective integration commits, followed by the existing logical review changes, not invented chronological development or original upstream authorship claims.

Expected final source tree: a25c091fa51e10423a6be0e64dd10a63400a7cf3 (exact kl-kernel review tree). The original upstream v4.19.191 and v4.19.236 commits must be ancestors of the candidate. The actual OEM commit must also be an ancestor. No shallow boundaries or missing objects. CI compile and strict 449/449 radio CRC checks required before final branch publication.

The public import branches are upstream/linux-4.19.236, upstream/realme-android-t and kl-kernel-upstream. Large history transfer uses non-force fast-forward checkpoints. An interrupted transfer may leave a partial upstream branch; only the verified final integration ref is the completed result. Do not merge into main, rewrite published branches, replace release tags, or flash anything. Physical validation is not part of this CI.

Status at commit: workflow prepared; import, compile and publication NOT TESTED until CI completes. Record the resulting commit, original ancestor counts, CI run and evidence artifact after verification.

## CI checkpoint — 2026-12-12 IST

- [Run 48944955984](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48944955984): actual history fetch and integration PASS. Linux v4.19.236 reachable commits: 805,695; original stable range v4.19.191..v4.19.236: 3,162; OEM reachable commits: 811,777 (overlapping histories, do not sum). Candidate 9bc7cc30e1248eae04bc55675244de0d26b5f3ac, exact tree a25c091fa51e10423a6be0e64dd10a63400a7cf3. No missing objects or shallow boundary. Build preparation FAIL because historical manifest lists absent export-kit stable236.patch. Compilation NOT RUN, publication skipped.
- Correction: validate historical manifest against pinned main commit ba6189c47de74976f7efa99cb47f6e4f3ff62255, then check both actual files using its corrected manifest. No candidate tree change and no CRC/security gate bypass. Retry pending. Existing main, release and stock untouched.
