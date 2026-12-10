#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Relocate matching vendor and KernelSU sources into a portable tree."""
import os, shutil, subprocess
from pathlib import Path
root = Path("oem").resolve()
vendor = Path("vendor-src/vendor").resolve()
links = []
for row in subprocess.check_output(["git", "-C", str(root), "ls-files", "-s", "-z"]).decode().split("\0"):
    if not row.startswith("120000 "):
        continue
    p = root / row.split("\t", 1)[1]
    if p.is_symlink() and p.resolve().is_relative_to(vendor):
        assert p.exists(), p
        links.append((p, p.resolve().relative_to(vendor)))
assert links and (root / "vendor").is_symlink()
(root / "vendor").unlink()
vendor.rename(root / "vendor")
bridge = root / "vendor/kernel-4.19/drivers"
assert bridge.is_symlink()
bridge.unlink()
bridge.symlink_to("../../drivers")
for p, suffix in links:
    p.unlink()
    p.symlink_to(os.path.relpath(root / "vendor" / suffix, p.parent))
    assert p.exists(), p
assert bridge.resolve() == root / "drivers"
ksu = root / "KernelSU-Next"
assert (ksu / ".git").is_dir()
shutil.rmtree(ksu / ".git")
kbuild = ksu / "kernel/Kbuild"
s = kbuild.read_text()
old = "KSU_VERSION_TAG_FALLBACK := v0.0.1"
assert s.count(old) == 1
# Preserve the original CI's observed KSU version and empty tag.
kbuild.write_text("KSU_VERSION_OVERRIDE ?= 30290\n" + s.replace(old, "KSU_VERSION_TAG_FALLBACK :="))
assert (root / "drivers/kernelsu").resolve() == (ksu / "kernel").resolve()
for d in (root / "vendor", ksu):
    assert not any(d.rglob(".git")), f"Nested Git metadata in {d}"
print(f"Relocated {len(links)} vendor symlinks")
