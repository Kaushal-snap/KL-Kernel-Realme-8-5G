# Standalone build and evidence

Build on Linux x86_64 with sufficient disk/RAM, using the pinned Android Clang r383902 and GNU ARM64/ARM32 cross tools. On Ubuntu 22.04:

```sh
sudo apt-get update
sudo apt-get install -y bc bison flex libssl-dev libelf-dev gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi cpio rsync dwarves git python3
git clone --filter=blob:none --no-checkout https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86 ../clang-prebuilt
git -C ../clang-prebuilt sparse-checkout init --cone
git -C ../clang-prebuilt sparse-checkout set clang-r383902
git -C ../clang-prebuilt checkout --detach 252aba16f513a857bc923172f67b0e55e23de35f
test "$(git -C ../clang-prebuilt rev-parse HEAD)" = 252aba16f513a857bc923172f67b0e55e23de35f
export CLANG_DIR="$(realpath ../clang-prebuilt/clang-r383902)"
(cd kl-kernel-build && sha256sum -c SHA256SUMS)
bash kl-kernel-build/build.sh ../kl-kernel-out
```

The script compiles Image.gz and modules and checks stock radio import CRCs against the pinned 449-symbol manifest. Do not use a different compiler or disable ABI/signature checks to make a build pass. Newly generated module signing keys are not OEM private keys; never publish private keys. The pinned OEM public certificate remains in the source.

The historical reconstruction delta `stable236.patch` (SHA-256 `b37f33799972f8acb3ba791844e687763efa0e0060daf423d81aa18aab95c8c8`) belongs to the [historical export recipe](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/tree/1ee21148d8e0c266d96f203a7b23bd83b71c74ac), not the assembled tree. The live manifest covers only files present beside it. See the [original merge delta artifact](https://github.com/Kaushal-snap/KL-Kernel-Realme-8-5G/actions/runs/48601278821) (subject to artifact retention).

Original Image.gz SHA-256: `48f6b50528c0c211dd4b69c16234f2f4de58cd4adb3efed61ab9534cc33ec243`.
Historical reconstructed Image.gz SHA-256: `3373fe11754555d2f77144a94d3ee10e79ce787cba27648fcf67753130050c87`.
They differ; the reason is not established. Record compiler, config, build environment, hashes and ABI output when comparing. Raw Image.gz is not a flashable boot image. The offline packer below passed reference roundtrip and experimental packaging in CI 48726509539; original distributed binary reproduction remains unverified.

## Reproducibility and offline boot packaging

The reproducibility workflow builds the same checkout twice at the same output path with fixed metadata and a single ephemeral module signing key. It compares Image, Image.gz, Module.symvers, public signing certificate and compile configuration. No private key is uploaded. Across separate runs, a different generated signing certificate can change the binary; an authorized persistent signing key and pinned build environment are required for cross-run bit identity. Historical release binary identity remains unproven.

The offline packer verifies the exact existing release IMG SHA-256, Android v2 header and boot ID, original kernel hash and ARM64 gzip format. It proves a byte-for-byte reference roundtrip, then substitutes only the new kernel and recomputes kernel size and boot ID. Ramdisk, DTB and all other header fields are preserved. It rejects trailing data and unexpected layouts; it does not modify AVB or flash any partition. New outputs are experimental CI artifacts, not release assets. Physical testing remains mandatory.

See [configuration and development gates](../KERNEL_CONFIGURATION.md) and [upstream provenance](../UPSTREAM_HISTORY.md). Raw Image.gz artifacts are for engineering validation, not direct flashing.
