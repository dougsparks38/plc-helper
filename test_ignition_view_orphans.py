#!/usr/bin/env python3
"""
Tests for ignition_view_orphans.py (TASK_017). All fixtures are synthetic
project zips built in code; no real project export is read.

Run:  python test_ignition_view_orphans.py
Scratch files go to ./_test_tmp_views/ (git-ignored).
"""

import builtins
import contextlib
import csv
import hashlib
import io
import json
import os
import shutil
import sys
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ignition_view_orphans as m  # noqa: E402

TMP = os.path.join(HERE, "_test_tmp_views")
V = m.VIEWS


def embed(path, **params):
    c = {"type": "ia.display.view", "meta": {"name": "v"}, "props": {"path": path}}
    if params:
        c["props"]["params"] = params
    return c


def view(*children, **extra):
    v = {"root": {"type": "ia.container.flex", "children": list(children)}}
    v.update(extra)
    return v


def popup_button(path):
    return {"type": "ia.input.button", "meta": {"name": "b"}, "events": {"dom": {"onClick": {
        "type": "popup", "scope": "C", "config": {"type": "open", "viewPath": path, "id": "p"}}}}}


def script_button(code):
    return {"type": "ia.input.button", "meta": {"name": "s"}, "events": {"component": {
        "onActionPerformed": {"type": "script", "scope": "G", "config": {"script": code}}}}}


EDGE_VIEWS = {
    "Home/Main": view(
        embed("Objects/Pump"),
        embed("Objects/Nope"),                       # broken: exists nowhere
        popup_button("/Old/C"),
        script_button("\tsystem.perspective.openPopup('x', view='Old/D', params={})"),
        {"type": "ia.display.icon", "props": {"path": "material/Old"}},
        {"type": "ia.display.view", "props": {"path": ""},
         "propConfig": {"props.path": {"binding": {"type": "expr", "config": {
             "expression": "'Old/F' + {view.params.x}"}}}}},
        embed("Zoom/Pan Zoom View")),
    "Objects/Pump": view(),
    "Shell/Header": view(),
    "Zoom/Pan Zoom View": view(params={"viewPath": "Old/G"}),
    "Old/A": view(embed("Old/B")),                    # orphan, embeds Old/B
    "Old/B": view(),                                  # used only by Old/A
    "Old/C": view(),                                  # popup from kept view
    "Old/D": view(),                                  # script from kept view
    "Old/E": view(),                                  # unreferenced
    "Old/F": view(),                                  # named in dynamic binding
    "Old/G": view(),                                  # Pan Zoom params.viewPath
    "Objects/A & B View": view(),                     # unreferenced, odd name
    "Objects/Dup": view(),
    "Objects/zz delete Dup": view(),
    "Shell/zz delete NavBar_old": view(),
    "zz delete Gone/X": view(),
    "zz delete Gone/Sub/Y": view(),
}
MAIN_VIEWS = ["Home/Main", "Objects/Pump", "Shell/Header", "Zoom/Pan Zoom View",
              "Objects/Dup", "Objects/zz delete Dup"]
PAGE_CONFIG = {"pages": {"/": {"viewPath": "Home/Main",
                               "docks": {"top": [{"viewPath": "Shell/Header", "id": "h"}]}}},
               "sharedDocks": {}}


def build_zip(path, views, page_config=PAGE_CONFIG):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("project.json", json.dumps({"title": "t"}))
        for vp, body in views.items():
            z.writestr(V + vp + "/resource.json", json.dumps({"scope": "G"}))
            z.writestr(V + vp + "/view.json", json.dumps(body))
            z.writestr(V + vp + "/thumbnail.png", b"\x89PNG fake")
        z.writestr(V + "Empty/Folder/readme.txt", "plain folder, not a view")
        z.writestr(m.PAGE_CONFIG, json.dumps(page_config))
        z.writestr("ignition/other.json", "{}")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def run(*args, stdin=None):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = m.main(list(args))
    return code, out.getvalue()


def p(name):
    return os.path.join(TMP, name)


