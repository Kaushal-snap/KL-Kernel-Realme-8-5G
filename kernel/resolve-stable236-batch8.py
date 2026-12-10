#!/usr/bin/env python3
"""Preserve OEM socket and packet_type layouts while keeping upstream fields."""
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
def git(*args):
    return subprocess.check_output(["git", "-C", str(root), *args])
def struct(data, name):
    start = data.index(b"struct "+name+b" {\n")
    end = data.index(b"\n};", start) + 3
    return data[start:end]
def once(data, old, new):
    if data.count(old) != 1:
        raise ValueError(f"unexpected context: {old!r}")
    return data.replace(old,new)

rules = (
    ("include/net/sock.h", b"sock",
     b"\tkuid_t\t\t\tsk_uid;\n\tstruct pid\t\t*sk_peer_pid;\n\tconst struct cred\t*sk_peer_cred;\n",
     b"\tkuid_t\t\t\tsk_uid;\n\tspinlock_t\t\tsk_peer_lock;\n\tstruct pid\t\t*sk_peer_pid;\n\tconst struct cred\t*sk_peer_cred;\n\n",
     b"spinlock_t sk_peer_lock"),
    ("include/linux/netdevice.h", b"packet_type",
     b"\tvoid\t\t\t*af_packet_priv;\n",
     b"\tstruct net\t\t*af_packet_net;\n\tvoid\t\t\t*af_packet_priv;\n",
     b"struct net *af_packet_net"),
)
prepared = []
for name, kind, old, new, field in rules:
    path = root/name
    data = path.read_bytes()
    legacy = struct(git("show","oem:"+name), kind)
    upstream_old = struct(git("show","v4.19.191:"+name), kind)
    upstream_new = struct(git("show","v4.19.236:"+name), kind)
    if once(upstream_old,old,new) != upstream_new:
        raise ValueError(f"unexpected upstream changes: {name}")
    merged = struct(data,kind)
    if once(legacy,old,new) != merged:
        raise ValueError(f"unexpected merged structure: {name}")
    fixed = once(legacy,b"\tANDROID_KABI_RESERVE(1);",
                 b"\tANDROID_KABI_USE(1, "+field+b");")
    prepared.append((name,path,once(data,merged,fixed)))
for name,path,data in prepared:
    path.write_bytes(data)
    git("add","--",name)
    print("ABI layout candidate:",name)
print("Source guards passed. Size/alignment assertions, CRC and runtime require build/test.")


# BDI: preserve the complete OEM public struct, with the upstream stable name
# buffer in a private allocation whose first member is the public object.
# No genksyms special cases, CRC substitution, or rollback of the name fix.
import re
header = "include/linux/backing-dev-defs.h"
source = "mm/backing-dev.c"
for name, blob in (
    (header, "882c64bd014615e8f76296096f56e18d5724c1f1"),
    (source, "67431d02ad9d019883c753aa397d4909c9c54297"),
):
    if git("hash-object", str(root.resolve()/name)).decode().strip() != blob:
        raise ValueError("BDI merged preimage mismatch: " + name)

# Fail closed on additional by-value BDI objects or direct allocations in
# tracked kernel C/header sources. Review any match before allowing it.
scan = subprocess.run(
    ["git", "-C", str(root), "grep", "-n", "-E",
     r"struct backing_dev_info[[:space:]]+[[:alnum:]_]+[[:space:]]*(;|=|\[)|sizeof[[:space:]]*\([[:space:]]*struct backing_dev_info[[:space:]]*\)",
     "--", "*.c", "*.h"], capture_output=True, check=False)
if scan.returncode not in (0, 1):
    raise RuntimeError(scan.stderr.decode(errors="replace"))
for line in scan.stdout.decode(errors="replace").splitlines():
    if re.search(r"\bstruct backing_dev_info\s+noop_backing_dev_info\s*(;|=)", line):
        continue
    if line.startswith(source + ":") and "sizeof(struct backing_dev_info)" in line:
        continue
    # sizeof expressions can be legitimate; do not silently approve them.
    raise ValueError("Review additional BDI storage/size use: " + line)

hp, cp = root/header, root/source
old_header, c = hp.read_bytes(), cp.read_bytes()
fixed_header = once(old_header, b"\tchar dev_name[64];\n", b"")
if fixed_header != git("show", "oem:"+header):
    raise ValueError("BDI public header differs from pinned OEM after removal")
if len(re.findall(rb"\bbdi_init\(", c)) != 4:  # forward declaration, noop, definition, alloc
    raise ValueError("Review BDI initialization call sites")
