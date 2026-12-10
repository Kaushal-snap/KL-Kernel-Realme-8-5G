#!/usr/bin/env python3
"""Keep the OEM struct in_device layout and the upstream IGMP race fix.

Upstream b69dd5b3780a widened mr_ifc_count to u32 only because some
architectures lack 1-byte cmpxchg(). arm64 supports it, so this arm64-only
kernel keeps the OEM u8 member. No genksyms special case.
"""
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
header = "include/linux/inetdevice.h"
source = "net/ipv4/igmp.c"

def git(*args):
    return subprocess.check_output(["git", "-C", str(root), *args])

def once(data, old, new):
    if data.count(old) != 1:
        raise ValueError(f"unexpected context: {old!r}")
    return data.replace(old, new)

for name, blob in ((header, "131f93f8d58727bea801c6771a3b546fa15d47cc"),
                   (source, "15804cfc19a8c8b9f9af710bdd4372e756b623b8")):
    if git("hash-object", str((root / name).resolve())).decode().strip() != blob:
        raise ValueError("Unexpected merged preimage: " + name)
cmpxchg = (root / "arch/arm64/include/asm/cmpxchg.h").read_bytes()
if b"__CMPXCHG_GEN(_mb)" not in cmpxchg or b"case 1:" not in cmpxchg:
    raise ValueError("arm64 byte cmpxchg support not found")

h = once((root / header).read_bytes(), b"\tu32\t\t\tmr_ifc_count;\n",
         b"\tunsigned char\t\tmr_ifc_count;\n")
if h != git("show", "oem:" + header):
    raise ValueError("in_device header differs from pinned OEM")
c = (root / source).read_bytes()
c = once(c, b"\tu32 mr_ifc_count;\n", b"\tu8 mr_ifc_count;\n")
# sysctl_igmp_qrv is an int with no upper bound: saturate, do not truncate.
c = once(c, b"\tWRITE_ONCE(in_dev->mr_ifc_count, in_dev->mr_qrv ?: net->ipv4.sysctl_igmp_qrv);\n",
         b"\tWRITE_ONCE(in_dev->mr_ifc_count,\n"
         b"\t\t   in_dev->mr_qrv ?: min_t(int, net->ipv4.sysctl_igmp_qrv, U8_MAX));\n")
(root / header).write_bytes(h)
(root / source).write_bytes(c)
git("add", "--", header, source)
print("in_device: OEM header restored; byte cmpxchg retained. Compile, CRC and IGMP runtime test pending.")
