#!/usr/bin/env python3
"""Reviewed first batch, bound to exact CI 47744626958 merge preimages."""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

rules = '''
arch/Kconfig 3fa3bded5d8fe55390ceb7446f720acc3d1a1b314c455343015b27f65c2d5f42 both
arch/arm/Kconfig 6445be072906c3454e84684242f17f4fe0ad9c72535f2c6200dcc3df37e88a43 arm
arch/arm64/Kconfig 698d857b1e17b116f848f77c151b7f9150420aa2ba89d67ec1fb924c37514e7d ours
arch/arm64/include/asm/cpucaps.h d7c319da59605989dc9c3be2216ff6c7f9f87763ef284dd5613ebdb2f4c99dc5 ours
block/blk-wbt.c 318a8deb917e204571f57a934aa5dcb30db208ba7263ab6f38091aac3091c1f5 wbt
drivers/android/binder.c 189ed3f4ebf826c963e2663ee2b606b3277dc88570f990db0119be6ea4fc40dc ours
drivers/clk/clk.c 74511043a0c66411668ce48b512c74ddfb66adb5d245213d0e8af2be573c8060 clock
drivers/hid/hid-holtek-mouse.c e6d1cbe814fa17bff7db4833613e839c803d2b3ed0dfa0b7ad1cc0f974e21aba theirs
drivers/nvmem/core.c c04fa6c1abcd1ce4316e85fbd14be4f59f2cc4ce682c3fa2f77c4c62802c9aa6 theirs
drivers/usb/gadget/composite.c f2f097c05b726b6ab8ed7b1232a1b5e4cb72e9be120dec997d13b58a8edb19e5 theirs
drivers/usb/gadget/legacy/dbgp.c bbc2a54b62d5741e000b331b4ab863293c56aa4376ba977be6be8a3d19c7b6ec ours
fs/fuse/file.c 5069731a722137ca41a39a59b761e3d4a1b022a3144e2b40aba6a9fa2c2ac751 fuse
include/linux/usb/usbnet.h 0d683b679bb4008abc17c1e00151edb16eca326c7503baa46ce1dc8c525021e7 usbnet
kernel/power/wakelock.c d70aa1961a48d916cee8a2cc2af08b06ff690e50c2d53ec6490bbd05faba6ac4 wake
kernel/trace/ring_buffer.c 02deb570f4354439fb11b9635eaaf0c35f07c715c7398a982b1b67d333514764 theirs
mm/huge_memory.c ece109a61676b91841f5906ea40db5f6550b5902fc2bd1b16e2196d8145a2c30 thp
mm/rmap.c b6f27bab133ae65b4e06cfa52d50cf898aeb86e343986e36e4576e0fccacf450 rmap
net/wireless/util.c 45217841878ba93f6d12a92d12c27af4a7b0c1190f7648c7ec7cb01230efa306 wifi
sound/soc/soc-core.c d9652e7fe6edf6d3b6bc61d7feb905d6c84c1cac00433549b52421c95e48cee3 ours
sound/soc/soc-pcm.c 971be05493f676e778439aa5e77582c78619236a56b756c025ee133f4243f606 theirs
'''
marker = re.compile(rb'(?m)^(<<<<<<<|\|\|\|\|\|\|\||>>>>>>>) [^\n]*')
block = re.compile(rb'^<<<<<<<\n(.*?)^\|\|\|\|\|\|\|\n(.*?)^=======\n(.*?)^>>>>>>>\n', re.M | re.S)

def replace_once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f'anchor mismatch: {old!r}')
    return s.replace(old, new)

def resolve(data, action):
    def substitute(m):
        o, b, t = m.groups()
        if action == 'ours': return o
        if action in ('theirs', 'wifi'): return t
        if action == 'both': return o + t
        if action == 'arm': return o + b'\tselect HAVE_FUTEX_CMPXCHG if FUTEX\n'
        if action == 'wbt': return o.replace(b'rwb && rwb->wb_normal != 0', b'rwb && rwb->enable_state != WBT_STATE_OFF_DEFAULT &&\n\t\t      rwb->wb_normal != 0').replace(b'#endif \n', b'#endif\n')
        if action == 'clock': return replace_once(o, b'#ifdef CONFIG_DEBUG_FS\nstatic struct hlist_head *orphan_list[] = {\n\t&clk_orphan_list,\n\tNULL,\n};\n#endif\n\n', b'')
        if action == 'fuse': return t + o
        if action == 'usbnet': return replace_once(o, b'ANDROID_KABI_RESERVE(1);', b'ANDROID_KABI_USE2(1, u32 rx_speed, u32 tx_speed);')
        if action == 'wake': return replace_once(t, b'wl->ws.active', b'wl->ws->active')
        if action == 'thp': return replace_once(t, b'try_to_unmap(page, ttu_flags);', b'try_to_unmap(page, ttu_flags, NULL);')
        if action == 'rmap': return o[:o.index(b'\treturn !page_mapcount')] + t
        raise ValueError(action)
    result, n = block.subn(substitute, data)
    if n != 1 or re.search(rb'(?m)^(<<<<<<<|\|\|\|\|\|\|\||=======|>>>>>>>)', result):
        raise ValueError('unexpected conflict count')
    if action == 'wifi':
        result = replace_once(result, b'\telse if (cfg80211_igtk_cipher_supported(rdev))\n', b'\telse if (wiphy_ext_feature_isset(&rdev->wiphy,\n\t\t\t\t\t NL80211_EXT_FEATURE_BEACON_PROTECTION))\n\t\tmax_key_idx = 7;\n\telse if (cfg80211_igtk_cipher_supported(rdev))\n')
    return result

root = Path(sys.argv[1])
prepared = []
for line in rules.strip().splitlines():
    name, expected, action = line.split()
    path = root / name
    data = marker.sub(rb'\1', path.read_bytes())
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'changed preimage: {name}')
    prepared.append((path, resolve(data, action)))
for path, data in prepared:
    path.write_bytes(data)
    print('RESOLVED SOURCE ONLY', path.relative_to(root), hashlib.sha256(data).hexdigest())
if '--stage' in sys.argv[2:]:
    subprocess.run(['git', '-C', str(root), 'add', '--', *[str(p.relative_to(root)) for p, _ in prepared]], check=True)
print(f'{len(prepared)} reviewed paths; compile, ABI and runtime NOT TESTED')
