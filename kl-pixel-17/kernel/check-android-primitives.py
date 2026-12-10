#!/usr/bin/env python3
"""Check required legacy Android kernel primitives; not an Android boot certification."""
import sys
from pathlib import Path

REQUIRED = ("ANDROID_BINDER_IPC", "ANDROID_BINDERFS", "SECCOMP",
            "SECCOMP_FILTER", "SECURITY_SELINUX", "CGROUPS", "MEMCG",
            "CGROUP_BPF", "BPF", "BPF_SYSCALL", "PSI", "COMPAT",
            "EPOLL", "EVENTFD", "FUTEX", "INOTIFY_USER", "TMPFS")
def check(config):
    values = dict(line.split("=", 1) for line in config.splitlines()
                  if line.startswith("CONFIG_") and "=" in line)
    missing = []
    for key in REQUIRED:
        if values.get("CONFIG_" + key) != "y":
            missing.append(key)
    if values.get("CONFIG_ANDROID_BINDER_DEVICES") != '"binder,hwbinder,vndbinder"':
        missing.append("ANDROID_BINDER_DEVICES")
    return missing

if __name__ == "__main__":
    missing = check(Path(sys.argv[1]).read_text())
    print("FAIL: " + ", ".join(missing) if missing else
          "PASS: legacy Android kernel primitives (not version compatibility)")
    print("Android 11–18 VINTF, BPF loader, syscall semantics and device boot: NOT TESTED")
    sys.exit(bool(missing))
