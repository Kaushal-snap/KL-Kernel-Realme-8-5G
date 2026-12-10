#!/usr/bin/env python3
"""Experimental final conflict candidates; preserve OEM mapping and fscrypt API."""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

rules = '''
drivers/iommu/io-pgtable-arm.c 44ce5e8f8b41ddc08398ca96413cf25ecc4c01ad39b99bc4c86f716eebcc8d18 000
drivers/usb/gadget/function/rndis.c 2186e778a4ed2f003e56d03bab1f06b597945ce677c0806cf61a644bb0085dd8 22222
fs/crypto/fname.c 81e907aa35e5a90ba6f840a4e038cb979e29c96bdb68106f47421f5c458c247d 0
net/sctp/input.c 2dbfa7ab173cb0c546a01d27a4f2872ccb4f8574dc2e6b7b05bbc81f2d28abf2 2
net/unix/af_unix.c 0b155ccd78ab88f8512586aa9e03309d9e807f2cd876f39ac082cbf069a0a341 2
net/unix/scm.c 4890df050d40110b3d54e1257c4429516c5755969b2c1a9556203c59028a326d 2
'''
marker = re.compile(rb'(?m)^(<<<<<<<|\|\|\|\|\|\|\||>>>>>>>) [^\n]*')
block = re.compile(rb'^<<<<<<<\n(.*?)^\|\|\|\|\|\|\|\n(.*?)^=======\n(.*?)^>>>>>>>\n', re.M | re.S)

def replace(s, old, new, count=1):
    if s.count(old) != count:
        raise ValueError(f'anchor mismatch: {old!r}')
    return s.replace(old, new)

def resolve(name, data, choices):
    if len(list(block.finditer(data))) != len(choices):
        raise ValueError(f'conflict count: {name}')
    pick = iter(map(int, choices))
    s = block.sub(lambda m: m.groups()[next(pick)], data)
    if name.endswith('io-pgtable-arm.c'):
        # OEM uses ignored descriptor bits for refcounts and supports <=48-bit PA.
        # Use its existing PA encoding; do not import incompatible 52-bit layout.
        assert re.search(rb'#define ARM_LPAE_MAX_ADDR_BITS\s+48\b', s)
        assert b'if (cfg->oas > ARM_LPAE_MAX_ADDR_BITS)' in s
        s = replace(s, b'struct io_pgtable_cfg *cfg,\n\t\t\t\t\t     int ref_count)', b'struct arm_lpae_io_pgtable *data,\n\t\t\t\t\t     int ref_count)')
        s = replace(s, b'paddr_to_iopte(__pa(table), data)', b'pfn_to_iopte(__pa(table) >> data->pg_shift, data)')
        s = replace(s, b'arm_lpae_install_table(cptep, ptep, 0, cfg, 0)', b'arm_lpae_install_table(cptep, ptep, 0, data, 0)')
        s = replace(s, b'arm_lpae_install_table(tablep, ptep, blk_pte, cfg, child_cnt)', b'arm_lpae_install_table(tablep, ptep, blk_pte, data, child_cnt)')
        assert b'iopte_tblcnt_set(&new, ref_count);' in s
    if name.endswith('/rndis.c'):
        s = replace(s, b'\tINIT_LIST_HEAD(&params->resp_queue);\n\tspin_lock_init', b'\tparams->max_pkt_per_xfer = 1;\n\tINIT_LIST_HEAD(&params->resp_queue);\n\tspin_lock_init')
        s = replace(s, b'\trndis_resp_t *r;\n\tstruct list_head *act, *tmp;', b'\trndis_resp_t *r, *n;', 2)
        assert s.count(b'spin_lock(&params->resp_lock);') == 3
        assert b'(BufOffset > RNDIS_MAX_TOTAL_SIZE)' in s
    if name.endswith('/fname.c'):
        # Keep the OEM stronger SHA256 no-key name representation; always copy both hashes.
        s = replace(s, b'\tif (hash) {\n\t\tnokey_name.dirhash[0] = hash;\n\t\tnokey_name.dirhash[1] = minor_hash;\n\t} else {\n\t\tnokey_name.dirhash[0] = 0;\n\t\tnokey_name.dirhash[1] = 0;\n\t}', b'\tnokey_name.dirhash[0] = hash;\n\tnokey_name.dirhash[1] = minor_hash;')
    if re.search(rb'(?m)^(<<<<<<<|\|\|\|\|\|\|\||=======|>>>>>>>)', s):
        raise ValueError(f'unresolved markers: {name}')
    return s

root = Path(sys.argv[1])
prepared = []
for line in rules.strip().splitlines():
    name, expected, choices = line.split()
    p = root / name
    data = marker.sub(rb'\1', p.read_bytes())
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'changed preimage: {name}')
    prepared.append((p, resolve(name, data, choices)))

if '--stage' in sys.argv[2:]:
    def git(*args):
        return subprocess.check_output(['git', '-C', str(root), *args])
    # OEM consolidated old fscrypt headers into fscrypt.h. Carry the only
    # upstream additions across to that header, never resurrect obsolete API.
    deleted = {'include/linux/fscrypt_notsupp.h': '6e95c5a9b7fa1e0977b8b15d194b6c2c73fc1739',
               'include/linux/fscrypt_supp.h': 'f4cb4871a987f9344f78442eb20db2df2b454949'}
    for name, oid in deleted.items():
        entries = git('ls-files', '-u', '--', name).decode().splitlines()
        if len(entries) != 2 or not any(f'{oid} 3\t{name}' in e for e in entries):
            raise ValueError(f'unexpected modify/delete: {name}')
    p = root / 'include/linux/fscrypt.h'
    s = p.read_bytes()
    if b'fscrypt_symlink_getattr(' in s:
        raise ValueError('inspect already integrated fscrypt declaration')
    anchor = b'#else  /* !CONFIG_FS_ENCRYPTION */'
    s = replace(s, anchor, b'int fscrypt_symlink_getattr(const struct path *path, struct kstat *stat);\n'+anchor)
    anchor = b'#endif\t/* !CONFIG_FS_ENCRYPTION */'
    stub = b'static inline int fscrypt_symlink_getattr(const struct path *path,\n\t\t\t\t\t  struct kstat *stat)\n{\n\treturn -EOPNOTSUPP;\n}\n'
    s = replace(s, anchor, stub+anchor)
    if b'int fscrypt_symlink_getattr(' not in (root/'fs/crypto/hooks.c').read_bytes():
        raise ValueError('missing symlink getattr implementation')
    h = (root/'drivers/usb/gadget/function/rndis.h').read_bytes()
    if not re.search(rb'spinlock_t\s+resp_lock;', h) or b'max_pkt_per_xfer' not in h:
        raise ValueError('review RNDIS header integration')
    prepared.append((p,s))

for path, data in prepared:
    path.write_bytes(data)
    print('SOURCE ONLY', path.relative_to(root), hashlib.sha256(data).hexdigest())
if '--stage' in sys.argv[2:]:
    git('add', '--', *[str(p.relative_to(root)) for p, _ in prepared])
    git('rm', '--', *deleted)
    if git('ls-files', '-u'):
        raise ValueError('remaining unmerged entries')
    print('All 36 paths have candidate resolutions; compile/ABI/runtime NOT TESTED')
