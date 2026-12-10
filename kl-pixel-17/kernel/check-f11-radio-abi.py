"""Check stock connectivity module import CRCs in the built kernel's Module.symvers."""
import json
import sys
from pathlib import Path

expected = json.loads(Path(__file__).with_name("f11-radio-crcs.json").read_text())
actual = {}
for line in Path(sys.argv[1]).read_text().splitlines():
    fields = line.split()
    if len(fields) >= 3 and fields[2] == "vmlinux":
        actual[fields[1]] = int(fields[0], 16)
if not actual:
    sys.exit("No vmlinux export CRCs found in Module.symvers")

failures = 0
for name, crc in expected.items():
    value = actual.get(name)
    if value != int(crc, 16):
        found = "missing" if value is None else f"{value:08x}"
        print(f"FAIL {name}: stock {crc}, candidate {found}")
        failures += 1
print(f"{len(expected) - failures}/{len(expected)} stock kernel import CRCs match")
sys.exit(bool(failures))