anchor = b"struct backing_dev_info *bdi_alloc_node(gfp_t gfp_mask, int node_id)\n"
storage = b"""/* Keep the stable device name alive for the BDI reference lifetime.
 * The public backing_dev_info remains byte-for-byte OEM ABI compatible.
 * bdi_init is private; only bdi_alloc_node and the static noop use it.
 */
struct bdi_name_storage {
	struct backing_dev_info bdi;
	char dev_name[64];
};

static char noop_bdi_dev_name[64];

static char *bdi_name_buf(struct backing_dev_info *bdi)
{
	if (bdi == &noop_backing_dev_info)
		return noop_bdi_dev_name;
	return container_of(bdi, struct bdi_name_storage, bdi)->dev_name;
}

"""
c = once(c, anchor, storage + anchor)
c = once(c, b"\tbdi = kmalloc_node(sizeof(struct backing_dev_info),\n",
         b"\tBUILD_BUG_ON(offsetof(struct bdi_name_storage, bdi) != 0);\n"
         b"\tBUILD_BUG_ON(offsetof(struct bdi_name_storage, dev_name) !=\n"
         b"\t\t     sizeof(struct backing_dev_info));\n"
         b"\tbdi = kmalloc_node(sizeof(struct bdi_name_storage),\n")
c = once(c, b"\tvsnprintf(bdi->dev_name, sizeof(bdi->dev_name), fmt, args);\n"
         b"\tdev = device_create(bdi_class, NULL, MKDEV(0, 0), bdi, bdi->dev_name);\n",
         b"\tvsnprintf(bdi_name_buf(bdi), sizeof(noop_bdi_dev_name), fmt, args);\n"
         b"\tdev = device_create(bdi_class, NULL, MKDEV(0, 0), bdi, \"%s\",\n"
         b"\t\t\t    bdi_name_buf(bdi));\n")
c = once(c, b"\treturn bdi->dev_name;\n", b"\treturn bdi_name_buf(bdi);\n")
if b"bdi->dev_name" in c:
    raise ValueError("Unhandled BDI name member")
# Allocation and release keep the same address (asserted above); preserve
# unregister/min_ratio fix and existing refcount/free order.
hp.write_bytes(fixed_header)
cp.write_bytes(c)
git("add", "--", header, source)
print("BDI public header restored; private stable name storage staged. Compile, CRC, vendor allocation audit and lifetime testing pending.")


# PERF: real F.11 padding reuse; every old member offset is compile-checked.
name = "include/linux/perf_event.h"
path = root/name
if git("hash-object", str(path.resolve())).decode().strip() != "b82569457509c5fa440e9e6c2786f2cc70695401":
    raise ValueError("Unexpected merged perf header preimage")
data = path.read_bytes()
kind = b"perf_event_context"
legacy = struct(git("show", "oem:"+name), kind)
up_old = struct(git("show", "v4.19.191:"+name), kind)
up_new = struct(git("show", "v4.19.236:"+name), kind)
field = "\t/*\n\t * Set when nr_events != nr_active, except tolerant to events not\n\t * necessary to be active due to scheduling constraints, such as cgroups.\n\t */\n\tint\t\t\t\trotate_necessary;\n".encode()
anchor = "\tatomic_t\t\t\trefcount;\n".encode()
if legacy != up_old or once(legacy, anchor, field+anchor) != up_new or struct(data, kind) != up_new:
    raise ValueError("Unexpected perf context source delta")
addition = "#ifndef __GENKSYMS__\n\t/* Use verified 4-byte OEM padding after refcount, not its storage. */\n\t/*\n\t * Set when nr_events != nr_active, except tolerant to events not\n\t * necessary to be active due to scheduling constraints, such as cgroups.\n\t */\n\tint\t\t\t\trotate_necessary;\n#endif\n".encode()
fixed = once(legacy, anchor, anchor+addition)
if once(fixed, addition, b"") != legacy:
    raise ValueError("Legacy perf declarations changed")
