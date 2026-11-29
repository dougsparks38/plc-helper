#!/usr/bin/env python3
"""
ignition_view_orphans.py -- find and clean up orphaned Perspective views on an
Ignition 8.3 Edge gateway (TASK_017).

The Edge project is kept in step with the main project by exporting main and
importing it into Edge. The import never removes views that were deleted or
renamed on main, so Edge collects leftovers. This tool compares a fresh Edge
project export with a fresh main project export (both zips from the Designer
or gateway) and works only on the Edge side. Main is never changed. No input
zip is ever modified: rename and delete write a NEW zip.

The `unused` subcommand (TASK_018) is separate: it reads ONE main project
export and reports views that nothing uses. It is report-only -- it writes a
CSV and nothing else; any rename or delete on main is done by hand.

Subcommands:
  propose --edge E.zip --main M.zip --out list.csv
  check   --edge E.zip --list list.csv [--main M.zip]
  rename  --edge E.zip --list list.csv --out new.zip [--force]
  delete  --edge E.zip --out new.zip [--main M.zip] [--yes] [--force]
  unused  --export M.zip --out report.csv

Standard library only. Quick help: "ignition_view_orphans - help.md".
"""

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import zipfile

PERSP = "com.inductiveautomation.perspective/"
VIEWS = PERSP + "views/"
PAGE_CONFIG = PERSP + "page-config/config.json"
SESSION_PROPS = PERSP + "session-props/props.json"
ZZ = "zz delete"
ZZ_PREFIX = "zz delete "
PAGE_SRC = "[page-config]"
SESSION_SRC = "[session-props]"

SCRIPT_CALL = re.compile(r"(openPopup|openDock|toggleDock|navigate)\s*\(")
QUOTED = re.compile(r"""(?:u|r)?("([^"\\]|\\.)*"|'([^'\\]|\\.)*')""")


# --------------------------------------------------------------------------
# Loading a project export
# --------------------------------------------------------------------------

class Project(object):
    """One project export zip, read into memory. The file is never written."""

    def __init__(self, path):
        self.path = path
        self.entries = []          # ZipInfo, in zip order
        self.data = {}             # name -> bytes
        with zipfile.ZipFile(path, "r") as z:
            for info in z.infolist():
                self.entries.append(info)
                self.data[info.filename] = z.read(info.filename)
        self.views = {}            # view path -> parsed view.json (or None)
        self.folders = set()       # every folder path under views/ (views too)
        self.bad_json = []
        for name in self.data:
            if not name.startswith(VIEWS) or name.endswith("/"):
                continue
            rel = name[len(VIEWS):]
            parts = rel.split("/")
            for i in range(1, len(parts)):
                self.folders.add("/".join(parts[:i]))
            if parts[-1] == "resource.json" and len(parts) > 1:
                vpath = "/".join(parts[:-1])
                self.views[vpath] = self._json(VIEWS + vpath + "/view.json")
        self.page_config = self._json(PAGE_CONFIG)
        self.session_props = self._json(SESSION_PROPS)

    def _json(self, name):
        raw = self.data.get(name)
        if raw is None:
            return None
        try:
            return json.loads(raw.decode("utf-8-sig"))
        except ValueError as e:
            self.bad_json.append("%s (%s)" % (name, e))
            return None


def is_zz(segment):
    return segment.lower().startswith(ZZ)


def has_zz_segment(path):
    return any(is_zz(s) for s in path.split("/"))


def norm_path(s):
    """A view path as written in a reference: leading slash dropped."""
    return s[1:] if s.startswith("/") else s


# --------------------------------------------------------------------------
# Finding references
# --------------------------------------------------------------------------

class Ref(object):
    def __init__(self, source, target, kind, where):
        self.source = source   # view path, PAGE_SRC or SESSION_SRC
        self.target = target   # referenced view path (normalised)
        self.kind = kind       # embed, popup, param, page, script, string:<key>
        self.where = where     # JSON location, for the report


class Dynamic(object):
    def __init__(self, source, where, text):
        self.source = source
        self.where = where
        self.text = text       # the binding, as JSON text


