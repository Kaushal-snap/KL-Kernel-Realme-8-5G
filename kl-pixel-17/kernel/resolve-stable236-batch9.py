#!/usr/bin/env python3
"""Restore OEM lwtunnel_state visibility without any genksyms special case.

Stable added <net/lwtunnel.h> to <net/ip.h> for lwtunnel_headroom(). With
CONFIG_LWTUNNEL disabled (stock F.11) that helper is a stub returning 0, so
include the header only when the feature is built.
"""
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
name = "include/net/ip.h"

def git(*args):
    return subprocess.check_output(["git", "-C", str(root), *args])

def replace(data, old, new, count):
    if data.count(old) != count:
        raise ValueError(f"unexpected context ({data.count(old)} of {count}): {old!r}")
    return data.replace(old, new)

path = root / name
if git("hash-object", str(path.resolve())).decode().strip() != "6cf0d531e6cb41bb30d99c3e568d13d42961df50":
    raise ValueError("Unexpected merged ip.h preimage")
data = path.read_bytes()
data = replace(data, b"#include <net/lwtunnel.h>\n",
               b"#ifdef CONFIG_LWTUNNEL\n#include <net/lwtunnel.h>\n#endif\n", 1)
anchor = b"static inline unsigned int ip_dst_mtu_maybe_forward("
data = replace(data, anchor, b"""static inline unsigned int ip_lwtunnel_headroom(const struct dst_entry *dst,
\t\t\t\t\t\tunsigned int mtu)
{
#ifdef CONFIG_LWTUNNEL
\treturn lwtunnel_headroom(dst->lwtstate, mtu);
#else
\treturn 0;
#endif
}

""" + anchor, 1)
data = replace(data, b"return mtu - lwtunnel_headroom(dst->lwtstate, mtu);",
               b"return mtu - ip_lwtunnel_headroom(dst, mtu);", 1)
data = replace(data, b"return mtu - lwtunnel_headroom(skb_dst(skb)->lwtstate, mtu);",
               b"return mtu - ip_lwtunnel_headroom(skb_dst(skb), mtu);", 1)
path.write_bytes(data)
git("add", "--", name)
print("ip.h: lwtunnel header limited to CONFIG_LWTUNNEL builds. Compile and CRC gate pending.")
