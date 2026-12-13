"""Compare the Add-On Instruction definitions in two Studio 5000 L5X exports.

Part 1 of the plc-aoi-upgrade-carry-forward skill. Read-only: it opens the two
files for reading and prints a markdown report to stdout. It never writes a
file.

Usage:
    python -I compare_aois.py <source.L5X> <target.L5X>

source = the upgraded program (the one with the improvements)
target = the old program that may need the upgrades
"""

import difflib
import hashlib
import os
import sys
import time
import xml.etree.ElementTree as ET

# Attributes that change without the logic changing; dropped before hashing.
VOLATILE_ATTRS = {
    "EditedDate",
    "EditedBy",
    "SoftwareRevision",
    "CreatedDate",
    "CreatedBy",
    "Use",
}
# Elements dropped before hashing.
VOLATILE_ELEMENTS = {"RevisionNote"}
# Elements that hold descriptive text (descriptions, help, comments).
DESCRIPTION_ELEMENTS = {"Description", "AdditionalHelpText", "Comment", "Comments"}
# System parameters present in every AOI; ignored for rename matching.
SYSTEM_PARAMS = {"EnableIn", "EnableOut"}
PARAM_ATTRS = ("DataType", "Usage", "Required", "Visible", "ExternalAccess")
RENAME_THRESHOLD = 0.5


def is_volatile_attr(name):
    low = name.lower()
    return name in VOLATILE_ATTRS or "signature" in low or "checksum" in low


def is_volatile_element(tag):
    low = tag.lower()
    return tag in VOLATILE_ELEMENTS or "signature" in low or "checksum" in low


def norm_text(text):
    if text is None:
        return ""
    return " ".join(text.split())


def canon(elem, skip=frozenset()):
    """Canonical string of an element, volatile parts and `skip` tags removed."""
    if is_volatile_element(elem.tag) or elem.tag in skip:
        return ""
    attrs = sorted(
        (k, v) for k, v in elem.attrib.items() if not is_volatile_attr(k)
    )
    parts = ["<", elem.tag]
    for k, v in attrs:
        parts.append(" %s=%r" % (k, norm_text(v)))
    parts.append(">")
    parts.append(norm_text(elem.text))
    for child in elem:
        parts.append(canon(child, skip))
    parts.append("</%s>" % elem.tag)
    return "".join(parts)


def descriptions_only(elem, inside=False):
    """Collect all descriptive text in document order, with element paths."""
    out = []
    if is_volatile_element(elem.tag):
        return out
    here = inside or elem.tag in DESCRIPTION_ELEMENTS
    if here:
        out.append("%s|%s|%s" % (elem.tag, elem.attrib.get("Operand", ""),
                                 norm_text(elem.text)))
    for child in elem:
        out.extend(descriptions_only(child, here))
    return out


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def rev_tuple(rev):
    out = []
    for piece in (rev or "").split("."):
        try:
            out.append(int(piece))
        except ValueError:
            out.append(-1)
    return tuple(out)


def load(path):
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        sys.stderr.write("ERROR: could not parse %s as XML: %s\n" % (path, exc))
        sys.exit(2)
    except OSError as exc:
        sys.stderr.write("ERROR: could not read %s: %s\n" % (path, exc))
        sys.exit(2)
    root = tree.getroot()
    controller = root.find("Controller")
    if controller is None:
        sys.stderr.write("ERROR: %s has no Controller element; not a full "
                         "L5X export.\n" % path)
        sys.exit(2)

    aois = {}
    for d in controller.iter("AddOnInstructionDefinition"):
        name = d.attrib.get("Name", "")
        params = []
        pe = d.find("Parameters")
        if pe is not None:
            for p in pe.findall("Parameter"):
                params.append({k: p.attrib.get(k, "") for k in ("Name",) + PARAM_ATTRS})
        local_names = []
        le = d.find("LocalTags")
        if le is not None:
            local_names = [t.attrib.get("Name", "") for t in le.findall("LocalTag")]
        routines = []
        re_ = d.find("Routines")
        if re_ is not None:
            routines = [r.attrib.get("Name", "") for r in re_.findall("Routine")]

        skip = frozenset(DESCRIPTION_ELEMENTS)
        part_fp = {
            "parameters": sha(canon(pe, skip)) if pe is not None else "",
            "local tags": sha(canon(le, skip)) if le is not None else "",
            "logic": sha(canon(re_, skip)) if re_ is not None else "",
            "descriptions": sha("\n".join(descriptions_only(d))),
        }
        # Everything else: header attributes and any other child elements.
        other = [canon(ET.Element(d.tag, d.attrib))]
        for child in d:
            if child.tag not in ("Parameters", "LocalTags", "Routines") \
                    and child.tag not in DESCRIPTION_ELEMENTS:
                other.append(canon(child, skip))
        part_fp["header/other"] = sha("".join(other))

        aois[name] = {
            "name": name,
            "revision": d.attrib.get("Revision", ""),
            "edited": d.attrib.get("EditedDate", ""),
            "params": params,
            "locals": local_names,
            "routines": routines,
            "fingerprint": sha(canon(d)),
            "parts": part_fp,
        }

    # Instance tags: controller scope plus every program scope.
    counts = {}
    tag_lists = [controller.find("Tags")]
    programs = controller.find("Programs")
    if programs is not None:
        for prog in programs.findall("Program"):
            tag_lists.append(prog.find("Tags"))
    for tl in tag_lists:
        if tl is None:
            continue
        for t in tl.findall("Tag"):
            dt = t.attrib.get("DataType", "")
            if dt in aois:
                counts[dt] = counts.get(dt, 0) + 1
    for name in aois:
        aois[name]["instances"] = counts.get(name, 0)

    return {
        "path": path,
        "export_date": root.attrib.get("ExportDate", ""),
        "controller": controller.attrib.get("Name", ""),
        "aois": aois,
    }


