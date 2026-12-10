#!/usr/bin/env bash
# Experimental upstream stable integration. Stop on first conflict.
set -euo pipefail
root=$(realpath "$1")
evidence=$(realpath "$2")
mkdir -p "$evidence"
git init stable-queue
git -C stable-queue fetch --depth=1 https://git.kernel.org/pub/scm/linux/kernel/git/stable/stable-queue.git refs/tags/v4.19.321
git -C stable-queue checkout --detach FETCH_HEAD
git -C stable-queue rev-parse HEAD | tee "$evidence/stable-queue-commit.txt"
grep -Fx 3e54336135c9c1890cfc7d72a6b2dda57e296deb "$evidence/stable-queue-commit.txt"
for version in $(seq 192 236); do
  dir="$PWD/stable-queue/releases/4.19.$version"
  test -s "$dir/series"
  while IFS= read -r patch || [[ -n "$patch" ]]; do
    [[ -n "$patch" && "$patch" != \#* ]] || continue
    printf 'Applying 4.19.%s: %s\n' "$version" "$patch"
    if ! git -C "$root" apply --check "$dir/$patch"; then
      # An OEM tree may already contain the entire stable change. Only accept
      # when every reverse hunk checks cleanly without editing the source.
      # This is a source postimage check, not proof of runtime compatibility.
      if git -C "$root" apply --reverse --check "$dir/$patch" > "$evidence/reverse-check.tmp" 2>&1; then
        digest=$(sha256sum "$dir/$patch" | cut -d' ' -f1)
        printf '%s %s %s\n' "$version" "$patch" "$digest" | tee -a "$evidence/already-integrated.txt"
        echo "PASS: complete reverse patch check; OEM postimage retained"
        rm -f "$evidence/reverse-check.tmp"
        continue
      fi
      rm -f "$evidence/reverse-check.tmp"
      if [[ "$version/$patch" == "192/locking-mutex-clear-mutex_flags-if-wait_list-is-empt.patch" ]]; then
        # Upstream commit 3a010c493271f04578b133de977e0e5dd2848cea.
        # Apply all three unmodified debug/header hunks; adapt only OEM mutex.c.
        git -C "$root" apply --check --exclude=kernel/locking/mutex.c "$dir/$patch"
        python3 - "$root/kernel/locking/mutex.c" "$dir/$patch" <<'PY'
from pathlib import Path
import re
import sys
p, upstream = map(Path, sys.argv[1:])
s = p.read_text()
patch = upstream.read_text()
files = re.findall(r"^diff --git a/(\S+) b/\S+$", patch, re.M)
assert set(files) == {"kernel/locking/mutex.c", "kernel/locking/mutex.h",
                      "kernel/locking/mutex-debug.c", "kernel/locking/mutex-debug.h"}
section = patch.split("diff --git a/kernel/locking/mutex.c b/kernel/locking/mutex.c\n", 1)[1].split("\ndiff --git ", 1)[0]
def changed(sign):
    return [line[1:].strip() for line in section.splitlines()
            if line.startswith(sign) and not line.startswith(sign * 3) and line[1:].strip()]
assert changed("-") == [
    "static void __sched",
    "mutex_remove_waiter(lock, &waiter, current);",
    "if (likely(list_empty(&lock->wait_list)))",
    "__mutex_clear_flag(lock, MUTEX_FLAGS);",
    "mutex_remove_waiter(lock, &waiter, current);"
], "Unexpected mutex.c removals"
assert changed("+") == [
    "static void",
    "static void",
    "__mutex_remove_waiter(struct mutex *lock, struct mutex_waiter *waiter)",
    "{",
    "list_del(&waiter->list);",
    "if (likely(list_empty(&lock->wait_list)))",
    "__mutex_clear_flag(lock, MUTEX_FLAGS);",
    "debug_mutex_remove_waiter(lock, waiter, current);",
    "}",
    "__mutex_remove_waiter(lock, &waiter);",
    "__mutex_remove_waiter(lock, &waiter);"
], "Unexpected mutex.c additions"
def replace_once(old, new):
    global s
    assert s.count(old) == 1, f"OEM anchor mismatch: {old!r}"
    s = s.replace(old, new, 1)
replace_once("static void __sched\n__mutex_add_waiter(", "static void\n__mutex_add_waiter(")
helper = """static void
__mutex_remove_waiter(struct mutex *lock, struct mutex_waiter *waiter)
{
	list_del(&waiter->list);
	if (likely(list_empty(&lock->wait_list)))
		__mutex_clear_flag(lock, MUTEX_FLAGS);

	debug_mutex_remove_waiter(lock, waiter, current);
}

"""
replace_once("/*\n * Give up ownership to a specific task,", helper + "/*\n * Give up ownership to a specific task,")
replace_once("\tmutex_remove_waiter(lock, &waiter, current);\n\tif (likely(list_empty(&lock->wait_list)))\n\t\t__mutex_clear_flag(lock, MUTEX_FLAGS);", "\t__mutex_remove_waiter(lock, &waiter);")
replace_once("err:\n\t__set_current_state(TASK_RUNNING);\n\tmutex_remove_waiter(lock, &waiter, current);\nerr_early_kill:", "err:\n\t__set_current_state(TASK_RUNNING);\n\t__mutex_remove_waiter(lock, &waiter);\nerr_early_kill:")
assert s.count("__mutex_remove_waiter(lock, &waiter);") == 2
p.write_text(s)
PY
        git -C "$root" apply --exclude=kernel/locking/mutex.c "$dir/$patch"
        git -C "$root" diff -- kernel/locking/mutex.c kernel/locking/mutex.h kernel/locking/mutex-debug.c kernel/locking/mutex-debug.h > "$evidence/mutex-adapted.diff"
        echo "PASS: all four mutex backport files integrated; OEM scheduler and early-kill hooks retained"
        continue
      fi
      if [[ "$version/$patch" == "193/hugetlbfs-hugetlb_fault_mutex_hash-cleanup.patch" ]]; then
        git -C "$root" apply --check --exclude=mm/hugetlb.c "$dir/$patch"
        cp "$dir/$patch" "$evidence/hugetlb-upstream.patch"
        cp "$root/mm/hugetlb.c" "$evidence/hugetlb-before.c"
        python3 - "$root/mm/hugetlb.c" "$dir/$patch" <<'PY'
from pathlib import Path
from collections import Counter
import re
import sys
p, upstream = map(Path, sys.argv[1:])
s = p.read_text()
patch = upstream.read_text()
assert "552546366a30d88bd1d6f5efe848b2ab50fd57e5" in patch
# Stable queue may use traditional unified headers rather than diff --git.
headers = list(re.finditer(r"^--- a/([^\s]+)[^\n]*\n\+\+\+ b/([^\s]+)[^\n]*$", patch, re.M))
assert all(m[1] == m[2] for m in headers)
assert {m[1] for m in headers} == {
    "fs/hugetlbfs/inode.c", "include/linux/hugetlb.h", "mm/hugetlb.c", "mm/userfaultfd.c"
}, [m[1] for m in headers]
idx = next(i for i,m in enumerate(headers) if m[1] == "mm/hugetlb.c")
section = patch[headers[idx].end():headers[idx+1].start() if idx+1 < len(headers) else len(patch)]
old_call = "hash = hugetlb_fault_mutex_hash(h, mapping, idx, haddr);"
new_call = "hash = hugetlb_fault_mutex_hash(h, mapping, idx);"
old_sig = "pgoff_t idx, unsigned long address)"
new_sig = "pgoff_t idx)"
old_hash = "hash = jhash2((u32 *)&key, sizeof(key)/sizeof(u32), 0);"
new_hash = "hash = jhash2((u32 *)&key, sizeof(key)/(sizeof(u32)), 0);"
def changes(sign):
    return Counter(x[1:].strip() for x in section.splitlines()
                   if x.startswith(sign) and not x.startswith(sign * 3)
                   and x[1:].strip())
assert changes("-") == Counter({old_call:2, old_sig:2, old_hash:1}), changes("-")
assert changes("+") == Counter({new_call:2, new_sig:2, new_hash:1}), changes("+")
# Exact OEM source has already incorporated the parentheses fix.
assert s.count(new_hash) == 1 and s.count(old_hash) == 0
# Scope the signature check to hugetlb_fault_mutex_hash, not unrelated
# functions that also end in pgoff_t idx).
prefix = "u32 hugetlb_fault_mutex_hash(struct hstate *h, struct address_space *mapping,\n\t\t\t    "
for old,new in ((old_call,new_call),(prefix + old_sig,prefix + new_sig)):
    assert s.count(old) == 2 and s.count(new) == 0, (old, s.count(old), s.count(new))
    s = s.replace(old,new)
    assert s.count(old) == 0 and s.count(new) == 2
p.write_text(s)
PY
        git -C "$root" apply --exclude=mm/hugetlb.c "$dir/$patch"
        git -C "$root" diff -- mm/hugetlb.c fs/hugetlbfs/inode.c include/linux/hugetlb.h mm/userfaultfd.c > "$evidence/hugetlb-adapted.diff"
        echo "PASS: hugetlb hash signature cleanup; OEM sizeof fix preserved"
        continue
      fi
      if [[ "$version/$patch" == "194/net-usb-cdc_ncm-don-t-spew-notifications.patch" ]]; then
        # Upstream de658a195ee23ca6aaffe197d1d2ea040beea0a2.
        # The Android OEM header reserves ABI space immediately after flags.
        # Consume one reserved u64 using the existing Android KABI macro.
        cp "$dir/$patch" "$evidence/usbnet-upstream.patch"
        cp "$root/include/linux/usb/usbnet.h" "$evidence/usbnet-before.h"
        git -C "$root" apply --check --exclude=include/linux/usb/usbnet.h "$dir/$patch"
        python3 - "$root/include/linux/usb/usbnet.h" "$dir/$patch" <<'PY'
from pathlib import Path
import re
import sys
p, upstream = map(Path, sys.argv[1:])
s, patch = p.read_text(), upstream.read_text()
assert "de658a195ee23ca6aaffe197d1d2ea040beea0a2" in patch
headers = list(re.finditer(r"^--- a/([^\s]+)[^\n]*\n\+\+\+ b/([^\s]+)[^\n]*$", patch, re.M))
assert all(m[1] == m[2] for m in headers)
i = next(i for i,m in enumerate(headers) if m[1] == "include/linux/usb/usbnet.h")
section = patch[headers[i].end():headers[i+1].start() if i+1 < len(headers) else len(patch)]
# Read actual hunk bodies by declared line counts, not the mail footer.
removed, added = [], []
lines = iter(section.splitlines())
for line in lines:
    if not line.startswith("@@ "):
        continue
    m = re.match(r"@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@", line)
    assert m, line
    before, after = (int(n) if n is not None else 1 for n in m.groups())
    while before or after:
        line = next(lines)
        if line.startswith(" "):
            before -= 1
            after -= 1
        elif line.startswith("-"):
            before -= 1
            removed.append(line[1:].strip())
        elif line.startswith("+"):
            after -= 1
            added.append(line[1:].strip())
        else:
            assert line.startswith("\\ No newline"), line
        assert before >= 0 and after >= 0
assert not removed, removed
assert len(added) == 2 and all(re.fullmatch(r"u32\s+(rx_speed|tx_speed);\s*/\*.*\*/", x) for x in added), added
assert {x.split(";")[0].split()[-1] for x in added} == {"rx_speed", "tx_speed"}
anchor = "\tANDROID_KABI_RESERVE(1);"
start = s.index("struct usbnet {")
end = s.index("\n};", start)
body = s[start:end]
assert body.count(anchor) == 1 and "rx_speed" not in body and "tx_speed" not in body
assert "#include <linux/android_kabi.h>" in s
body = body.replace(anchor, "\tANDROID_KABI_USE2(1, u32 rx_speed, u32 tx_speed);")
p.write_text(s[:start] + body + s[end:])
PY
        git -C "$root" apply --exclude=include/linux/usb/usbnet.h "$dir/$patch"
        git -C "$root" diff -- include/linux/usb/usbnet.h drivers/net/usb/cdc_ncm.c > "$evidence/usbnet-adapted.diff"
        echo "PASS: CDC NCM speed fields use OEM reserved ABI space"
        continue
      fi
      if [[ "$version/$patch" == "194/nl80211-validate-key-indexes-for-cfg80211_registered.patch" ]]; then
        # Upstream 2d9463083ce92636a1bdd3e30d1236e3e95d859e.
        # The OEM tree already supports beacon protection key IDs 6–7.
        # Keep that feature while applying upstream pairwise/IGTK bounds.
        printf '%s  %s\n' b36a2be6c305f3e102afdb50f9669d0ea74561525f53332e573ae8e71b561d8b "$dir/$patch" | sha256sum -c -
        local_patch="$PWD/kl-pixel-17/kernel/patches/stable194-nl80211-util.patch"
        printf '%s  %s\n' 1e6687e46d596496c5e1b6a6ddd111fe474aec9d978fbb51d56c2902cd8d2ec5 "$local_patch" | sha256sum -c -
        git -C "$root" apply --check --exclude=net/wireless/util.c "$dir/$patch"
        git -C "$root" apply --check "$local_patch"
        git -C "$root" apply --exclude=net/wireless/util.c "$dir/$patch"
        git -C "$root" apply "$local_patch"
        git -C "$root" diff -- net/wireless/util.c net/wireless/core.h net/wireless/nl80211.c > "$evidence/nl80211-adapted.diff"
        echo "PASS: nl80211 bounds validation with OEM beacon protection retained"
        continue
      fi
      if [[ "$version/$patch" == "195/wq-handle-vm-suspension-in-stall-detection.patch" ]]; then
        # Upstream 940d71c6462e8151c78f28e4919aa8882ff2054e.
        # Only adapt the include context and file mode, retaining every change.
        printf '%s  %s\n' d0e297011c64f5fe6e9d9a6448f355ffabdc3035e398141e72d224d6e1d3ee85 "$dir/$patch" | sha256sum -c -
        python3 - "$dir/$patch" "$evidence/workqueue-adapted.patch" <<'PY'
from pathlib import Path
import sys
p, out = map(Path, sys.argv[1:])
s = p.read_text()
s = s[s.index("diff --git "):].split("\n-- \n")[0] + "\n"
old = ' #include "workqueue_internal.h"\n \n'
new = ' #include "workqueue_internal.h"\n #ifdef OPLUS_FEATURE_SCHED_ASSIST\n'
assert s.count(old) == 1 and s.count(" 100644\n") == 1
s = s.replace(old, new, 1).replace(" 100644\n", " 100755\n", 1)
out.write_text(s)
PY
        printf '%s  %s\n' e828d36d517800049d978594fd06a422ef7264b4f33746556098c3dd65aaec2c "$evidence/workqueue-adapted.patch" | sha256sum -c -
        git -C "$root" apply --check "$evidence/workqueue-adapted.patch"
        git -C "$root" apply "$evidence/workqueue-adapted.patch"
        git -C "$root" diff --check -- kernel/workqueue.c
        echo "PASS: workqueue watchdog backport retains OEM scheduler include"
        continue
      fi
      if [[ "$version/$patch" == "196/mm-slub-clarify-verification-reporting.patch" ]]; then
        # Upstream 8669dbab2ae56085c128894b181c2aa50f97e368.
        # OEM uses WARN_ON(1) in the unchanged context, not dump_stack().
        # Preserve that behavior; apply all diagnostic-label changes.
        printf '%s  %s\n' 47c02b10a1da3c361c3bcbcf31bdf8bef1acd8d82edf4480da6128bd26a7977f "$dir/$patch" | sha256sum -c -
        python3 - "$dir/$patch" "$evidence/slub-adapted.patch" <<'PY'
from pathlib import Path
import sys
p, out = map(Path, sys.argv[1:])
s = p.read_text()
old = ' \t\t\t      size_from_object(s) - off);\n \n \tdump_stack();'
new = old.replace('dump_stack();', 'WARN_ON(1);')
assert s.count(old) == 1
out.write_text(s.replace(old, new))
PY
        printf '%s  %s\n' 815516d03f3217f169f78e69a55b29b71d140e93d14ec06165fb05f317d65596 "$evidence/slub-adapted.patch" | sha256sum -c -
        git -C "$root" apply --check "$evidence/slub-adapted.patch"
        git -C "$root" apply "$evidence/slub-adapted.patch"
        git -C "$root" diff -- Documentation/vm/slub.rst mm/slub.c > "$evidence/slub-adapted.diff"
        echo "PASS: SLUB reporting backport retains OEM warning behavior"
        continue
      fi
      if [[ "$version/$patch" == "197/mm-rmap-use-page_not_mapped-in-try_to_unmap.patch" ]]; then
        # Upstream b7e188ec98b1644ff70a6d3624ea16aadc39f5e0.
        # Retain the OEM target_vma argument and reclaim-trylock cleanup.
        printf '%s  %s\n' edbcb377af1bd012110d655e842276a7787533ab60d8d7a742900578042b18db "$dir/$patch" | sha256sum -c -
        local_patch="$PWD/kl-pixel-17/kernel/patches/stable197-rmap.patch"
        printf '%s  %s\n' 2dc686b469016cb229e91319483cbbfbe684d30783b8752e1f5cbb35c6a0e89e "$local_patch" | sha256sum -c -
        git -C "$root" apply --check "$local_patch"
        git -C "$root" apply "$local_patch"
        git -C "$root" diff -- mm/rmap.c > "$evidence/rmap-adapted.diff"
        echo "PASS: rmap page_not_mapped backport retains OEM target VMA and reclaim hooks"
        continue
      fi
      # Preserve exact upstream patch and current source context for the next fix.
      cp "$dir/$patch" "$evidence/next-conflict.patch"
      git -C "$root" apply --numstat "$dir/$patch" > "$evidence/next-conflict-files.txt"
      while IFS=$'\t' read -r added removed file; do
        [[ "$file" != /* && "$file" != *..* && -f "$root/$file" ]] || continue
        [[ ! -L "$root/$file" ]] || continue
        install -D "$root/$file" "$evidence/conflict-before/$file"
      done < "$evidence/next-conflict-files.txt"
      printf 'BLOCKED: 4.19.%s/%s\n' "$version" "$patch" | tee "$evidence/stable-conflict.txt"
      exit 1
    fi
    git -C "$root" apply "$dir/$patch"
  done < "$dir/series"
done
grep -Fx 'SUBLEVEL = 236' "$root/Makefile"
git -C "$root" diff --stat > "$evidence/stable-delta.txt"
echo 'PASS: complete upstream patch series applied; build and ABI still require validation'