class Base(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(TMP, ignore_errors=True)
        os.makedirs(TMP)
        self.edge = p("edge.zip")
        self.main_zip = p("main.zip")
        build_zip(self.edge, EDGE_VIEWS)
        build_zip(self.main_zip, {k: EDGE_VIEWS[k] for k in MAIN_VIEWS})
        self.hashes = (sha(self.edge), sha(self.main_zip))

    def tearDown(self):
        self.assertEqual(self.hashes, (sha(self.edge), sha(self.main_zip)), "input zip changed")
        shutil.rmtree(TMP, ignore_errors=True)

    def write_list(self, name, paths):
        with open(p(name), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["view path", "verdict"])
            for x in paths:
                w.writerow([x, "PROPOSE"])
        return p(name)


class ProposeTests(Base):
    def test_verdicts(self):
        code, out = run("propose", "--edge", self.edge, "--main", self.main_zip, "--out", p("l.csv"))
        self.assertEqual(code, 0)
        with open(p("l.csv"), encoding="utf-8-sig", newline="") as f:
            rows = {r["view path"]: r for r in csv.DictReader(f)}
        v = {k: r["verdict"] for k, r in rows.items()}
        self.assertEqual(v["Old/A"], "PROPOSE")
        self.assertEqual(v["Old/B"], "PROPOSE")              # fixed point
        self.assertEqual(v["Old/C"], "REFERENCED-KEEP")      # popup
        self.assertEqual(v["Old/D"], "REFERENCED-KEEP")      # script
        self.assertEqual(v["Old/E"], "PROPOSE")              # icon path ignored
        self.assertEqual(v["Old/F"], "DYNAMIC-REVIEW")
        self.assertEqual(v["Old/G"], "REFERENCED-KEEP")      # params.viewPath
        self.assertEqual(v["Objects/A & B View"], "PROPOSE")
        self.assertEqual(rows["Old/C"]["referenced_by"], "Home/Main")
        self.assertEqual(rows["zz delete Gone/X"]["already_zz_delete"], "yes")
        self.assertEqual(rows["Old/A"]["already_zz_delete"], "no")
        self.assertNotIn("Objects/zz delete Dup", rows)       # on main too
        self.assertIn("Home/Main -> Objects/Nope  (embed x1)", out)
        self.assertIn("ALSO on main", out)

    def test_refuses_existing_out(self):
        open(p("l.csv"), "w").close()
        with self.assertRaises(SystemExit):
            run("propose", "--edge", self.edge, "--main", self.main_zip, "--out", p("l.csv"))


class CheckTests(Base):
    def test_clean(self):
        lst = self.write_list("ok.csv", ["Old/A", "Old/B", "Old/E"])
        code, out = run("check", "--edge", self.edge, "--list", lst, "--main", self.main_zip)
        self.assertEqual(code, 0, out)

    def test_problems_and_main_warning(self):
        lst = self.write_list("bad.csv", ["Old/B", "Old/C", "Objects/Pump", "Nope/X", "Empty/Folder"])
        code, out = run("check", "--edge", self.edge, "--list", lst, "--main", self.main_zip)
        self.assertEqual(code, 2)
        self.assertIn("Old/B  <-  Old/A", out)               # Old/A not listed -> kept
        self.assertIn("Old/C  <-  Home/Main", out)
        self.assertIn("Empty/Folder (a folder, not a view)", out)
        self.assertIn("Exist on main: 1", out)
        code, out = run("check", "--edge", self.edge, "--list", lst)
        self.assertIn("WARNING: no --main", out)


class RenameTests(Base):
    def test_rename_ok(self):
        lst = self.write_list("r.csv", ["Old/A", "Old/B", "Objects/A & B View", "zz delete Gone/X"])
        code, out = run("rename", "--edge", self.edge, "--list", lst, "--out", p("r.zip"))
        self.assertEqual(code, 0, out)
        with zipfile.ZipFile(self.edge) as a, zipfile.ZipFile(p("r.zip")) as b:
            self.assertIsNone(b.testzip())
            self.assertEqual(b.namelist()[0], "project.json")
            src = {n: a.read(n) for n in a.namelist()}
            dst = {n: b.read(n) for n in b.namelist()}
        moved = {V + "Old/A/": V + "Old/zz delete A/", V + "Old/B/": V + "Old/zz delete B/",
                 V + "Objects/A & B View/": V + "Objects/zz delete A & B View/"}
        expect = {}
        for n, data in src.items():
            for o, nw in moved.items():
                if n.startswith(o):
                    n = nw + n[len(o):]
            expect[n] = data
        self.assertEqual(expect, dst)

    def test_refuse_existing_target_even_forced(self):
        lst = self.write_list("r.csv", ["Objects/Dup"])
        code, out = run("rename", "--edge", self.edge, "--list", lst, "--out", p("r.zip"), "--force")
        self.assertEqual(code, 2)
        self.assertIn("target already exists", out)
        self.assertFalse(os.path.exists(p("r.zip")))

    def test_refuse_referenced_unless_force(self):
        lst = self.write_list("r.csv", ["Old/C"])
        code, out = run("rename", "--edge", self.edge, "--list", lst, "--out", p("r.zip"))
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(p("r.zip")))
        code, out = run("rename", "--edge", self.edge, "--list", lst, "--out", p("r.zip"), "--force")
        self.assertEqual(code, 0, out)
        self.assertIn("FORCED", out)

    def test_refuse_out_equal_input(self):
        lst = self.write_list("r.csv", ["Old/A"])
        with self.assertRaises(SystemExit):
            run("rename", "--edge", self.edge, "--list", lst, "--out", self.edge)