checks = "\n#ifndef __GENKSYMS__\n/* Exact stock ARM64 F.11 DWARF layout, fail closed on configuration drift. */\n_Static_assert(sizeof(struct perf_event_context) == 264, \"F11 perf context size\");\n_Static_assert(__alignof__(struct perf_event_context) == 8, \"F11 perf context alignment\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, pmu) == 0, \"F11 perf pmu offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, lock) == 8, \"F11 perf lock offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, mutex) == 16, \"F11 perf mutex offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, active_ctx_list) == 56, \"F11 perf active_ctx_list offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, pinned_groups) == 72, \"F11 perf pinned_groups offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, flexible_groups) == 88, \"F11 perf flexible_groups offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, event_list) == 104, \"F11 perf event_list offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, pinned_active) == 120, \"F11 perf pinned_active offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, flexible_active) == 136, \"F11 perf flexible_active offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, nr_events) == 152, \"F11 perf nr_events offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, nr_active) == 156, \"F11 perf nr_active offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, is_active) == 160, \"F11 perf is_active offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, nr_stat) == 164, \"F11 perf nr_stat offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, nr_freq) == 168, \"F11 perf nr_freq offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, rotate_disable) == 172, \"F11 perf rotate_disable offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, refcount) == 176, \"F11 perf refcount offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, rotate_necessary) == 180, \"F11 perf rotate_necessary offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, task) == 184, \"F11 perf task offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, time) == 192, \"F11 perf time offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, timestamp) == 200, \"F11 perf timestamp offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, parent_ctx) == 208, \"F11 perf parent_ctx offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, parent_gen) == 216, \"F11 perf parent_gen offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, generation) == 224, \"F11 perf generation offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, pin_count) == 232, \"F11 perf pin_count offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, task_ctx_data) == 240, \"F11 perf task_ctx_data offset\");\n_Static_assert(__builtin_offsetof(struct perf_event_context, rcu_head) == 248, \"F11 perf rcu_head offset\");\n#endif\n".encode()
path.write_bytes(once(data, up_new, fixed+checks))
git("add", "--", name)
print("Perf padding reuse staged; exact F11 size/alignment and every stock member offset asserted at compile time.")


# Qdisc: actual tail padding reuse. Qdisc_ops: remove the added pointer
# from the public structure, not from the upstream TX-queue update behavior.
# Both upstream callbacks have the same implementation; the MQ callback is
# built in, and MQPRIO registers its ops identity through a separate slot.
header = "include/net/sch_generic.h"
api = "net/sched/sch_api.c"
generic = "net/sched/sch_generic.c"
mq = "net/sched/sch_mq.c"
mqprio = "net/sched/sch_mqprio.c"
files = {
    header: "483303adf3df8ee8cfa021b972aa0bef82f5592a",
    api: "424e70907b967ceb468fcc8a04123017e82f5747",
    generic: "749fe51989fd9ccfc6bf6a485d9ffd7388b404da",
    mq: "0ab13a495af959338a0d451600da1c0f04c8a42d",
    mqprio: "64d7f876d7de23b135673501d9994365591febb0",
}
for name, blob in files.items():
    if git("hash-object", str((root/name).resolve())).decode().strip() != blob:
        raise ValueError("Unexpected Qdisc merged preimage: "+name)
# Reject any unexpected users of the added callback member, including new
# vendor implementations in tracked source files.
scan = subprocess.run(["git", "-C", str(root), "grep", "-n", "-E", "-e",
    r"(->|\.)change_real_num_tx\b", "--", "*.c", "*.h"],
    capture_output=True, check=False)
if scan.returncode != 0:
    raise ValueError("Qdisc callback scan failed")
users = {}
for line in scan.stdout.decode().splitlines():
    name = line.split(":",1)[0]
    users[name] = users.get(name,0)+1
if users != {generic:2, mq:1, mqprio:1}:
    raise ValueError("Unexpected Qdisc callback users: "+repr(users))

