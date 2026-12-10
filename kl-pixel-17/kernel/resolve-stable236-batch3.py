#!/usr/bin/env python3
"""Third source-only batch; exact CI conflict preimages, no release approval."""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

# Innolux: retain OEM declaration, adopt attach failure cleanup.
# Panel-simple: retain OEM removal of the unreferenced G070 panel.
# MMC: upstream response copy already moved earlier; exact R1B test and retries.
# SCTP: retain OEM per-endpoint ASCONF policy and existing length check.
rules = '''
drivers/gpu/drm/panel/panel-innolux-p079zca.c 4e7f93893f3c0dd7ab76fe92f4d3b51d0752bdfadff6f2cd173e44d6a28c9b5a 02
drivers/gpu/drm/panel/panel-simple.c ef4bfc05ae27428a02365427d3f1444b4cd4287699c7cc691c9813fa1415455b 0
drivers/mmc/core/block.c 190e8d59589f25167d47f0b826eeea80b3832f4858212cba3d804049c3198dd3 222
net/sctp/sm_make_chunk.c 2d89eabeb508afc73c9204cc56766392e5cff80261ef4299c1f9ce60560ed1f9 0
'''
marker = re.compile(rb'(?m)^(<<<<<<<|\|\|\|\|\|\|\||>>>>>>>) [^\n]*')
block = re.compile(rb'^<<<<<<<\n(.*?)^\|\|\|\|\|\|\|\n(.*?)^=======\n(.*?)^>>>>>>>\n', re.M | re.S)

root = Path(sys.argv[1])
prepared = []
for line in rules.strip().splitlines():
    name, expected, choices = line.split()
    path = root / name
    data = marker.sub(rb'\1', path.read_bytes())
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'changed preimage: {name}')
    matches = list(block.finditer(data))
    if len(matches) != len(choices):
        raise ValueError(f'changed conflict count: {name}')
    index = iter(map(int, choices))
    result = block.sub(lambda m: m.groups()[next(index)], data)
    if re.search(rb'(?m)^(<<<<<<<|\|\|\|\|\|\|\||=======|>>>>>>>)', result):
        raise ValueError(f'unresolved marker: {name}')
    if name.endswith('panel-simple.c') and b'innolux_g070y2_l01' in result:
        raise ValueError('removed panel still referenced')
    if name.endswith('mmc/core/block.c'):
        assert result.count(b'memcpy(&idata->ic.response, cmd.resp, sizeof(cmd.resp));') == 1
        assert b'(cmd.flags & MMC_RSP_R1B) == MMC_RSP_R1B' in result
    prepared.append((path, result))
for path, data in prepared:
    path.write_bytes(data)
    print('SOURCE ONLY', path.relative_to(root), hashlib.sha256(data).hexdigest())
if '--stage' in sys.argv[2:]:
    subprocess.run(['git', '-C', str(root), 'add', '--', *[str(p.relative_to(root)) for p, _ in prepared]], check=True)
print(f'{len(prepared)} candidate resolutions; compilation, ABI and runtime NOT TESTED')