class DeleteTests(Base):
    def test_delete_ok(self):
        code, out = run("delete", "--edge", self.edge, "--out", p("d.zip"), "--yes")
        self.assertEqual(code, 0, out)
        with zipfile.ZipFile(p("d.zip")) as z:
            names = z.namelist()
        self.assertEqual(names[0], "project.json")
        self.assertFalse([n for n in names if "zz delete" in n])
        self.assertIn(V + "Objects/Dup/view.json", names)
        self.assertIn(V + "Empty/Folder/readme.txt", names)
        self.assertIn("folder zz delete Gone  (2 view(s))", out)

    def test_refuse_on_main_unless_force(self):
        code, out = run("delete", "--edge", self.edge, "--out", p("d.zip"), "--yes",
                        "--main", self.main_zip)
        self.assertEqual(code, 2)
        self.assertIn("exists on main: Objects/zz delete Dup", out)
        self.assertFalse(os.path.exists(p("d.zip")))
        code, out = run("delete", "--edge", self.edge, "--out", p("d.zip"), "--yes",
                        "--main", self.main_zip, "--force")
        self.assertEqual(code, 0, out)

    def test_refuse_referenced(self):
        views = dict(EDGE_VIEWS)
        views["Home/Main"] = view(popup_button("Shell/zz delete NavBar_old"))
        build_zip(p("edge2.zip"), views)
        code, out = run("delete", "--edge", p("edge2.zip"), "--out", p("d.zip"), "--yes")
        self.assertEqual(code, 2)
        self.assertIn("still referenced by kept views: Shell/zz delete NavBar_old", out)

    def test_confirmation_required(self):
        real = builtins.input
        builtins.input = lambda prompt="": "no"
        try:
            code, out = run("delete", "--edge", self.edge, "--out", p("d.zip"))
        finally:
            builtins.input = real
        self.assertEqual(code, 1)
        self.assertFalse(os.path.exists(p("d.zip")))


def bound_view(binding, **params):
    """An embedded view whose props.path is bound (dynamic)."""
    c = {"type": "ia.display.view", "props": {"path": ""},
         "propConfig": {"props.path": {"binding": binding}}}
    if params:
        c["props"]["params"] = params
    return c


PROP_VIEWPATH = {"type": "property", "config": {"path": "view.params.viewPath"}}
PROP_TARGET = {"type": "property", "config": {"path": "view.params.target"}}

MAIN_ONLY_VIEWS = {
    "Home/Main": view(
        embed("Objects/Pump"),
        embed("Area One/Sub/Used View"),
        embed("Objects/Missing"),                         # broken
        popup_button("Objects/Popup"),
        script_button("\tsystem.perspective.openPopup('p', 'Objects/Scripted', {})"),
        bound_view({"type": "expr", "config": {"expression": "'Dyn/Pick_' + {view.params.n}"}}),
        dict(embed("Frame/Frame"), propConfig={"props.params.target": {"binding": {
            "type": "expr", "config": {"expression": "'Frame/Target_' + {session.custom.x}"}}}})),
    "Shell/Header": view(embed("Home/Main")),             # Home/Main: page AND embedded
    "Solo/Entry": view(),                                 # page only -> PAGE-ENTRY
    "Zoom/Pan Zoom View": view(bound_view(PROP_VIEWPATH), params={"viewPath": "Area/Big"}),
    "Area/Big": view(),                                   # via Pan Zoom params.viewPath
    "Frame/Frame": view(bound_view(PROP_TARGET), params={"target": ""}),
    "Frame/Target_1": view(),                             # parent binds params.target
    "Objects/Pump": view(),
    "Objects/Pump/Pump Detail": view(),                   # view under a used view path
    "Objects/Popup": view(),
    "Objects/Scripted": view(),
    "Dyn/Pick_A": view(),                                 # literal prefix in binding
    "Dyn/Other": view(),                                  # not reachable by binding
    "Old/A": view(embed("Old/B")),                        # unused
    "Old/B": view(embed("Old/C")),                        # chain
    "Old/C": view(),                                      # chain of a chain
    "Self/Loop": view(embed("Self/Loop")),                # self-embed only
    "Cycle/X": view(embed("Cycle/Y")),                    # cycle, nothing outside
    "Cycle/Y": view(embed("Cycle/X")),
    "Objects/A & B View": view(),
    "Area One/Sub/Used View": view(),                     # folder with sub-views
    "Area One/Sub/Unused View": view(),
    "Objects/zz delete Old": view(),
}
MAIN_ONLY_PAGES = {"pages": {
    "/": {"viewPath": "Home/Main", "docks": {"top": [{"viewPath": "Shell/Header", "id": "h"}]}},
    "/zoom": {"viewPath": "Zoom/Pan Zoom View"},
    "/solo": {"viewPath": "/Solo/Entry"}}, "sharedDocks": {}}