def sort_key(name):
    return (name.lower(), name)


def param_diff(src, tgt):
    """Describe parameter differences; source is the upgraded side."""
    s = {p["Name"]: p for p in src["params"]}
    t = {p["Name"]: p for p in tgt["params"]}
    only_s = sorted((n for n in s if n not in t), key=sort_key)
    only_t = sorted((n for n in t if n not in s), key=sort_key)
    lines = []

    # Renamed-looking: same DataType and Usage, similar name.
    renamed = []
    used_t = set()
    for ns in list(only_s):
        best, best_ratio = None, 0.0
        for nt in only_t:
            if nt in used_t:
                continue
            if s[ns]["DataType"] != t[nt]["DataType"] or s[ns]["Usage"] != t[nt]["Usage"]:
                continue
            ratio = difflib.SequenceMatcher(None, ns.lower(), nt.lower()).ratio()
            if ratio > best_ratio:
                best, best_ratio = nt, ratio
        if best is not None and best_ratio >= 0.6:
            renamed.append((best, ns, best_ratio))
            used_t.add(best)
    renamed_s = {r[1] for r in renamed}
    added = [n for n in only_s if n not in renamed_s]
    removed = [n for n in only_t if n not in used_t]

    for n in added:
        lines.append("In source only (would be added): `%s` (%s, %s)"
                     % (n, s[n]["DataType"], s[n]["Usage"]))
    for n in removed:
        lines.append("In target only (not in source): `%s` (%s, %s)"
                     % (n, t[n]["DataType"], t[n]["Usage"]))
    for nt, ns, ratio in sorted(renamed, key=lambda r: sort_key(r[1])):
        lines.append("Looks renamed: target `%s` -> source `%s` (%s, %s; "
                     "name similarity %d%%)"
                     % (nt, ns, s[ns]["DataType"], s[ns]["Usage"], round(ratio * 100)))
    for n in sorted((n for n in s if n in t), key=sort_key):
        changes = []
        for a in PARAM_ATTRS:
            if s[n][a] != t[n][a]:
                changes.append("%s %s -> %s" % (a, t[n][a] or "(blank)", s[n][a] or "(blank)"))
        if changes:
            label = "Type changed" if s[n]["DataType"] != t[n]["DataType"] else "Attribute changed"
            lines.append("%s: `%s` (target -> source): %s" % (label, n, "; ".join(changes)))
    s_order = [p["Name"] for p in src["params"] if p["Name"] in t]
    t_order = [p["Name"] for p in tgt["params"] if p["Name"] in s]
    if s_order != t_order:
        lines.append("Parameter order differs.")
    return lines


def higher(a, b, src_label="source", tgt_label="target"):
    if a == b:
        return "same"
    return src_label if a > b else tgt_label


def fmt_file(path):
    mtime = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(path)))
    return mtime


