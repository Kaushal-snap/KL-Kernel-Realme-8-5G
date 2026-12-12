# Kernel configuration and development gates

Supported target: RMX3241, F.11, ARM64, 4.19.236. Canonical configuration: arch/arm64/configs/kl_kernel_f11_defconfig. Build via kl-kernel-build/build.sh with the pinned Clang toolchain.

Required build gates: CONFIG_MODVERSIONS, CONFIG_MODULE_SIG, CONFIG_MODULE_SIG_FORCE, CONFIG_SECURITY_SELINUX and CONFIG_THERMAL enabled; strict 449/449 radio ABI. Preserve matching OEM public signing certificate, charging safeguards and stock backups. A CRC match is not proof of struct layout, module loading, hardware or security correctness.

For any new feature, record the source commit, exact defconfig diff, compiler, raw kernel and module hashes, CI logs, ABI result, and separate physical testing. Do not change CPU/GPU clocks, thermal/charging thresholds or root defaults without a reviewed device-specific patch and owner approval. Performance/battery changes require repeatable baseline and workload measurements, not claims based on compilation.

## Upgrade and security review
The separate read-only inventory compares original Linux v4.19.236 with pinned v4.19.325 (a67e7cdde7cc7984ae24c3c81a70dc1aa34424b1). It records original patches and explicit CVE mentions, not a complete CVE audit. Review OEM backports, Android/vendor deltas, applicable fixes, ABI/layout and conflicts before applying patches in an experimental branch. 4.19 is a legacy baseline. Do not claim security support or release a new kernel until tests pass.

## Reproducibility
Same-run two clean builds passed with one ephemeral signing key in CI 48726509539. Cross-run identity requires same authorized private signing input, compiler, host tool versions and metadata. Never commit, upload or log a private key; use a protected local signing environment. Do not disable signing. Original IMG identity remains unverified.

## Repository settings
Owner UI: Settings > Rules > Rulesets (or Branches): require pull request and successful KL-Kernel clean-clone build on main; restrict deletion and force pushes; retain emergency owner access. Add accurate description and topics in About. No admin settings mutation is performed by this source batch.