data = {name:(root/name).read_bytes() for name in files}
for kind, anchor, added in (
    (b"Qdisc", b"\tspinlock_t\t\tseqlock;\n", b"\tstruct rcu_head\t\trcu;\n"),
    (b"Qdisc_ops", b"\tint\t\t\t(*change_tx_queue_len)(struct Qdisc *, unsigned int);\n",
     b"\tvoid\t\t\t(*change_real_num_tx)(struct Qdisc *sch,\n\t\t\t\t\t\t      unsigned int new_real_tx);\n"),
):
    legacy = struct(git("show","oem:"+header),kind)
    old = struct(git("show","v4.19.191:"+header),kind)
    new = struct(git("show","v4.19.236:"+header),kind)
    if legacy != old or once(legacy,anchor,anchor+added) != new or struct(data[header],kind) != new:
        raise ValueError("Unexpected Qdisc structure delta: "+repr(kind))
    if kind == b"Qdisc":
        # 56 bytes of tail padding in baseline; actual RCU occupies 264..279.
        fixed = once(legacy,anchor,anchor+b"#ifndef __GENKSYMS__\n"+added+b"#endif\n")
        checks = "#ifndef __GENKSYMS__\n_Static_assert(sizeof(struct Qdisc) == 320, \"F11 Qdisc size\");\n_Static_assert(__alignof__(struct Qdisc) == 64, \"F11 Qdisc alignment\");\n_Static_assert(__builtin_offsetof(struct Qdisc, enqueue) == 0, \"F11 Qdisc enqueue offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, dequeue) == 8, \"F11 Qdisc dequeue offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, flags) == 16, \"F11 Qdisc flags offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, limit) == 20, \"F11 Qdisc limit offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, ops) == 24, \"F11 Qdisc ops offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, stab) == 32, \"F11 Qdisc stab offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, hash) == 40, \"F11 Qdisc hash offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, handle) == 56, \"F11 Qdisc handle offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, parent) == 60, \"F11 Qdisc parent offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, dev_queue) == 64, \"F11 Qdisc dev_queue offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, rate_est) == 72, \"F11 Qdisc rate_est offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, cpu_bstats) == 80, \"F11 Qdisc cpu_bstats offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, cpu_qstats) == 88, \"F11 Qdisc cpu_qstats offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, padded) == 96, \"F11 Qdisc padded offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, refcnt) == 100, \"F11 Qdisc refcnt offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, gso_skb) == 128, \"F11 Qdisc gso_skb offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, q) == 152, \"F11 Qdisc q offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, bstats) == 176, \"F11 Qdisc bstats offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, running) == 188, \"F11 Qdisc running offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, qstats) == 192, \"F11 Qdisc qstats offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, state) == 216, \"F11 Qdisc state offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, next_sched) == 224, \"F11 Qdisc next_sched offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, skb_bad_txq) == 232, \"F11 Qdisc skb_bad_txq offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, busylock) == 256, \"F11 Qdisc busylock offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, seqlock) == 260, \"F11 Qdisc seqlock offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc, rcu) == 264, \"F11 Qdisc rcu offset\");\n#endif\n".encode()
    else:
        # Actual public layout is restored for both compiler and genksyms.
        fixed = legacy
        checks = "#ifndef __GENKSYMS__\n_Static_assert(sizeof(struct Qdisc_ops) == 168, \"F11 Qdisc_ops size\");\n_Static_assert(__alignof__(struct Qdisc_ops) == 8, \"F11 Qdisc_ops alignment\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, next) == 0, \"F11 Qdisc_ops next offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, cl_ops) == 8, \"F11 Qdisc_ops cl_ops offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, id) == 16, \"F11 Qdisc_ops id offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, priv_size) == 32, \"F11 Qdisc_ops priv_size offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, static_flags) == 36, \"F11 Qdisc_ops static_flags offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, enqueue) == 40, \"F11 Qdisc_ops enqueue offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, dequeue) == 48, \"F11 Qdisc_ops dequeue offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, peek) == 56, \"F11 Qdisc_ops peek offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, init) == 64, \"F11 Qdisc_ops init offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, reset) == 72, \"F11 Qdisc_ops reset offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, destroy) == 80, \"F11 Qdisc_ops destroy offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, change) == 88, \"F11 Qdisc_ops change offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, attach) == 96, \"F11 Qdisc_ops attach offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, change_tx_queue_len) == 104, \"F11 Qdisc_ops change_tx_queue_len offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, dump) == 112, \"F11 Qdisc_ops dump offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, dump_stats) == 120, \"F11 Qdisc_ops dump_stats offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, ingress_block_set) == 128, \"F11 Qdisc_ops ingress_block_set offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, egress_block_set) == 136, \"F11 Qdisc_ops egress_block_set offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, ingress_block_get) == 144, \"F11 Qdisc_ops ingress_block_get offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, egress_block_get) == 152, \"F11 Qdisc_ops egress_block_get offset\");\n_Static_assert(__builtin_offsetof(struct Qdisc_ops, owner) == 160, \"F11 Qdisc_ops owner offset\");\n#endif\n".encode()
    data[header] = once(data[header],new,fixed+b"\n"+checks)
decl = b"extern struct Qdisc_ops mq_qdisc_ops;\n"
data[header] = once(data[header],decl,decl+b"""
void mq_change_real_num_tx(struct Qdisc *sch, unsigned int new_real_tx);
#ifdef CONFIG_NET_SCHED
int register_qdisc_real_tx(struct Qdisc_ops *qops);
bool qdisc_is_real_tx_ops(const struct Qdisc_ops *qops);
#endif
""")
# Compare exact upstream function bodies before consolidating, including
# both loops and their hash operations. MQ is a no-op without NET_SCHED.
def function_body(content, name):
    start = content.index(b"static void "+name+b"(")
    end = content.index(b"\n}",start)+2
    body = content[start:end]
    return body, body[body.index(b"\n{")+2:-2]