class UnusedTests(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(TMP, ignore_errors=True)
        os.makedirs(TMP)
        self.zip = p("main_only.zip")
        build_zip(self.zip, MAIN_ONLY_VIEWS, MAIN_ONLY_PAGES)
        self.hash = sha(self.zip)

    def tearDown(self):
        self.assertEqual(self.hash, sha(self.zip), "input zip changed")
        shutil.rmtree(TMP, ignore_errors=True)

    def rows(self):
        code, out = run("unused", "--export", self.zip, "--out", p("u.csv"))
        self.assertEqual(code, 0, out)
        with open(p("u.csv"), encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        return rows, out

    def test_verdicts(self):
        rows, out = self.rows()
        v = {r["view path"]: r["verdict"] for r in rows}
        expect = {
            "Old/A": "UNUSED", "Self/Loop": "UNUSED", "Objects/A & B View": "UNUSED",
            "Area One/Sub/Unused View": "UNUSED", "Objects/zz delete Old": "UNUSED",
            "Objects/Pump/Pump Detail": "UNUSED", "Dyn/Other": "UNUSED",
            "Old/B": "UNUSED-CHAIN", "Old/C": "UNUSED-CHAIN",
            "Cycle/X": "UNUSED-CHAIN", "Cycle/Y": "UNUSED-CHAIN",
            "Dyn/Pick_A": "DYNAMIC-REVIEW", "Frame/Target_1": "DYNAMIC-REVIEW",
            "Solo/Entry": "PAGE-ENTRY", "Zoom/Pan Zoom View": "PAGE-ENTRY",
            "Shell/Header": "PAGE-ENTRY",
        }
        self.assertEqual(v, expect)        # IN-USE views are not listed
        for in_use in ("Home/Main", "Area/Big", "Objects/Pump", "Objects/Popup",
                       "Objects/Scripted", "Area One/Sub/Used View", "Frame/Frame"):
            self.assertNotIn(in_use, v)
        self.assertRegex(out, r"IN-USE:\s+7\n")

    def test_columns_and_order(self):
        rows, out = self.rows()
        with open(p("u.csv"), encoding="utf-8-sig", newline="") as f:
            header = next(csv.reader(f))
        self.assertEqual(header, ["view path", "already_zz_delete", "referenced_by",
                                  "page_mapped", "verdict"])
        order = [r["verdict"] for r in rows]
        rank = ["UNUSED", "UNUSED-CHAIN", "DYNAMIC-REVIEW", "PAGE-ENTRY"]
        self.assertEqual(order, sorted(order, key=rank.index))
        r = {x["view path"]: x for x in rows}
        self.assertEqual(r["Old/B"]["referenced_by"], "Old/A")
        self.assertEqual(r["Cycle/X"]["referenced_by"], "Cycle/Y")
        self.assertEqual(r["Self/Loop"]["referenced_by"], "")
        self.assertEqual(r["Objects/zz delete Old"]["already_zz_delete"], "yes")
        self.assertEqual(r["Old/A"]["already_zz_delete"], "no")
        self.assertEqual(r["Solo/Entry"]["page_mapped"], "yes")
        self.assertEqual(r["Solo/Entry"]["referenced_by"], m.PAGE_SRC)
        self.assertEqual(r["Old/A"]["page_mapped"], "no")
        self.assertEqual(r["Dyn/Pick_A"]["referenced_by"], "DYNAMIC: Home/Main")

    def test_summary(self):
        rows, out = self.rows()
        self.assertIn("REPORT ONLY", out)
        self.assertIn("Home/Main -> Objects/Missing  (embed x1)", out)
        self.assertIn("Zoom/Pan Zoom View  root.children[0].propConfig.props.path  "
                      "(view.params.viewPath)", out)
        self.assertIn("Old/B  <- Old/A", out)
        self.assertIn("Broken references from an unused view: none", out)
        self.assertNotIn("Used View  (embed", out)
        self.assertIn("Input unchanged", out)

    def test_refuses_existing_or_input_out(self):
        open(p("u.csv"), "w").close()
        with self.assertRaises(SystemExit):
            run("unused", "--export", self.zip, "--out", p("u.csv"))
        with self.assertRaises(SystemExit):
            run("unused", "--export", self.zip, "--out", self.zip)


if __name__ == "__main__":
    unittest.main(verbosity=2)
