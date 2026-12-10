#!/usr/bin/env python3
"""Export exact stages for independent conflict resolution; no auto-resolution."""
import json
from pathlib import Path
import subprocess
import sys

out = Path(sys.argv[1])
def git(*args):
    return subprocess.check_output(["git", *args])

conflicts = {}
for entry in git("ls-files", "-u", "-z").split(b"\0"):
    if not entry:
        continue
    meta, name = entry.split(b"\t", 1)
    mode, oid, stage = meta.decode().split()
    rel = Path(name.decode())
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError("unsafe Git path")
    dest = out / ("stage-" + stage) / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(git("cat-file", "blob", oid))
    conflicts.setdefault(str(rel), {})[stage] = {"mode": mode, "blob": oid}

blocks = 0
for name in conflicts:
    src = Path(name)
    if src.is_file() and not src.is_symlink():
        data = src.read_bytes()
        dest = out / "conflicted-worktree" / src
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        blocks += sum(line.startswith(b"<<<<<<< ") for line in data.splitlines())

# Clean merges are not automatically semantically correct. Retain their
# exact before/after content for comparison with sequential adaptations.
review = ["kernel/locking/mutex.c", "kernel/locking/mutex.h",
          "kernel/locking/mutex-debug.c", "kernel/locking/mutex-debug.h",
          "mm/hugetlb.c", "kernel/workqueue.c", "mm/slub.c",
          "include/linux/seccomp.h", "include/linux/mmc/host.h"]
for name in review:
    if name in conflicts:
        continue
    for label, rev in [("oem", "HEAD"), ("merged", ":")]:
        spec = rev + ":" + name if rev != ":" else ":" + name
        dest = out / "clean-review" / label / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(git("show", spec))

report = {"status": "UNRESOLVED" if conflicts else "MERGE_CLEAN_NOT_VALIDATED",
          "scope": "synthetic tree merge only",
          "conflicted_files": len(conflicts), "marked_blocks": blocks,
          "stages": conflicts, "compile": "NOT TESTED", "abi": "NOT TESTED",
          "device": "NOT TESTED"}
(out / "merge-report.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k: v for k, v in report.items() if k != "stages"}, indent=2))
