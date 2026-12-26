#!/usr/bin/env python3
"""Build an Ignition tag import that sets engLow / engHigh on UDT instances.

The values are written as member overrides on each tag instance. No UDT
definition is touched. Every value comes from the PLC program (.L5X); nothing
is hand-typed here.

    python generate_ignition_eng_limits.py --l5x PROGRAM.L5X --tags EXPORT.json --out IMPORT.json

Where the range comes from, per AOI type (see RULES):
  "inputs"   the tag's own ENG_Lo / ENG_Hi values, copied exactly as they are,
             even if they are not configured yet (0 and 0, for example)
  "comment"  the comment on the rung that calls the AOI:
             "4 to 20 mA = <low> to <high> <units>"

Each instance is written COMPLETE, exactly as it is in the tag export
(parameters, every member entry, alarms, all other overrides), with only
engLow and engHigh changed on the targeted members. With --fill-units, a blank
EngUnit parameter is also set from the units in the rung comment; an EngUnit
that already has a value is never changed. Do not cut this down to a
partial instance: on 2026-12-25 a file without the "parameters" block,
imported with Overwrite, blanked Description, DeviceName and EngUnit and put
the members in Error.

Import with Collision Policy Overwrite and the exported folder itself selected in the Tag Browser; an import
file cannot choose its own destination folder. Use --only to write one tag for
a first test.

The script stops without writing a file if an instance has no PLC tag, no
readable range, or lacks one of the target members.
"""
import argparse
import copy
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

# AOI type -> where its range comes from, and which members get it.
RULES = {
    "FLOWIN3_AOI": {"source": "comment", "members": ["Hi_scao", "Lo_scao"]},
    "LEVELIN3_AOI": {"source": "inputs",
                     "members": ["HiHi_scao", "Hi_scao", "Lo_scao", "LoLo_scao"]},
}
NUM = r"([-+]?[\d,]*\.?\d+)"
RANGE_RE = re.compile(r"4\s*to\s*20\s*mA\s*=\s*" + NUM + r"\s*to\s*" + NUM, re.I)
UNIT_RE = re.compile(RANGE_RE.pattern + r"[ \t]*([^\r\n]*)", re.I)


def to_float(text):
    return float(text.replace(",", ""))


def read_program(path):
    """Return ({type: {tag: (low, high) or None}}, export date)."""
    root = ET.parse(path).getroot()
    ranges = {t: {} for t in RULES}
    for tag in root.findall("./Controller/Tags/Tag"):
        aoi = tag.get("DataType")
        if aoi not in RULES:
            continue
        ranges[aoi][tag.get("Name")] = None
        if RULES[aoi]["source"] == "inputs":
            vals = {m.get("Name").lower(): m.get("Value") for m in
                    tag.findall("./Data[@Format='Decorated']/Structure/DataValueMember")}
            if "eng_lo" in vals and "eng_hi" in vals:
                ranges[aoi][tag.get("Name")] = (float(vals["eng_lo"]), float(vals["eng_hi"]))

    for aoi, rule in RULES.items():
        if rule["source"] != "comment":
            continue
        call = re.compile(r"\b" + aoi + r"\(\s*([A-Za-z_]\w*)")
        for rung in root.findall("./Controller/Programs//Rung"):
            for name in call.findall(rung.findtext("Text") or ""):
                found = {(to_float(a), to_float(b)) for a, b in
                         RANGE_RE.findall(rung.findtext("Comment") or "")}
                old = ranges[aoi].get(name)
                if old:
                    found.add(old)
                if len(found) > 1:
                    sys.exit("STOP: %s has more than one range: %s" % (name, sorted(found)))
                if found:
                    ranges[aoi][name] = found.pop()
    return ranges, read_units(root), root.get("ExportDate")


def read_units(root):
    """{tag: units} from the "4 to 20 mA = X to Y <units>" rung comments."""
    units = {}
    call = re.compile(r"\b(?:" + "|".join(RULES) + r")\(\s*([A-Za-z_]\w*)")
    for rung in root.findall("./Controller/Programs//Rung"):
        for name in call.findall(rung.findtext("Text") or ""):
            for _, _, unit in UNIT_RE.findall(rung.findtext("Comment") or ""):
                unit = unit.strip()
                if units.setdefault(name, unit) != unit:
                    sys.exit("STOP: %s has more than one unit: %r, %r"
                             % (name, units[name], unit))
    return units


def unit_is_blank(tag):
    """True only if the instance has an EngUnit parameter and it is empty."""
    param = tag.get("parameters", {}).get("EngUnit")
    return param is not None and not str(param.get("value") or "").strip()


def fill_units(node, units, problems):
    """Set EngUnit on the instances where it is blank. Return {path: unit}."""
    filled = {}
    for path, tag in instances(node).items():
        if not unit_is_blank(tag):
            continue
        unit = units.get(tag["name"])
        if not unit:
            problems.append("%s: EngUnit is blank and the rung comment gives no units" % path)
            continue
        tag["parameters"]["EngUnit"]["value"] = unit
        filled[path] = unit
    return filled