mq_func, mq_body = function_body(data[mq],b"mq_change_real_num_tx")
prio_func, prio_body = function_body(data[mqprio],b"mqprio_change_real_num_tx")
# function_body excludes the newline before the closing brace; the
# final #endif therefore has no trailing newline in the extracted body.
prefix = b"\n#ifdef CONFIG_NET_SCHED\n"
suffix = b"\n#endif"
if not mq_body.startswith(prefix) or not mq_body.endswith(suffix):
    raise ValueError("Unexpected MQ conditional wrapper")
if mq_body[len(prefix):-len(suffix)].strip() != prio_body.strip():
    raise ValueError("MQ and MQPRIO TX hash handling differs")
data[mq] = once(data[mq],mq_func,once(mq_func,b"static void ",b"void "))
data[mq] = once(data[mq],b"\t.change_real_num_tx = mq_change_real_num_tx,\n",b"")
data[mqprio] = once(data[mqprio],prio_func+b"\n",b"")
data[mqprio] = once(data[mqprio],b"\t.change_real_num_tx = mqprio_change_real_num_tx,\n",b"")
data[mqprio] = once(data[mqprio],b"return register_qdisc(&mqprio_qdisc_ops);",b"return register_qdisc_real_tx(&mqprio_qdisc_ops);")
data[generic] = once(data[generic],
    b"\tif (qdisc->ops->change_real_num_tx)\n\t\tqdisc->ops->change_real_num_tx(qdisc, new_real_tx);",
    b"\tif (qdisc->ops == &mq_qdisc_ops\n#ifdef CONFIG_NET_SCHED\n\t    || qdisc_is_real_tx_ops(qdisc->ops)\n#endif\n\t   )\n\t\tmq_change_real_num_tx(qdisc, new_real_tx);")
# One current-tree optional identity, registered atomically with the
# normal qdisc list under its existing lock. No module callback pointer
# is stored or invoked; the shared implementation is built-in.
a = data[api]
a = once(a,b"static struct Qdisc_ops *qdisc_base;\n",
    b"static struct Qdisc_ops *qdisc_base;\nstatic const struct Qdisc_ops *qdisc_real_tx_ops;\n")
a = once(a,b"int register_qdisc(struct Qdisc_ops *qops)\n",
    b"static int register_qdisc_common(struct Qdisc_ops *qops, bool real_tx)\n")
a = once(a,b"\twrite_lock(&qdisc_mod_lock);\n\tfor (qp = &qdisc_base; (q = *qp) != NULL; qp = &q->next)\n\t\tif (!strcmp(qops->id, q->id))",
    b"\twrite_lock(&qdisc_mod_lock);\n\tif (real_tx && qdisc_real_tx_ops)\n\t\tgoto out;\n\tfor (qp = &qdisc_base; (q = *qp) != NULL; qp = &q->next)\n\t\tif (!strcmp(qops->id, q->id))")
a = once(a,b"\t*qp = qops;\n\trc = 0;",
    b"\t*qp = qops;\n\tif (real_tx)\n\t\tqdisc_real_tx_ops = qops;\n\trc = 0;")
a = once(a,b"EXPORT_SYMBOL(register_qdisc);",b"""int register_qdisc(struct Qdisc_ops *qops)
{
	return register_qdisc_common(qops, false);
}
EXPORT_SYMBOL(register_qdisc);

/* Only MQPRIO uses this extension in this pinned source tree. */
int register_qdisc_real_tx(struct Qdisc_ops *qops)
{
	return register_qdisc_common(qops, true);
}
EXPORT_SYMBOL_GPL(register_qdisc_real_tx);

bool qdisc_is_real_tx_ops(const struct Qdisc_ops *qops)
{
	bool match;

	read_lock(&qdisc_mod_lock);
	match = qdisc_real_tx_ops == qops;
	read_unlock(&qdisc_mod_lock);
	return match;
}""")
a = once(a,b"\t\t*qp = q->next;\n\t\tq->next = NULL;",
    b"\t\t*qp = q->next;\n\t\tif (qdisc_real_tx_ops == q)\n\t\t\tqdisc_real_tx_ops = NULL;\n\t\tq->next = NULL;")
data[api] = a
for name, content in data.items():
    if re.search(rb"(?:->|\.)change_real_num_tx\b", content):
        raise ValueError("Unexpected remaining callback member: "+name)
for name, content in data.items():
    (root/name).write_bytes(content)
    git("add","--",name)
print("Qdisc tail padding and Qdisc_ops exact stock layout staged; MQ/MQPRIO common upstream hash behavior kept. Compile and runtime validation required.")
