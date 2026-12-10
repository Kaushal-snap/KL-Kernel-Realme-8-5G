#!/usr/bin/env python3
"""Compare generated kernel config against official AOSP config fragments.
Reports missing requirements, never changes config or certifies a boot.
"""
import argparse
from pathlib import Path
import re

def parse(path):
    result = {}
    for line in path.read_text().splitlines():
        m = re.fullmatch(r'(CONFIG_\w+)=(.*)', line)
        if m:
            result[m[1]] = m[2]
        else:
            m = re.fullmatch(r'# (CONFIG_\w+) is not set', line)
            if m:
                result[m[1]] = 'n'
    return result

def compare(actual, required):
    return [(k, v, actual.get(k, 'n')) for k, v in sorted(required.items())
            if actual.get(k, 'n') != v]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('config', type=Path)
    p.add_argument('aosp_configs', type=Path)
    args = p.parse_args()
    actual = parse(args.config)
    fragments = sorted(args.aosp_configs.rglob('android-base.config'))
    fragments = [f for f in fragments if f.parent.name == 'android-4.19']
    if not fragments:
        print('BLOCKED: no official 4.19 base fragments found')
        return 2
    failed = False
    for f in fragments:
        required = parse(f)
        if not required:
            print(f'{f}: BLOCKED empty fragment')
            failed = True
            continue
        missing = compare(actual, required)
        print(f'{f.relative_to(args.aosp_configs)}: {len(missing)} mismatches / {len(required)} requirements')
        for k, v, a in missing:
            print(f'  {k}: expected {v}, actual {a}')
        failed |= bool(missing)
    print('Conditional requirements, VINTF, syscall semantics and boot: NOT TESTED')
    return int(failed)

if __name__ == '__main__':
    raise SystemExit(main())