def walk(node, loc=()):
    """Yield (location tuple, key, value) for every value in a JSON tree."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield loc + (k,), k, v
            for x in walk(v, loc + (k,)):
                yield x
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield loc + (i,), i, v
            for x in walk(v, loc + (i,)):
                yield x


def loc_text(loc):
    out = ""
    for p in loc:
        out += "[%d]" % p if isinstance(p, int) else ("." + p if out else p)
    return out


def call_args(text, start):
    """Text of a call's argument list, from the '(' at start to its match."""
    depth = 0
    i = start
    quote = None
    while i < len(text):
        c = text[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[start + 1:i]
        i += 1
    return text[start + 1:start + 600]


def script_targets(text, known):
    """View paths named as a quoted literal in an openPopup/openDock/
    toggleDock/navigate call. Returns (target, function name) pairs."""
    out = []
    for m in SCRIPT_CALL.finditer(text):
        args = call_args(text, m.end() - 1)
        for q in QUOTED.finditer(args):
            lit = q.group(1)[1:-1]
            p = norm_path(lit)
            if p in known:
                out.append((p, m.group(1)))
    return out


def scan_view(vpath, view, known):
    """References and dynamic bindings inside one view.json."""
    refs = []
    dyn = []
    if not isinstance(view, dict):
        return refs, dyn
    claimed = set()   # locations already classified by a specific rule

    def add(target, kind, loc):
        refs.append(Ref(vpath, target, kind, loc_text(loc)))
        claimed.add(loc)

    # top-level params.* (e.g. Pan Zoom View params.viewPath)
    params = view.get("params")
    if isinstance(params, dict):
        for loc, k, v in walk(params, ("params",)):
            if isinstance(v, str) and norm_path(v) in known:
                add(norm_path(v), "param", loc)

    for loc, k, v in walk(view):
        if not isinstance(v, dict):
            continue
        # embedded views: ONLY type ia.display.view (props.path is also
        # used by ia.display.icon)
        if v.get("type") == "ia.display.view":
            props = v.get("props")
            if isinstance(props, dict):
                p = props.get("path")
                if isinstance(p, str) and p:
                    add(norm_path(p), "embed", loc + ("props", "path"))
                pp = props.get("params")
                if isinstance(pp, dict):
                    for ploc, pk, pv in walk(pp, loc + ("props", "params")):
                        if isinstance(pv, str) and norm_path(pv) in known:
                            add(norm_path(pv), "param", ploc)
            pc = v.get("propConfig")
            if isinstance(pc, dict) and isinstance(pc.get("props.path"), dict) \
                    and "binding" in pc["props.path"]:
                dyn.append(Dynamic(vpath, loc_text(loc + ("propConfig", "props.path")),
                                   json.dumps(pc["props.path"]["binding"])))
                claimed.add(loc + ("propConfig", "props.path"))
        else:
            # any other component's props.params string equal to a view path
            props = v.get("props")
            if "type" in v and isinstance(props, dict) and isinstance(props.get("params"), dict):
                for ploc, pk, pv in walk(props["params"], loc + ("props", "params")):
                    if isinstance(pv, str) and norm_path(pv) in known and ploc not in claimed:
                        add(norm_path(pv), "param", ploc)
            # props.path bound on a non-view component: flag as dynamic only
            # if it is a flex repeater or similar view host
            pc = v.get("propConfig")
            if "type" in v and isinstance(pc, dict) and isinstance(pc.get("props.path"), dict) \
                    and "binding" in pc["props.path"] and v.get("type") != "ia.display.icon":
                dyn.append(Dynamic(vpath, loc_text(loc + ("propConfig", "props.path")),
                                   json.dumps(pc["props.path"]["binding"])))
                claimed.add(loc + ("propConfig", "props.path"))

    # popup and dock actions: config.viewPath under events.<domain>.<event>
    for loc, k, v in walk(view):
        if k == "events" and isinstance(v, dict):
            for eloc, ek, ev in walk(v, loc):
                if ek == "viewPath" and isinstance(ev, str) and ev and \
                        len(eloc) >= 2 and eloc[-2] == "config":
                    add(norm_path(ev), "popup", eloc)

    # script text anywhere
    for loc, k, v in walk(view):
        if isinstance(v, str) and "(" in v and SCRIPT_CALL.search(v):
            for target, fn in script_targets(v, known):
                refs.append(Ref(vpath, target, "script:" + fn, loc_text(loc)))
                claimed.add(loc)

    # safety net: any other string exactly equal to an existing view path
    for loc, k, v in walk(view):
        if isinstance(v, str) and loc not in claimed and norm_path(v) in known:
            key = loc[-1] if not isinstance(loc[-1], int) else "[]"
            refs.append(Ref(vpath, norm_path(v), "string:" + str(key), loc_text(loc)))
    return [r for r in refs if r.target != vpath], dyn


def scan_config(source, doc, known):
    """page-config/config.json or session-props/props.json: every viewPath
    key (pages, docks, sharedDocks) plus the same string safety net."""
    refs = []
    if doc is None:
        return refs
    claimed = set()
    for loc, k, v in walk(doc):
        if k == "viewPath" and isinstance(v, str) and v:
            refs.append(Ref(source, norm_path(v), "page", loc_text(loc)))
            claimed.add(loc)
    for loc, k, v in walk(doc):
        if isinstance(v, str) and loc not in claimed and norm_path(v) in known:
            key = loc[-1] if not isinstance(loc[-1], int) else "[]"
            refs.append(Ref(source, norm_path(v), "string:" + str(key), loc_text(loc)))
    return refs


def collect(project, extra_known=()):
    """All references and dynamic bindings in a project."""
    known = set(project.views) | set(extra_known)
    refs = []
    dyn = []
    for vpath in sorted(project.views):
        r, d = scan_view(vpath, project.views[vpath], known)
        refs.extend(r)
        dyn.extend(d)
    refs.extend(scan_config(PAGE_SRC, project.page_config, known))
    refs.extend(scan_config(SESSION_SRC, project.session_props, known))
    return refs, dyn


def kept_refs_to(target, refs, doomed):
    """Sources that reference target and are not themselves doomed."""
    return sorted({r.source for r in refs if r.target == target and r.source not in doomed})


def dynamic_hits(target, dyns, doomed):
    """Kept dynamic bindings whose text names the view (full path or its
    last segment) -- cannot be resolved, so the view needs a human look."""
    leaf = target.split("/")[-1]
    out = []
    for d in dyns:
        if d.source in doomed:
            continue
        if target in d.text or ('"%s' % leaf) in d.text or ("/%s" % leaf) in d.text:
            out.append(d.source)
    return sorted(set(out))


def fixed_point(candidates, refs, dyns):
    """Start with every candidate doomed; any doomed view referenced by a
    kept source becomes kept, which may make its own references count.
    Repeat until nothing changes. Views flagged DYNAMIC-REVIEW are treated
    as kept (conservative)."""
    doomed = set(candidates)
    verdict = {}
    changed = True
    while changed:
        changed = False
        for c in sorted(doomed):
            if kept_refs_to(c, refs, doomed):
                doomed.discard(c)
                verdict[c] = "REFERENCED-KEEP"
                changed = True
            elif dynamic_hits(c, dyns, doomed):
                doomed.discard(c)
                verdict[c] = "DYNAMIC-REVIEW"
                changed = True
    for c in doomed:
        verdict[c] = "PROPOSE"
    return doomed, verdict


def broken_refs(refs, edge, main_views):
    """Kept references to a view that exists in neither project."""
    every = set(edge.views) | set(main_views)
    out = []
    for r in refs:
        if r.kind.startswith("string:"):
            continue
        if r.target not in every:
            out.append(r)
    return out


# --------------------------------------------------------------------------
# Lists and output zips
# --------------------------------------------------------------------------

def read_list(path):
    """View paths from a CSV with a 'view path' column (the propose output,
    rows Doug does not approve deleted), or one path per line."""
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        text = f.read()
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        return []
    first = next(csv.reader([lines[0]]))
    out = []
    if "view path" in [h.strip().lower() for h in first]:
        idx = [h.strip().lower() for h in first].index("view path")
        for row in csv.reader(lines[1:]):
            if len(row) > idx and row[idx].strip():
                out.append(norm_path(row[idx].strip()))
    else:
        for l in lines:
            out.append(norm_path(next(csv.reader([l]))[0].strip()))
    seen = set()
    uniq = []
    for p in out:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return uniq


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_out_path(out, inputs):
    out_abs = os.path.normcase(os.path.abspath(out))
    for p in inputs:
        if p and os.path.normcase(os.path.abspath(p)) == out_abs:
            sys.exit("ERROR: --out must not be an input file: %s" % out)
    if os.path.exists(out):
        sys.exit("ERROR: --out already exists (never overwritten): %s" % out)


def write_zip(project, out, rename_map=None, drop_prefixes=()):
    """Write a new zip: project.json first, every other entry copied byte for
    byte (same name, date, attributes, DEFLATE), with folder renames and
    dropped subtrees applied. No directory entries are written."""
    rename_map = rename_map or {}
    order = sorted(project.entries, key=lambda i: 0 if i.filename == "project.json" else 1)
    written = 0
    try:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for info in order:
                name = info.filename
                if name.endswith("/"):
                    continue
                if any(name.startswith(p) for p in drop_prefixes):
                    continue
                new = name
                for old_pre, new_pre in rename_map.items():
                    if name.startswith(old_pre):
                        new = new_pre + name[len(old_pre):]
                        break
                ni = zipfile.ZipInfo(new, date_time=info.date_time)
                ni.compress_type = zipfile.ZIP_DEFLATED
                ni.external_attr = info.external_attr
                ni.create_system = info.create_system
                with z.open(ni, "w") as dest:
                    dest.write(project.data[name])
                written += 1
    except Exception:
        if os.path.exists(out):
            os.remove(out)
        raise
    with zipfile.ZipFile(out, "r") as z:
        bad = z.testzip()
        if bad:
            sys.exit("ERROR: written zip failed its CRC check at %s" % bad)
        if "project.json" not in z.namelist():
            sys.exit("ERROR: written zip has no project.json at its root")
    return written


def guard_inputs(paths):
    return {p: sha256(p) for p in paths if p}


def confirm_inputs_unchanged(before):
    for p, h in before.items():
        if sha256(p) != h:
            sys.exit("ERROR: input file changed during the run: %s" % p)


# --------------------------------------------------------------------------
# Subcommands
# --------------------------------------------------------------------------

def cmd_propose(a):
    check_csv_out(a.out, [a.edge, a.main])
    before = guard_inputs([a.edge, a.main])
    edge = Project(a.edge)
    main = Project(a.main)
    refs, dyns = collect(edge)
    candidates = sorted(set(edge.views) - set(main.views))
    doomed, verdict = fixed_point(candidates, refs, dyns)

    with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["view path", "already_zz_delete", "referenced_by", "verdict"])
        for c in candidates:
            by = kept_refs_to(c, refs, doomed) if verdict[c] != "DYNAMIC-REVIEW" \
                else ["DYNAMIC: " + s for s in dynamic_hits(c, dyns, doomed)]
            w.writerow([c, "yes" if has_zz_segment(c) else "no", ";".join(by), verdict[c]])

    common = set(edge.views) & set(main.views)
    print("Edge views:      %d" % len(edge.views))
    print("Main views:      %d" % len(main.views))
    print("In both:         %d" % len(common))
    print("Edge only:       %d  (orphan candidates)" % len(candidates))
    print("  already zz delete: %d" % sum(1 for c in candidates if has_zz_segment(c)))
    print("  not yet renamed:   %d" % sum(1 for c in candidates if not has_zz_segment(c)))
    for v in ("PROPOSE", "REFERENCED-KEEP", "DYNAMIC-REVIEW"):
        print("  %-17s %d" % (v + ":", sum(1 for c in candidates if verdict[c] == v)))
    zz_on_main = sorted(p for p in common if has_zz_segment(p))
    if zz_on_main:
        print("'zz delete' views that are ALSO on main (not orphans; delete on main first, "
              "or the next import brings them back): %d" % len(zz_on_main))
        for p in zz_on_main:
            print("    " + p)
    main_only = sorted(set(main.views) - set(edge.views))
    if main_only:
        print("Main only (not on Edge; import not done?): %d" % len(main_only))
        for p in main_only:
            print("    " + p)
    print("")
    print("Not yet renamed:")
    for c in candidates:
        if not has_zz_segment(c):
            note = ""
            only_doomed = sorted({r.source for r in refs if r.target == c})
            if verdict[c] == "PROPOSE" and only_doomed:
                note = "  (used only by views also proposed: %s)" % "; ".join(only_doomed)
            print("  %-16s %s%s" % (verdict[c], c, note))
    kept_dyn = [d for d in dyns if d.source not in doomed]
    if kept_dyn:
        print("")
        print("Dynamic view-path bindings in kept views (cannot be resolved; review): %d" % len(kept_dyn))
        for d in kept_dyn:
            note = ""
            if '"view.params.' in d.text:
                note = "  (bound to view.params; the parents' params values are counted as param references)"
            print("  %s  %s%s" % (d.source, d.where, note))
    all_broken = broken_refs(refs, edge, main.views)
    for label, group in (("kept view", [r for r in all_broken if r.source not in doomed]),
                         ("proposed view", [r for r in all_broken if r.source in doomed])):
        print("")
        if not group:
            print("Broken references from a %s: none" % label)
            continue
        print("Broken references (%s -> view that exists nowhere): %d" % (label, len(group)))
        counts = {}
        for r in group:
            counts.setdefault((r.source, r.target, r.kind), 0)
            counts[(r.source, r.target, r.kind)] += 1
        for (s, t, k), n in sorted(counts.items()):
            print("  %s -> %s  (%s x%d)" % (s, t, k, n))
    for b in edge.bad_json + main.bad_json:
        print("WARNING: could not parse " + b)
    confirm_inputs_unchanged(before)
    print("")
    print("CSV written: " + a.out)
    return 0


def check_csv_out(out, inputs):
    out_abs = os.path.normcase(os.path.abspath(out))
    for p in inputs:
        if p and os.path.normcase(os.path.abspath(p)) == out_abs:
            sys.exit("ERROR: --out must not be an input file: %s" % out)
    if os.path.exists(out):
        sys.exit("ERROR: --out already exists (never overwritten): %s" % out)


def list_problems(edge, listed, main):
    """Shared checks for check and rename."""
    refs, dyns = collect(edge)
    # not kept: the listed views plus every view already marked 'zz delete'
    listed_set = set(listed) | {v for v in edge.views if has_zz_segment(v)}
    missing = [p for p in listed if p not in edge.views]
    referenced = {}
    dynamic = {}
    for p in listed:
        if p in edge.views:
            by = kept_refs_to(p, refs, listed_set)
            if by:
                referenced[p] = by
            dh = dynamic_hits(p, dyns, listed_set)
            if dh:
                dynamic[p] = dh
    on_main = [p for p in listed if main is not None and p in main.views]
    return missing, referenced, dynamic, on_main


def cmd_check(a):
    before = guard_inputs([a.edge, a.main, a.list])
    edge = Project(a.edge)
    main = Project(a.main) if a.main else None
    listed = read_list(a.list)
    missing, referenced, dynamic, on_main = list_problems(edge, listed, main)
    print("Listed views: %d" % len(listed))
    if main is None:
        print("WARNING: no --main given; views that still exist on main are NOT checked.")
    print("Missing from Edge: %d" % len(missing))
    for p in missing:
        what = " (a folder, not a view)" if p in edge.folders else ""
        print("  " + p + what)
    print("Still referenced by kept views: %d" % len(referenced))
    for p, by in sorted(referenced.items()):
        print("  %s  <-  %s" % (p, "; ".join(by)))
    print("Named in a kept dynamic binding (review): %d" % len(dynamic))
    for p, by in sorted(dynamic.items()):
        print("  %s  <-  %s" % (p, "; ".join(by)))
    if main is not None:
        print("Exist on main: %d" % len(on_main))
        for p in on_main:
            print("  " + p)
    confirm_inputs_unchanged(before)
    problems = len(missing) + len(referenced) + len(dynamic) + len(on_main)
    print("")
    print("OK - no problems found." if problems == 0 else "Problems found: %d" % problems)
    return 0 if problems == 0 else 2


def cmd_rename(a):
    check_out_path(a.out, [a.edge, a.list])
    before = guard_inputs([a.edge, a.list])
    edge = Project(a.edge)
    listed = read_list(a.list)
    missing, referenced, dynamic, _ = list_problems(edge, listed, None)
    errors = []
    for p in missing:
        errors.append("not a view on Edge: %s" % p)
    for p, by in sorted(referenced.items()):
        if not a.force:
            errors.append("still referenced by kept views (use --force to rename anyway): %s <- %s"
                          % (p, "; ".join(by)))
    rename_map = {}
    plan = []
    skipped = []
    targets = set()
    for p in listed:
        if p not in edge.views:
            continue
        parts = p.split("/")
        if has_zz_segment(p):   # own name or a parent folder already prefixed
            skipped.append(p)
            continue
        newp = "/".join(parts[:-1] + [ZZ_PREFIX + parts[-1]])
        if newp in edge.views or newp in edge.folders:
            errors.append("target already exists, refusing to rename onto it: %s -> %s" % (p, newp))
            continue
        if newp in targets:
            errors.append("two views would be renamed to the same path: %s" % newp)
            continue
        sub = [n for n in edge.data if n.startswith(VIEWS + p + "/")
               and "/" in n[len(VIEWS + p + "/"):]]
        if sub:
            errors.append("view folder holds sub-folders, refusing: %s" % p)
            continue
        targets.add(newp)
        rename_map[VIEWS + p + "/"] = VIEWS + newp + "/"
        plan.append((p, newp))
    for p, by in sorted(dynamic.items()):
        print("WARNING: named in a kept dynamic binding (review): %s <- %s" % (p, "; ".join(by)))
    if errors:
        print("REFUSED - nothing written:")
        for e in errors:
            print("  " + e)
        confirm_inputs_unchanged(before)
        return 2
    for p in skipped:
        print("skip (already zz delete): " + p)
    for p, n in plan:
        forced = "  [FORCED: still referenced]" if p in referenced else ""
        print("rename: %s  ->  %s%s" % (p, n, forced))
    if not plan:
        print("Nothing to rename - no zip written.")
        confirm_inputs_unchanged(before)
        return 0
    n = write_zip(edge, a.out, rename_map=rename_map)
    confirm_inputs_unchanged(before)
    print("Renamed %d view folder(s). Wrote %d entries to %s" % (len(plan), n, a.out))
    return 0


def zz_items(edge):
    """Top-level zz-delete items: each view or folder path cut at its first
    'zz delete' segment."""
    items = set()
    for f in edge.folders:
        parts = f.split("/")
        for i, s in enumerate(parts):
            if is_zz(s):
                items.add("/".join(parts[:i + 1]))
                break
    return sorted(items)


def cmd_delete(a):
    check_out_path(a.out, [a.edge, a.main])
    before = guard_inputs([a.edge, a.main])
    edge = Project(a.edge)
    main = Project(a.main) if a.main else None
    items = zz_items(edge)
    if not items:
        print("No 'zz delete' views or folders found - no zip written.")
        return 0
    doomed = {v for v in edge.views if any(v == i or v.startswith(i + "/") for i in items)}
    refs, dyns = collect(edge)
    errors = []
    warnings = []
    for v in sorted(doomed):
        by = kept_refs_to(v, refs, doomed)
        if by:
            errors.append("still referenced by kept views: %s <- %s" % (v, "; ".join(by)))
        dh = dynamic_hits(v, dyns, doomed)
        if dh:
            warnings.append("named in a kept dynamic binding (review): %s <- %s" % (v, "; ".join(dh)))
        if main is not None:
            if v in main.views:
                errors.append("exists on main: %s" % v)
            stripped = "/".join(s[len(ZZ):].lstrip() if is_zz(s) else s for s in v.split("/"))
            if stripped != v and stripped in main.views:
                warnings.append("main still has the un-prefixed name %s (for %s)" % (stripped, v))
    if main is None:
        warnings.append("no --main given; views that still exist on main are NOT checked.")
    print("Items to delete (whole subtrees):")
    for i in items:
        nviews = sum(1 for v in doomed if v == i or v.startswith(i + "/"))
        kind = "view" if i in edge.views else "folder"
        print("  %-6s %s  (%d view(s))" % (kind, i, nviews))
    print("Views removed: %d" % len(doomed))
    for w in warnings:
        print("WARNING: " + w)
    if errors:
        if a.force:
            for e in errors:
                print("FORCED: " + e)
        else:
            print("REFUSED (use --force to delete anyway) - nothing written:")
            for e in errors:
                print("  " + e)
            confirm_inputs_unchanged(before)
            return 2
    if not a.yes:
        try:
            answer = input("Type DELETE to write a new zip without these items: ")
        except EOFError:
            answer = ""
        if answer.strip() != "DELETE":
            print("Not confirmed - nothing written.")
            confirm_inputs_unchanged(before)
            return 1
    drops = tuple(VIEWS + i + "/" for i in items)
    n = write_zip(edge, a.out, drop_prefixes=drops)
    confirm_inputs_unchanged(before)
    print("Wrote %d entries (%d removed) to %s"
          % (n, sum(1 for e in edge.entries if e.filename.startswith(drops)), a.out))
    return 0


# --------------------------------------------------------------------------
# unused (TASK_018): one main export, report only
# --------------------------------------------------------------------------

UNUSED_ORDER = ("UNUSED", "UNUSED-CHAIN", "DYNAMIC-REVIEW", "PAGE-ENTRY", "IN-USE")


def binding_param(text):
    """For a property binding to view.params.<X>, return X; else None."""
    try:
        b = json.loads(text)
    except ValueError:
        return None
    if isinstance(b, dict) and b.get("type") == "property":
        path = (b.get("config") or {}).get("path")
        if isinstance(path, str) and path.startswith("view.params."):
            return path[len("view.params."):].split(".")[0]
    return None


def passed_param_bindings(project, fed):
    """Dynamic bindings that feed a view-path param. fed maps a view path to
    the param names its own props.path binding reads (view.params.<X>). A
    parent that embeds that view and BINDS props.params.<X> (instead of
    passing a literal, which is counted as a reference) is a dynamic path
    too. Repeats while a passed binding is itself view.params-fed."""
    out = []
    seen = set()
    changed = True
    while changed:
        changed = False
        for vpath in sorted(project.views):
            view = project.views[vpath]
            if not isinstance(view, dict):
                continue
            for loc, k, v in walk(view):
                if not isinstance(v, dict) or v.get("type") != "ia.display.view":
                    continue
                props = v.get("props")
                pc = v.get("propConfig")
                if not isinstance(props, dict) or not isinstance(pc, dict):
                    continue
                child = props.get("path")
                if not isinstance(child, str) or norm_path(child) not in fed:
                    continue
                for x in sorted(fed[norm_path(child)]):
                    key = "props.params." + x
                    if isinstance(pc.get(key), dict) and "binding" in pc[key]:
                        where = loc_text(loc + ("propConfig", key))
                        if (vpath, where) in seen:
                            continue
                        seen.add((vpath, where))
                        text = json.dumps(pc[key]["binding"])
                        out.append(Dynamic(vpath, where, text))
                        y = binding_param(text)
                        if y is not None and y not in fed.get(vpath, set()):
                            fed.setdefault(vpath, set()).add(y)
                            changed = True
    return out


def binding_literals(text):
    """Every string in a binding, plus quoted literals inside expressions."""
    try:
        b = json.loads(text)
    except ValueError:
        return []
    out = []
    for loc, k, v in walk(b):
        if isinstance(v, str):
            out.append(v)
            for q in QUOTED.finditer(v):
                out.append(q.group(1)[1:-1])
    return out


def dyn_reach(target, unresolved, doomed):
    """Kept unresolved dynamic bindings that could plausibly build target's
    path: the binding names the full path, the view's own name, or holds a
    literal that target's path starts with (e.g. 'Objects/Pump/' + {x})."""
    leaf = target.split("/")[-1]
    out = set()
    for d in unresolved:
        if d.source in doomed:
            continue
        hit = target in d.text or ('"%s' % leaf) in d.text or ("/%s" % leaf) in d.text
        if not hit:
            for lit in binding_literals(d.text):
                lit = norm_path(lit.strip())
                if len(lit) >= 3 and "/" in lit and target.startswith(lit):
                    hit = True
                    break
        if hit:
            out.add(d.source)
    return sorted(out)


def classify_unused(project):
    """Verdict for every view in one export. Returns (verdict, info) where
    info holds refs, the dynamic bindings split into params-fed and
    unresolved, the doomed set and the page-mapped set."""
    refs, dyns = collect(project)
    fed = {}
    for d in dyns:
        x = binding_param(d.text)
        if x is not None:
            fed.setdefault(d.source, set()).add(x)
    dyns = dyns + passed_param_bindings(project, fed)
    params_fed = [d for d in dyns if binding_param(d.text) is not None]
    unresolved = [d for d in dyns if binding_param(d.text) is None]
    page_mapped = {r.target for r in refs if r.source == PAGE_SRC and r.kind == "page"}

    # Fixed point: every view starts doomed. page-config and session-props
    # are never doomed, so whatever they name is kept, and so on outward.
    doomed = set(project.views)
    changed = True
    while changed:
        changed = False
        for c in sorted(doomed):
            if kept_refs_to(c, refs, doomed) or dyn_reach(c, unresolved, doomed):
                doomed.discard(c)
                changed = True

    verdict = {}
    for v in project.views:
        if v in doomed:
            anyref = any(r.target == v for r in refs) or dyn_reach(v, unresolved, set())
            verdict[v] = "UNUSED-CHAIN" if anyref else "UNUSED"
            continue
        by = kept_refs_to(v, refs, doomed)
        by_views = [s for s in by if s not in (PAGE_SRC, SESSION_SRC)]
        if by_views or SESSION_SRC in by:
            verdict[v] = "IN-USE"
        elif v in page_mapped:
            verdict[v] = "PAGE-ENTRY"
        elif PAGE_SRC in by:
            verdict[v] = "IN-USE"      # named in page-config other than viewPath
        else:
            verdict[v] = "DYNAMIC-REVIEW"
    info = {"refs": refs, "params_fed": params_fed, "unresolved": unresolved,
            "doomed": doomed, "page_mapped": page_mapped}
    return verdict, info


def cmd_unused(a):
    check_csv_out(a.out, [a.export])
    before = guard_inputs([a.export])
    proj = Project(a.export)
    verdict, info = classify_unused(proj)
    refs = info["refs"]
    doomed = info["doomed"]
    unresolved = info["unresolved"]

    def referenced_by(v):
        if verdict[v] == "DYNAMIC-REVIEW":
            return ["DYNAMIC: " + s for s in dyn_reach(v, unresolved, doomed)]
        if verdict[v] in ("UNUSED", "UNUSED-CHAIN"):
            return sorted({r.source for r in refs if r.target == v})
        return kept_refs_to(v, refs, doomed)

    listed = sorted((v for v in proj.views if verdict[v] != "IN-USE"),
                    key=lambda v: (UNUSED_ORDER.index(verdict[v]), v.lower(), v))
    with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["view path", "already_zz_delete", "referenced_by", "page_mapped", "verdict"])
        for v in listed:
            w.writerow([v, "yes" if has_zz_segment(v) else "no", ";".join(referenced_by(v)),
                        "yes" if v in info["page_mapped"] else "no", verdict[v]])

    print("REPORT ONLY - nothing in the export or on the gateway is changed.")
    print("UNUSED may simply mean not yet planned in; Doug decides each view.")
    print("")
    print("Views:           %d" % len(proj.views))
    for k in UNUSED_ORDER:
        n = sum(1 for v in proj.views if verdict[v] == k)
        z = sum(1 for v in proj.views if verdict[v] == k and has_zz_segment(v))
        print("  %-15s %3d%s" % (k + ":", n, "  (%d already zz delete)" % z if z else ""))
    for k, title in (("UNUSED", "UNUSED (nothing references it):"),
                     ("UNUSED-CHAIN", "UNUSED-CHAIN (used only by unused views):"),
                     ("DYNAMIC-REVIEW", "DYNAMIC-REVIEW (only a bound view path could reach it):"),
                     ("PAGE-ENTRY", "PAGE-ENTRY (page URL or dock only; an entry point, not unused):")):
        group = [v for v in listed if verdict[v] == k]
        print("")
        print("%s %d" % (title, len(group)))
        for v in group:
            zz = "  [zz delete]" if has_zz_segment(v) else ""
            users = ""
            if k in ("UNUSED-CHAIN", "DYNAMIC-REVIEW"):
                users = "  <- " + "; ".join(referenced_by(v))
            print("  %s%s%s" % (v, zz, users))
    print("")
    pf = [d for d in info["params_fed"] if d.source not in doomed]
    print("Dynamic view-path bindings fed by view.params (the values passed in "
          "are counted as references): %d" % len(pf))
    for d in pf:
        print("  %s  %s  (view.params.%s)" % (d.source, d.where, binding_param(d.text)))
    ur = [d for d in unresolved if d.source not in doomed]
    print("Other dynamic view-path bindings in kept views (cannot be resolved): %d" % len(ur))
    for d in ur:
        print("  %s  %s  %s" % (d.source, d.where, d.text[:200]))
    blind = [d for d in ur if not any(dyn_reach(v, [d], set()) for v in proj.views)]
    if blind:
        print("WARNING: %d binding(s) above name no view and no folder; they could build "
              "any path, so UNUSED here is not proof. Check them in Designer." % len(blind))
    every = set(proj.views)
    broken = [r for r in refs if not r.kind.startswith("string:") and r.target not in every]
    for label, group in (("a used view", [r for r in broken if r.source not in doomed]),
                         ("an unused view", [r for r in broken if r.source in doomed])):
        print("")
        if not group:
            print("Broken references from %s: none" % label)
            continue
        print("Broken references (%s -> view that exists nowhere): %d" % (label, len(group)))
        counts = {}
        for r in group:
            counts.setdefault((r.source, r.target, r.kind), 0)
            counts[(r.source, r.target, r.kind)] += 1
        for (s, t, k), n in sorted(counts.items()):
            print("  %s -> %s  (%s x%d)" % (s, t, k, n))
    for b in proj.bad_json:
        print("WARNING: could not parse " + b)
    confirm_inputs_unchanged(before)
    print("")
    print("Input unchanged (SHA-256 checked). CSV written: " + a.out)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find and clean up orphaned Perspective views "
                                             "on an Ignition Edge project export, or report "
                                             "unused views on a main project export.")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("propose", help="list Edge views not on main (CSV)")
    p.add_argument("--edge", required=True)
    p.add_argument("--main", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("check", help="read-only check of an approved list")
    p.add_argument("--edge", required=True)
    p.add_argument("--list", required=True)
    p.add_argument("--main")
    p = sub.add_parser("rename", help="new zip with listed views prefixed 'zz delete '")
    p.add_argument("--edge", required=True)
    p.add_argument("--list", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--force", action="store_true")
    p = sub.add_parser("delete", help="new zip without every 'zz delete' view or folder")
    p.add_argument("--edge", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--main")
    p.add_argument("--yes", action="store_true")
    p.add_argument("--force", action="store_true")
    p = sub.add_parser("unused", help="report-only: views nothing uses, in ONE main export (CSV)")
    p.add_argument("--export", required=True)
    p.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if not a.cmd:
        ap.print_help()
        return 1
    return {"propose": cmd_propose, "check": cmd_check,
            "rename": cmd_rename, "delete": cmd_delete,
            "unused": cmd_unused}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