def jaccard(a, b):
    sa = {p["Name"].lower() for p in a["params"] if p["Name"] not in SYSTEM_PARAMS}
    sb = {p["Name"].lower() for p in b["params"] if p["Name"] not in SYSTEM_PARAMS}
    if not sa and not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def main(argv):
    if len(argv) != 3:
        sys.stderr.write("Usage: python -I compare_aois.py <source.L5X> <target.L5X>\n")
        return 1
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    src = load(argv[1])
    tgt = load(argv[2])
    S, T = src["aois"], tgt["aois"]
    out = []
    w = out.append

    w("# AOI comparison")
    w("")
    w("- Source (upgraded): `%s` -- file modified %s, ExportDate %s, %d AOIs"
      % (os.path.basename(src["path"]), fmt_file(src["path"]),
         src["export_date"] or "(none)", len(S)))
    w("- Target (old): `%s` -- file modified %s, ExportDate %s, %d AOIs"
      % (os.path.basename(tgt["path"]), fmt_file(tgt["path"]),
         tgt["export_date"] or "(none)", len(T)))
    w("- Instance counts are AOI instance tags: Tag elements whose DataType is "
      "the AOI name, controller scope plus every program scope (an array tag "
      "counts once).")
    w("- Same/different is decided by a content fingerprint that ignores "
      "EditedDate, EditedBy, SoftwareRevision, CreatedDate, CreatedBy, Use, "
      "RevisionNote and signature/checksum values. Descriptions and help text "
      "count.")
    w("")

    common = sorted((n for n in S if n in T), key=sort_key)
    identical = [n for n in common if S[n]["fingerprint"] == T[n]["fingerprint"]]
    different = [n for n in common if S[n]["fingerprint"] != T[n]["fingerprint"]]
    only_s = sorted((n for n in S if n not in T), key=sort_key)
    only_t = sorted((n for n in T if n not in S), key=sort_key)

    w("## Identical (%d)" % len(identical))
    w("")
    if identical:
        w("| AOI | Revision | Source instances | Target instances |")
        w("|---|---|---|---|")
        for n in identical:
            w("| %s | %s | %d | %d |" % (n, S[n]["revision"], S[n]["instances"],
                                        T[n]["instances"]))
    else:
        w("None.")
    w("")

    w("## Different (%d)" % len(different))
    w("")
    if different:
        w("| AOI | Source rev | Target rev | Higher rev | Source edited | "
          "Target edited | Later edit | Source inst. | Target inst. | Parts that differ |")
        w("|---|---|---|---|---|---|---|---|---|---|")
        for n in different:
            a, b = S[n], T[n]
            parts = [p for p in ("parameters", "local tags", "logic",
                                 "descriptions", "header/other")
                     if a["parts"][p] != b["parts"][p]]
            w("| %s | %s | %s | %s | %s | %s | %s | %d | %d | %s |" % (
                n, a["revision"], b["revision"],
                higher(rev_tuple(a["revision"]), rev_tuple(b["revision"])),
                a["edited"], b["edited"], higher(a["edited"], b["edited"]),
                a["instances"], b["instances"], ", ".join(parts) or "(other)"))
        w("")
        w("### Parameter differences")
        w("")
        for n in different:
            lines = param_diff(S[n], T[n])
            w("**%s**" % n)
            if lines:
                for line in lines:
                    w("- %s" % line)
            else:
                w("- No parameter differences.")
            w("")
    else:
        w("None.")
        w("")

    w("## One program only")
    w("")
    for label, names, side, n_label in (
            ("Source only", only_s, S, "Source instances"),
            ("Target only", only_t, T, "Target instances")):
        w("### %s (%d)" % (label, len(names)))
        w("")
        if names:
            w("| AOI | Revision | Edited | %s |" % n_label)
            w("|---|---|---|---|")
            for n in names:
                w("| %s | %s | %s | %d |" % (n, side[n]["revision"], side[n]["edited"],
                                            side[n]["instances"]))
        else:
            w("None.")
        w("")

    w("## Possible renames")
    w("")
    pairs = []
    for ns in only_s:
        for nt in only_t:
            j = jaccard(S[ns], T[nt])
            if j >= RENAME_THRESHOLD:
                pairs.append((ns, nt, j))
    if pairs:
        w("Parameter-name overlap (Jaccard, EnableIn/EnableOut ignored) at or "
          "above %d%%. Possible match, needs your call." % (RENAME_THRESHOLD * 100))
        w("")
        w("| Source AOI | Target AOI | Overlap |")
        w("|---|---|---|")
        for ns, nt, j in sorted(pairs, key=lambda p: (sort_key(p[0]), sort_key(p[1]))):
            w("| %s | %s | %d%% |" % (ns, nt, round(j * 100)))
    else:
        w("None: no source-only/target-only pair shares %d%% or more of its "
          "parameter names." % (RENAME_THRESHOLD * 100))
    w("")

    w("## Upgrade list")
    w("")
    items = [(n, "update in target (target instances: %d)" % T[n]["instances"])
             for n in different]
    items += [(n, "consider adding (source only; target instances: 0)")
              for n in only_s]
    items.sort(key=lambda i: sort_key(i[0]))
    if items:
        for i, (n, text) in enumerate(items, 1):
            w("%d. ⬜ %s -- %s" % (i, n, text))
    else:
        w("Nothing to upgrade.")

    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
