#!/usr/bin/env python3
"""Repair confirmed clean-merge regressions before exporting experimental tree."""
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
def git(*args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()
def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f"unexpected context: {old!r}")
    return s.replace(old, new)
def load(name, oid):
    if git("hash-object", name) != oid:
        raise ValueError(f"unexpected merged preimage: {name}")
    return (root/name).read_bytes()

changes = {}
name = "include/sound/soc.h"
s = load(name, "aa351e1d28832fa5809deeb1024ae58a48b9004a")
s = once(s, b"\tvoid *drvdata;\n\n\tspinlock_t dpcm_lock;\n};", b"\tvoid *drvdata;\n};")
assert s.count(b"spinlock_t dpcm_lock;") == 1
changes[name] = s
name = "sound/soc/soc-pcm.c"
s = load(name, "e207a7adeeee82d91d37c57ccab6c0a39df55a34")
unlock = b"\tspin_unlock_irqrestore(&fe->card->dpcm_lock, flags);"
s = once(s, unlock+b"\n\n"+unlock, unlock)
# dpcm_show_state already retains its unlock in the exact merged blob.
# Validate its balance below rather than inserting a second unlock.
for fn in (b"int snd_soc_dpcm_can_be_free_stop(", b"static ssize_t dpcm_show_state("):
    start = s.index(fn)
    end = s.index(b"\n}\n", start)
    body = s[start:end]
    assert body.count(unlock) == 1
    assert body.count(b"spin_lock_irqsave(&fe->card->dpcm_lock, flags);") == 1
changes[name] = s
name = "include/linux/netdevice.h"
s = load(name, "0f4009def213b60d131ec31048761d03042ca7e9")
s = once(s, b"\tbool\t(*validate)(const char *ll_header, unsigned int len);\n\n\tANDROID_KABI_RESERVE(1);",
         b"\tbool\t(*validate)(const char *ll_header, unsigned int len);\n\n\tANDROID_KABI_USE(1, __be16 (*parse_protocol)(const struct sk_buff *skb));")
anchor = b"/* ll_header must have at least hard_header_len allocated */"
helper = b"""static inline __be16 dev_parse_header_protocol(const struct sk_buff *skb)
{
	const struct net_device *dev = skb->dev;

	if (!dev->header_ops || !dev->header_ops->parse_protocol)
		return 0;
	return dev->header_ops->parse_protocol(skb);
}

"""
s = once(s, anchor, helper+anchor)
changes[name] = s
for name, data in changes.items():
    (root/name).write_bytes(data)
    print("SOURCE FIX", name, git("hash-object", name))
subprocess.run(["git", "-C", str(root), "add", "--", *changes], check=True)
print("Three source corrections; compilation and ABI not yet tested")
