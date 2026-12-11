# Original development record

This index records 77 original commits affecting kernel reconstruction inputs and the two build recipes, through the original successful build. Original commit hashes, author dates, author names, co-author names and subjects are preserved. Private session links, email addresses, unrelated files and logs are omitted. These hashes refer to the original mixed private repository; they are not the new review commit hashes. The index includes unsuccessful experiments and later corrections. It is not a claim that each original commit changed or built the final kernel.

| UTC author date | Original commit | Author / co-author | Scope | Original subject |
| --- | --- | --- | --- | --- |
| 2026-12-03T17:31:45Z | `e03c406b0e8e0a3a600aafc4ef7500ca74494619` | KL | kernel build | Add experimental pinned OEM F11 kernel CI build with evidence capture |
| 2026-12-03T17:34:05Z | `b0fbdeb8eace9ec90f006038b6f81cd9564bd46e` | KL | kernel inputs | Add extracted stock kernel configuration and trigger candidate build |
| 2026-12-03T17:41:57Z | `b1f6b738001420077d098706098001887f5e0549` | KL | kernel build | Integrate pinned OEM vendor scheduler source for F11 candidate retest |
| 2026-12-03T18:31:10Z | `0d71bceb7ae2e79533d830dd46f8156432283fa1` | KL | kernel build | Restore OEM klockopt dependency after scheduler retest |
| 2026-12-03T18:43:06Z | `d78565b3eff7f406da39856592f9a6711cf9d9a9` | KL | kernel build | Restore OEM klockopt dependency and inventory unresolved Kconfig includes |
| 2026-12-03T18:53:32Z | `533cebd6db506701d773ff91ef0e891fa1f3c07a` | KL | kernel build | Build 6: restore OEM vendor layout and validate all tracked vendor symlinks |
| 2026-12-03T18:57:21Z | `3010fec7b5f04d51e6ace79b8bb9e20d6a32aa7f` | KL | kernel build | Fix OEM vendor link resolution using exact pinned source paths; retain strict preflight |
| 2026-12-04T02:21:01Z | `847e3c0aad58502ab4d3d4b7cb947a6913da9532` | KL | kernel inputs, kernel build | Restore F.11 MT6833 charging and SCP header paths in standalone Kbuild |
| 2026-12-04T05:46:17Z | `cdca8f65535c304b96217ad0517bde2dd99461d5` | KL | kernel inputs | Match F.11 config to running stock kernel |
| 2026-12-04T07:19:12Z | `95fdcf639743aec46685c4d1afc91b465ff24853` | KL | kernel inputs, kernel build | Add KernelSU Next to experimental F.11 candidate |
| 2026-12-04T07:57:53Z | `6e6c8097d5bb20671c184d48afce69466ab94429` | KL | kernel build | Fix KernelSU build integration and add verification |
| 2026-12-04T07:59:42Z | `fee0f2c630e1cd61868568ff753fe16e31b234bf` | KL | kernel build | Start Build 12 with KernelSU verification |
| 2026-12-04T08:03:58Z | `27f183eb1e93b489ef291a9d4055970c8ee3b574` | KL | kernel build | Start Build 13 retry for KernelSU candidate |
| 2026-12-04T08:11:12Z | `bf448b36c897f997e20a6b053e4a2e6918feabe0` | KL | kernel build | Fix Build 13 workflow YAML syntax |
| 2026-12-04T08:40:26Z | `95784300eab1492798ca9c732c7d293f08bed22c` | KL | kernel build | Use KernelSU-Next legacy driver for non-GKI 4.19 |
| 2026-12-04T09:56:05Z | `617283611c7cfc013a49eea05a196bdacf52e3d3` | KL | kernel inputs | Enable KernelSU legacy kprobe hook and preserve stock tethering config |
| 2026-12-04T09:56:15Z | `8a62ab7ccc4b0073955ce35ee3225bdcf32b6141` | KL | kernel build | Verify legacy KernelSU hook and hotspot NAT kernel options |
| 2026-12-04T10:01:54Z | `3d4a651158d9518c38bf4c93b0891e63509b6b64` | KL | kernel build | Fix workflow syntax and preserve hotspot checks |
| 2026-12-04T10:34:25Z | `df5d86a62b986f6467f611b9db0809e15757421a` | KL | kernel build | Fix KernelSU legacy umount for Linux 4.19 |
| 2026-12-04T10:41:00Z | `78f917a108bca6be7674c4f2fc6bfa42ee6c0c6a` | KL | kernel build | Patch KernelSU after symlink creation |
| 2026-12-04T11:17:22Z | `0a55e4f81e9466e31d92b73345d158912c88e306` | KL | kernel build | Disable unavailable ksys_umount on vendor 4.19 |
| 2026-12-04T12:19:12Z | `2f694c1c3ed49d44b87451db926a7efac2541e37` | KL | kernel build | Use full KernelSU legacy history for matching manager version |
| 2026-12-04T12:20:46Z | `da20a9465854906ddc5c8f47cf20adfff6e9b10d` | KL | kernel build | Pin KernelSU legacy driver to manager version 33294 |
| 2026-12-04T12:21:56Z | `f5023d34fe760b9fd2e39d56507e57ad538c49b6` | KL | kernel build | Keep full-history legacy KernelSU version |
| 2026-12-04T12:30:02Z | `c65856c0d057982f86008616bd9a419f91e2f2d6` | KL | kernel build | Allow stock vendor Wi-Fi and Bluetooth modules |
| 2026-12-04T13:26:29Z | `70c5efb87acb765100312b509755ef868d58e8cd` | KL | kernel build | Disable module CRC checks for stock connectivity modules |
| 2026-12-04T14:10:59Z | `0dcfc8213b0af573793e109b5389a92f1427f2d4` | KL | kernel inputs, kernel build | Restore F.11 radio module validation and add APatch profile controls |
| 2026-12-04T14:35:48Z | `fb557957dd259ef9ebf70dfc60f7562f4529842e` | KL | kernel inputs, kernel build | Fix F11 radio ABI measurement using Kbuild Module.symvers; retain strict gate |
| 2026-12-04T16:06:13Z | `675d61cecd9bd5e0163b23c391f3de5c7e99a1b8` | KL | kernel inputs, kernel build | Restore F11 stock config and isolate radio ABI baseline after build 28 |
| 2026-12-05T09:37:39Z | `c1834385ca38c13b2aada1b41aa348841ed3b35a` | KL | kernel inputs, kernel build | Port OEM locking and memory reclaim features onto RMX3241 KSU candidate |
| 2026-12-05T09:45:06Z | `180cfa2a5c76242df745d9162d0f03f2539293ff` | KL | kernel inputs | Remove donor-only multigenerational LRU calls from F11 look-around port |
| 2026-12-05T10:16:32Z | `6796ffd9a42bfb6e8fe9a43706492ba0bd45bfd7` | KL | kernel build | Capture full-build radio ABI inputs at both Kbuild stages |
| 2026-12-05T11:06:22Z | `3193a10a33eb394de5d528972468c3742d891f59` | KL | kernel inputs, kernel build | Keep stock F11 seccomp layout intact during legacy KSU compilation |
| 2026-12-05T11:30:28Z | `d7d354189707e3edad5a7e9949305a89463ab2fb` | KL | kernel inputs, kernel build | Restore OEM MMC host operations layout for stock SDIO drivers |
| 2026-12-05T15:59:12Z | `dc0078cdc77368f2f181750eb256d566bb016621` | KL | kernel build | Build KL-Kernel with BBR and WireGuard and preserve F11 radio ABI checks |
| 2026-12-06T12:17:42Z | `c48c1e81b29a9595c8e9f966667653f00cf6f7d9` | KL | kernel build | Brand F11 kernel release as KL-Kernel and gate generated release in CI |
| 2026-12-06T12:19:12Z | `f19f9f48c04d41291cceb50ed1ad395725ee292c` | KL | kernel build | Fix malformed branding workflow replacement and restart F11 CI |
| 2026-12-06T12:34:35Z | `dac6dd4b6abec566e472f54b55f338e17be3a439` | KL | kernel build | Isolate F11 download stages, retry pinned fetches and preserve failure evidence |
| 2026-12-06T12:43:58Z | `99dd0228d7207b99507892030f457d82561d8212` | KL | kernel build | Cache exact F11 Clang toolchain and add sparse AOSP mirror download fallback |
| 2026-12-06T15:17:45Z | `5fd906957293beb44b5ca9aed5d0ecc07114be7c` | KL | kernel inputs, kernel build | Gate kernel builds on Android Binder, BPF, seccomp and memory primitives |
| 2026-12-06T15:21:15Z | `bfb443beeefd1cda00b96767c5e2d7e010758675` | KL | kernel inputs | Add official AOSP legacy kernel configuration comparison utility |
| 2026-12-06T15:24:01Z | `1cf9798552e190b1cdd19437499840007b9c6cb4` | KL | kernel inputs, kernel build | Add isolated real upstream 4.19.236 stable patch integration candidate with strict radio ABI gate |
| 2026-12-06T15:33:45Z | `70e3284df7a70de65f2e6980eb2d489e67af01ba` | KL | kernel inputs | Adapt upstream mutex waiter flag cleanup to OEM early-kill path with strict semantic guard |
| 2026-12-06T16:07:42Z | `517aebee871a7b6659acff52788585d746707b38` | KL | kernel inputs | Integrate all four upstream mutex backport files preserving OEM scheduler hooks |
| 2026-12-06T16:11:45Z | `75892c0d07da737dde727db2bc064966163daf63` | KL | kernel inputs | Adapt hugetlb hash cleanup to OEM preexisting sizeof correction |
| 2026-12-06T17:53:33Z | `79e6cab2e56ac658b55bf9acf709919cdf660944` | KL | kernel inputs | Fix hugetlb backport guard for traditional stable queue patch headers; preserve exact OEM hash fix |
| 2026-12-06T17:59:19Z | `017d7fb90b70a08659d54d2632e84fe5601accc0` | KL | kernel inputs | Scope hugetlb signature guard to exact function and validate both definitions |
| 2026-12-06T18:12:19Z | `d36bc5309fa4be54c607fb72591b8e5b016cd285` | KL | kernel inputs | Backport CDC NCM link speed fields using OEM Android KABI reserve |
| 2026-12-06T18:19:59Z | `25f33e65ba9ba771bc67858c1a766eb1b28e0081` | KL | kernel inputs, kernel build | Fix stable patch hunk parsing, preserve conflict context and add independent native Android 18 source/BSP preflight |
| 2026-12-06T18:23:49Z | `c10e715999ef84471e7e1a0a8c0630000472625e` | KL | kernel inputs | Apply host-replayed wireless key index backport preserving OEM beacon protection |
| 2026-12-06T18:26:40Z | `b301db234b97a7c333a65ec57a5da3c48a3a9f70` | KL | kernel inputs | Adapt workqueue watchdog patch context for OEM scheduler hook; host replay verified |
| 2026-12-06T18:30:26Z | `6463b8f75dfd3a3fee37f119b65b3d1e4130e385` | KL | kernel inputs | Recognize fully integrated upstream patches by complete reverse check and record hashes |
| 2026-12-07T02:30:41Z | `4596ccd3b37fadc1597477f1597d0c458d385f28` | KL | kernel inputs | Adapt SLUB diagnostic backport context to preserve OEM WARN_ON behavior |
| 2026-12-07T03:28:04Z | `72bb7dee7bbf4c20619b5a84503a7d44868f4526` | KL | kernel inputs | Adapt 4.19.197 rmap callback backport while retaining OEM target VMA and reclaim hooks |
| 2026-12-07T03:45:56Z | `985c792393c69bdd1d78ebd9311c3afc26d70fa7` | KL | kernel inputs, kernel build, stable merge | Restore KernelSU unmount implementation and inventory stable merge conflicts in parallel |
| 2026-12-07T05:42:50Z | `77405075514d3201b26b5bb94a357c21b1b350b0` | KL | kernel build | Run KernelSU source-mutating Kbuild before core compilation to prevent path_umount link race |
| 2026-12-07T05:47:14Z | `f1af00be75ee1a5503108ca0ac5a57abbd22504e` | KL | kernel build | Prepare KernelSU through parent Kbuild directory instead of nonexistent feature Makefile |
| 2026-12-07T05:50:50Z | `c8ae789fdbd9ea87a12974cacd994fd53a0163e3` | KL | kernel build | Generate SELinux flask and permission headers before early KernelSU compilation |
| 2026-12-07T05:54:59Z | `9b29bbbaf28ac0009b3264a27d49337073028ee7` | KL | kernel build | Invoke OEM SELinux host header generator directly before early KSU build |
| 2026-12-07T07:37:10Z | `428cc6bad570852d8b7ceba6c7ce9b32771c6bc4` | KL | kernel inputs, stable merge | Resolve first 20 stable236 merge paths against hash-pinned CI preimages |
| 2026-12-07T08:28:28Z | `9bd280487caa8249754f5739342609e63a931e58` | KL | kernel inputs, stable merge | Stage four more stable236 merge candidates with exact preimage checks |
| 2026-12-07T10:33:12Z | `2b762ec86cd0a8f305a4819b8b50699ee456fbca` | KL | kernel inputs, stable merge | Replay panel, MMC and SCTP merge resolutions with exact source guards |
| 2026-12-07T11:52:12Z | `ad80de6d3ea647c4351eb7872c30c0bb3fd361e0` | KL | kernel inputs, kernel build, stable merge | Resolve remaining stable236 candidates and gate experimental compilation on exact merged tree |
| 2026-12-07T12:19:19Z | `4e661ccfa96c258bbb3e2070c9bbd50e1b2619ee` | KL | kernel inputs, stable merge | Repair merged ASoC lock balance and missing virtio protocol helper with KABI slot |
| 2026-12-07T14:07:53Z | `2b4fe8150201b9d35821f4351c22dce9c48c4c47` | KL | kernel inputs | Correct audio replay: retain existing debugfs unlock and remove only duplicate stop unlock |
| 2026-12-07T16:54:18Z | `bbdf4a0584365af367574cdab4f0524a571f76be` | KL | kernel inputs | Diagnose stable236 radio CRC drift from pinned baseline and candidate genksyms records |
| 2026-12-07T16:55:56Z | `0d8fd8139df79a2580cef171fafc115ef05350f1` | KL | kernel inputs, stable merge | Preserve timerqueue OEM binary layout with cached-root overlay and compile-time offset checks |
| 2026-12-08T03:31:32Z | `55c2d9aa416a4cc6f4538142647bbd8aea071723` | KL | kernel inputs, stable merge | Preserve device ABI by allocating upstream MSI lock in OEM KABI reserve |
| 2026-12-08T04:13:40Z | `52b7072cb168dcd04d72855fa71cdfcd992bc3df` | KL | kernel inputs, stable merge | Preserve OEM socket and packet_type ABI using reserved slots for upstream fields |
| 2026-12-08T06:30:14Z | `1be021f0fccf76ecf7de3934727348c5c9640259` | KL | kernel inputs | Rank remaining radio import type changes using latest compiled evidence |
| 2026-12-08T06:31:40Z | `800e745d80d00688fc9d9d08e11979e6fda5b8da` | KL | kernel inputs, kernel build, stable merge | Capture radio export defining-unit symtypes and actual DWARF layouts before strict ABI gate |
| 2026-12-08T08:26:58Z | `b270161d14784206db46ccc8c4fc8986048a00f0` | KL | kernel inputs | Preserve OEM BDI ABI with guarded private stable-name allocation |
| 2026-12-08T09:19:30Z | `73e9cb325210cdfd2de648039404623fdba65269` | KL | kernel inputs | Restore F11 perf context offsets using verified padding with layout assertions |
| 2026-12-08T09:53:03Z | `b5073151678ad8ccce1640d1bd9b4b532b11e021` | KL | kernel inputs | Preserve Qdisc and Qdisc_ops layouts with shared MQ TX queue handling |
| 2026-12-08T10:57:55Z | `41b8f97a8953014b144c2d5fc5a2f6d9eb3d82b0` | KL | kernel inputs | Fix MQ body guard for terminal endif without newline |
| 2026-12-08T12:27:12Z | `36ad0d2e5710a874c918dadf26d92eae7b9beb2c` | Claude; Co-Authored-By: Claude Sonnet 5.5 | kernel inputs, stable merge | Include lwtunnel.h from ip.h only when CONFIG_LWTUNNEL is built |
| 2026-12-08T12:27:34Z | `d7583b0fc62c6bbe5569a1e6e6f85e45771615a9` | Claude; Co-Authored-By: Claude Sonnet 5.5 | kernel inputs, stable merge | Keep OEM in_device layout using arm64 byte cmpxchg for IGMP ifc count |

The exact final source snapshot is `7a92554a2c701df235eb092c88c2b4924607a590`. See [REVIEW.md](REVIEW.md) for separate, newly reconstructed commits showing actual source changes from the OEM input. They use current reconstruction dates and are not the original incremental development history.
