#!/usr/bin/env python3
"""Archive compiler type inputs for stock radio exports, without changing any CRC."""
import json
import re
import shutil
import sys
from pathlib import Path

root, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
expected = json.loads(Path(__file__).with_name("f11-radio-crcs.json").read_text())
owners = {name: [] for name in expected}
missing_records = []
pattern = re.compile(r"\b__crc_([A-Za-z_][A-Za-z_0-9]*)\b")
for p in sorted(root.rglob("*.o.symversions")):
    symbols = sorted(set(pattern.findall(p.read_text(errors="replace"))) & expected.keys())
    if not symbols:
        continue
    unit = p.relative_to(root).as_posix().removesuffix(".o.symversions")
    record = root / (unit+".symtypes")
    if not record.is_file() or not record.stat().st_size:
        missing_records.append(unit)
        continue
    for symbol in symbols:
        owners[symbol].append(unit)
    for src in (p, record):
        dst = out/src.relative_to(root)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
report = {"coverage": sum(bool(v) for v in owners.values()),
          "total": len(expected), "owners": owners,
          "missing_type_units": missing_records,
          "uncovered_symbols": sorted(k for k,v in owners.items() if not v)}
(out/"coverage.json").write_text(json.dumps(report,indent=2)+"\n")
print("Radio exports with captured defining-unit type records:",report["coverage"],"/",report["total"])
print("Uncovered:",", ".join(report["uncovered_symbols"]))