def aoi_type(tag):
    if tag.get("tagType") != "UdtInstance":
        return None
    name = tag.get("typeId", "").split("/")[-1]
    return name if name in RULES else None


def build(node, ranges, rows, problems, only, prefix=""):
    """Return complete copies of the target instances with the limits set."""
    out = []
    for tag in node.get("tags", []):
        path = prefix + tag["name"]
        if tag.get("tagType") == "Folder":
            sub = build(tag, ranges, rows, problems, only, path + "/")
            if sub:  # an empty folder breaks the import (IGN-2678)
                folder = {k: copy.deepcopy(v) for k, v in tag.items() if k != "tags"}
                folder["tags"] = sub
                out.append(folder)
            continue
        aoi = aoi_type(tag)
        if not aoi or (only and tag["name"] not in only):
            continue
        rng = ranges[aoi].get(tag["name"])
        if rng is None:
            problems.append("%s (%s): no range found in the program" % (path, aoi))
            continue
        have = {m["name"] for m in tag.get("tags", [])}
        missing = [m for m in RULES[aoi]["members"] if m not in have]
        if missing:
            problems.append("%s (%s): members not in the export: %s" % (path, aoi, missing))
            continue
        new = copy.deepcopy(tag)
        for member in new["tags"]:
            if member["name"] in RULES[aoi]["members"]:
                member["engHigh"], member["engLow"] = rng[1], rng[0]
        out.append(new)
        rows.append((path, aoi, rng[0], rng[1], len(RULES[aoi]["members"])))
    return sorted(out, key=lambda t: t["name"])


def instances(node, prefix=""):
    """{path: instance} for every target-type instance under node."""
    found = {}
    for tag in node.get("tags", []):
        if tag.get("tagType") == "Folder":
            found.update(instances(tag, prefix + tag["name"] + "/"))
        elif aoi_type(tag):
            found[prefix + tag["name"]] = tag
    return found


def strip_limits(tag):
    """Copy of an instance without engLow/engHigh on the targeted members."""
    tag = copy.deepcopy(tag)
    for member in tag["tags"]:
        if member["name"] in RULES[aoi_type(tag)]["members"]:
            member.pop("engLow", None)
            member.pop("engHigh", None)
    return tag


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--l5x", required=True, help="full PLC program export")
    ap.add_argument("--tags", required=True, help="Ignition tag export (folder or provider)")
    ap.add_argument("--out", required=True, help="import file to write (must not exist)")
    ap.add_argument("--only", nargs="+", metavar="TAG", help="write only these tag names")
    ap.add_argument("--fill-units", action="store_true",
                    help="also set the EngUnit parameter from the rung comment, only where it is blank")
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit("STOP: output file already exists: " + args.out)

    ranges, units, export_date = read_program(args.l5x)
    with open(args.tags, encoding="utf-8-sig") as f:
        export = json.load(f)

    rows, problems = [], []
    payload = {"tags": build(export, ranges, rows, problems, args.only)}
    not_found = set(args.only or []) - {r[0].split("/")[-1] for r in rows}
    if not_found and not problems:
        problems.append("--only tags not found: %s" % sorted(not_found))
    filled = fill_units(payload, units, problems) if args.fill_units else {}
    if problems or not rows:
        sys.exit("STOP, nothing written:\n  " + "\n  ".join(problems or ["no matching tags"]))

    before = instances(export)
    for path, tag in instances(payload).items():
        want = strip_limits(before[path])
        if path in filled:
            want["parameters"]["EngUnit"]["value"] = filled[path]
        if strip_limits(tag) != want:
            sys.exit("STOP: %s differs from the export beyond the intended changes" % path)

    with open(args.out, "x", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")

    print("Program export date:", export_date)
    for path, aoi, low, high, _ in sorted(rows):
        note = "" if high > low else "   <-- low is not below high"
        print("%-22s %-13s %10g %10g%s" % (path, aoi, low, high, note))
    for aoi in RULES:
        mine = [r for r in rows if r[1] == aoi]
        names = {r[0].split("/")[-1] for r in mine}
        print("%s: %d tags, %d members" % (aoi, len(mine), sum(r[4] for r in mine)))
        only_plc = sorted(set(ranges[aoi]) - names)
        if only_plc and not args.only:
            print("  in the program but not in the tag export:", ", ".join(only_plc))
    if args.fill_units:
        print("EngUnit filled in where blank: %d tags" % len(filled))
        for path in sorted(filled):
            print("  %-22s %s" % (path, filled[path]))
    print("Wrote", args.out)
    print("Import with the '%s' folder selected in the Tag Browser."
          % export.get("name", "exported"))


if __name__ == "__main__":
    main()
