#!/usr/bin/env python3
"""Offline IMG packer for the exact RMX3241 F.11 release template."""
import argparse
import hashlib
import json
import struct
import zlib
from pathlib import Path

TEMPLATE_SHA = "45bd4456e1ade35bf231ee30166f0c80f16fa9769c1a6e83892588ad6b1700f5"
ORIGINAL_KERNEL_SHA = "48f6b50528c0c211dd4b69c16234f2f4de58cd4adb3efed61ab9534cc33ec243"
RELEASE = b"Linux version 4.19.236-KL-Kernel+ "
PAGE = 2048
LIMIT = 33554432

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def boot_id(parts):
    h = hashlib.sha1()
    for part in parts:
        h.update(part)
        h.update(struct.pack("<I", len(part)))
    return h.digest() + bytes(12)

def parse(data):
    need(PAGE <= len(data) <= LIMIT and data[:8] == b"ANDROID!", "bad boot image")
    u32 = lambda n: struct.unpack_from("<I", data, n)[0]
    need(u32(36) == PAGE and u32(40) == 2 and u32(1644) == 1660, "unsupported v2 geometry")
    need(u32(24) == 0 and u32(1632) == 0 and struct.unpack_from("<Q", data, 1636)[0] == 0, "unexpected second/DTBO")
    sizes = [u32(n) for n in (8, 16, 24, 1632, 1648)]
    need(all(sizes[i] > 0 for i in (0, 1, 4)), "missing payload")
    offset = PAGE
    parts = []
    for size in sizes:
        end = offset + ((size + PAGE - 1) // PAGE) * PAGE
        need(end <= len(data), "truncated payload")
        need(not any(data[offset + size:end]), "nonzero padding")
        parts.append(data[offset:offset + size])
        offset = end
    need(offset == len(data), "trailing payload/AVB not supported")
    need(data[576:608] == boot_id(parts), "boot ID mismatch")
    return parts

def validate_kernel(kernel):
    need(0 < len(kernel) <= LIMIT, "kernel length")
    d = zlib.decompressobj(31)
    raw = d.decompress(kernel, 128 * 1024 * 1024)
    need(d.eof and not d.unused_data and not d.unconsumed_tail, "invalid gzip stream")
    need(raw[56:60] == b"ARM\x64" and RELEASE in raw, "unexpected arm64 kernel/version")

def template_parts(template):
    need(len(template) == 20756480 and sha(template) == TEMPLATE_SHA, "untrusted template")
    parts = parse(template)
    need(sha(parts[0]) == ORIGINAL_KERNEL_SHA, "unexpected reference kernel")
    validate_kernel(parts[0])
    return parts

def repack(template, kernel):
    old = template_parts(template)
    validate_kernel(kernel)
    parts = [kernel, *old[1:]]
    hdr = bytearray(template[:PAGE])
    struct.pack_into("<I", hdr, 8, len(kernel))
    hdr[576:608] = boot_id(parts)
    result = bytes(hdr) + b"".join(p + bytes((-len(p)) % PAGE) for p in parts)
    need(len(result) <= LIMIT and parse(result) == parts, "repack verification failed")
    need(result[:8] + result[12:576] + result[608:PAGE] ==
         template[:8] + template[12:576] + template[608:PAGE], "unexpected header change")
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--template", required=True, type=Path)
    p.add_argument("--kernel", type=Path)
    p.add_argument("--kernel-sha256")
    p.add_argument("--abi-report", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--reference-test", action="store_true")
    a = p.parse_args()
    template = a.template.read_bytes()
    old = template_parts(template)
    need(repack(template, old[0]) == template, "reference roundtrip failed")
    if a.reference_test:
        print(json.dumps({"reference_roundtrip": "PASS", "boot_sha256": sha(template),
                          "kernel_sha256": sha(old[0])}, indent=2))
        return
    need(a.kernel and a.kernel_sha256 and a.abi_report and a.output, "missing candidate arguments")
    need(a.abi_report.read_text().strip() == "449/449 stock kernel import CRCs match", "ABI gate failed")
    kernel = a.kernel.read_bytes()
    need(sha(kernel) == a.kernel_sha256, "candidate kernel digest mismatch")
    result = repack(template, kernel)
    with a.output.open("xb") as out:
        out.write(result)
    print(json.dumps({"status": "EXPERIMENTAL_NOT_PHONE_TESTED", "reference_roundtrip": "PASS",
                      "boot_bytes": len(result), "boot_sha256": sha(result),
                      "kernel_sha256": sha(kernel), "ramdisk_sha256": sha(old[1]),
                      "dtb_sha256": sha(old[4])}, indent=2))

if __name__ == "__main__":
    main()
