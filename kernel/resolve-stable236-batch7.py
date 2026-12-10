#!/usr/bin/env python3
"""Keep the upstream MSI serialization without shifting OEM device fields."""
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
name = "include/linux/device.h"
p = root / name
def git(*args):
    return subprocess.check_output(["git", "-C", str(root), *args])
def device_struct(data):
    start = data.index(b"struct device {\n")
    end = data.index(b"\n};", start) + 3
    return data[start:end]
def once(data, old, new):
    if data.count(old) != 1:
        raise ValueError(f"unexpected context: {old!r}")
    return data.replace(old,new)

legacy = device_struct(git("show","oem:"+name))
upstream_old = device_struct(git("show","v4.19.191:"+name))
upstream_new = device_struct(git("show","v4.19.236:"+name))
anchor = b"#ifdef CONFIG_GENERIC_MSI_IRQ\n\tstruct list_head\tmsi_list;\n#endif"
inserted = b"#ifdef CONFIG_GENERIC_MSI_IRQ\n\traw_spinlock_t\t\tmsi_lock;\n\tstruct list_head\tmsi_list;\n#endif"
if once(upstream_old,anchor,inserted) != upstream_new:
    raise ValueError("unexpected upstream device changes")
data = p.read_bytes()
merged = device_struct(data)
if once(legacy,anchor,inserted) != merged:
    raise ValueError("merged device differs from OEM plus verified MSI lock")
# The OEM macro preserves the reserved slot's size and alignment via
# compiler assertions and retains the legacy genksyms declaration.
slot = b"\tANDROID_KABI_RESERVE(1);"
replacement = b"""#ifdef CONFIG_GENERIC_MSI_IRQ
	ANDROID_KABI_USE(1, raw_spinlock_t msi_lock);
#else
	ANDROID_KABI_RESERVE(1);
#endif"""
fixed = once(legacy,slot,replacement)
p.write_bytes(once(data,merged,fixed))
git("add","--",name)
print("MSI lock moved into OEM reserved slot 1; compile/ABI/runtime verification pending")
