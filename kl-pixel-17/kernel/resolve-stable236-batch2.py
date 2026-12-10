#!/usr/bin/env python3
"""Source-only second batch. Exact merge preimages, never a release gate."""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

rules = '''
drivers/media/platform/mtk-vcodec/mtk_vcodec_enc_drv.c ce7d7c90e79171243e5788aaaf2e78003bd4c0d00bfca477533e135929ed2cdb ours
fs/aio.c e2469392aed85a1ba58c9c99eac06ff4b48d6d9a265fb9fc878a8b9469691750 ours
include/linux/virtio_net.h 27e5ed462da0de65450269046b493f186daac49700a9832923775aca7ed4f1aa theirs
drivers/mmc/core/core.c 2dad4dc9907d059d43c1d01387522fd6dadbfdf645f29fd802553904354e09cf tuning
'''
marker = re.compile(rb'(?m)^(<<<<<<<|\|\|\|\|\|\|\||>>>>>>>) [^\n]*')
block = re.compile(rb'^<<<<<<<\n(.*?)^\|\|\|\|\|\|\|\n(.*?)^=======\n(.*?)^>>>>>>>\n', re.M | re.S)

def resolve(data, action):
    choices = {'ours': [0], 'theirs': [2], 'tuning': [0, 2, 0]}[action]
    index = 0
    def pick(m):
        nonlocal index
        if index >= len(choices):
            raise ValueError('unexpected extra conflict')
        value = m.groups()[choices[index]]
        if action == 'tuning' and index == 1:
            # OEM else branch already opens above and logs successful tuning.
            value = b'\t\thost->retune_now = 0;\n\t\thost->need_retune = 0;\n'
        index += 1
        return value
    result = block.sub(pick, data)
    if index != len(choices) or re.search(rb'(?m)^(<<<<<<<|\|\|\|\|\|\|\||=======|>>>>>>>)', result):
        raise ValueError('unexpected conflict count')
    if action == 'tuning':
        assert result.count(b'\t\thost->retune_now = 0;\n\t\thost->need_retune = 0;\n\t\tmmc_retune_enable(host);') == 1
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
    print('SOURCE ONLY', path.relative_to(root), hashlib.sha256(data).hexdigest())
if '--stage' in sys.argv[2:]:
    subprocess.run(['git', '-C', str(root), 'add', '--', *[str(p.relative_to(root)) for p, _ in prepared]], check=True)
print(f'{len(prepared)} candidate resolutions; compilation, ABI and runtime NOT TESTED')
