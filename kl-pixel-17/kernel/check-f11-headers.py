"""Resolve the MT6833-specific includes through the same checkout links as Kbuild."""
import re
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
header = root / "drivers/power/oplus/v1/charger_ic/oplus_battery_mtk6833R.h"
includes = re.findall(r'^#include "([^"]*/kernel-4\.19/(drivers/[^"]+))"', header.read_text(), re.M)
if not includes:
    sys.exit(f"No Linux 4.19 includes found in {header}")

for relative, suffix in includes:
    target = header.parent / relative
    if not target.is_file() or not target.samefile(root / suffix):
        sys.exit(f"Wrong or missing charging header: {relative}")
    print(f"PASS {suffix}")

scp = root / "drivers/misc/mediatek/scp/include/scp.h"
if not scp.is_file():
    sys.exit(f"Missing {scp}")
print(f"PASS {scp.relative_to(root)}")
