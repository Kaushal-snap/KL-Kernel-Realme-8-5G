#!/usr/bin/env python3
"""Compare captured genksyms input types, never override module CRCs."""
import argparse
import collections
import difflib
import json
import re
from pathlib import Path

UNITS = ("kernel/module", "kernel/locking/mutex", "net/core/dev", "net/core/skbuff")
TOKEN = re.compile(r"\b[seut]#[A-Za-z_][A-Za-z_0-9]*")

def locate(root, suffix):
    matches = [p for p in root.rglob(Path(suffix).name)
               if p.as_posix().endswith("/"+suffix)]
    if len(matches) != 1:
        raise ValueError(f"{root}: expected one {suffix}, got {matches}")
    return matches[0]

def symvers(path):
    result = {}
    for line in path.read_text().splitlines():
        fields = line.split()
        if len(fields) >= 2:
            result[fields[1]] = fields[0].lower()
    return result

def types(path):
    result = {}
    for line in path.read_text().splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2:
            key, value = parts
            if key in result and result[key] != value:
                raise ValueError(f"conflicting definitions for {key} in {path}")
            result[key] = value
    if not result:
        raise ValueError(f"no type records in {path}")
    return result

def dependencies(name, records):
    seen, todo = set(), [name]
    while todo:
        key = todo.pop()
        if key in seen:
            continue
        seen.add(key)
        todo.extend(TOKEN.findall(records.get(key, "")))
    return seen

def main():
    p = argparse.ArgumentParser()
    p.add_argument("baseline", type=Path)
    p.add_argument("candidate", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    b = symvers(locate(a.baseline, "evidence/Module.symvers"))
    c = symvers(locate(a.candidate, "evidence/Module.symvers"))
    changed = {k for k in b.keys() & c.keys() if b[k] != c[k]}
    report = {"all_export_crc_changes": len(changed),
              "missing_exports": sorted(b.keys()-c.keys()),
              "new_exports": sorted(c.keys()-b.keys()), "units": {}}
    expected = json.loads(Path(__file__).with_name("f11-radio-crcs.json").read_text())
    radio_failed = {name for name, crc in expected.items()
                    if name not in c or int(c[name],16) != int(crc,16)}
    report["radio_failed"] = sorted(radio_failed)
    report["radio_pass_count"] = len(expected)-len(radio_failed)
    report["radio_sampled"] = []
    ranking = collections.defaultdict(set)
    radio_ranking = collections.defaultdict(set)
    radio_covered = set()
    definitions = {}
    for unit in UNITS:
        suffix = "evidence/modules/"+unit+".symtypes"
        x, y = (types(locate(root, suffix)) for root in (a.baseline, a.candidate))
        delta = {k for k in x.keys() | y.keys() if x.get(k) != y.get(k)}
        covered = sorted(changed & (x.keys() | y.keys()))
        impacted = {}
        for symbol in covered:
            causes = sorted(delta & (dependencies(symbol,x) | dependencies(symbol,y)))
            impacted[symbol] = causes
            for cause in causes:
                ranking[cause].add(symbol)
                if symbol in radio_failed:
                    radio_ranking[cause].add(symbol)
                    definitions.setdefault(cause, (x.get(cause,"<absent>"), y.get(cause,"<absent>")))
            if symbol in radio_failed:
                radio_covered.add(symbol)
        report["units"][unit] = {"changed_definitions": sorted(delta),
                                 "changed_export_dependencies": impacted}
        text = []
        for key in sorted(delta):
            text.extend(difflib.unified_diff(
                [x.get(key,"<absent>")+"\n"], [y.get(key,"<absent>")+"\n"],
                "baseline/"+key, "candidate/"+key))
        (a.out/(unit.replace("/","_")+".diff")).write_text("".join(text))
    report["ranked_changed_definitions"] = [
        {"name": k, "sampled_exports": len(v), "symbols": sorted(v)}
        for k,v in sorted(ranking.items(),key=lambda kv:(-len(kv[1]),kv[0]))]
    report["radio_sampled"] = sorted(radio_covered)
    report["radio_unsampled"] = sorted(radio_failed-radio_covered)
    report["radio_ranked"] = [
        {"name": k, "count": len(v), "symbols": sorted(v)}
        for k,v in sorted(radio_ranking.items(),key=lambda kv:(-len(kv[1]),kv[0]))]
    print("Radio mismatches:",len(radio_failed),"sampled:",len(radio_covered))
    for row in report["radio_ranked"][:15]:
        name = row["name"]
        before, after = definitions[name]
        print("RADIO TYPE",name,row["count"])
        # Bound console output; complete definitions remain in per-unit diffs.
        print("OLD",before[:3500])
        print("NEW",after[:3500])
    (a.out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    for suffix in ("out/.config", "evidence/Module.symvers"):
        x,y = (locate(root,suffix).read_text().splitlines(keepends=True)
               for root in (a.baseline,a.candidate))
        (a.out/(Path(suffix).name.lstrip(".")+".diff")).write_text(
            "".join(difflib.unified_diff(x,y,"baseline","candidate")))
    print("Changed common export CRCs:",len(changed))
    print("Ranked changed definitions (sampled units only):")
    for row in report["ranked_changed_definitions"][:20]:
        print(row["name"],row["sampled_exports"])
    print("Diagnostic only: no layout, compatibility or CRC repair claim.")

if __name__ == "__main__":
    main()
