# ignition_view_orphans.py — quick help (TASK_017)

Finds Perspective views on an Ignition 8.3 **Edge** project that no longer
exist on the main project (left behind because a project import never
removes views), and helps clear them out. Only Edge is ever worked on; main
is never changed. Input zips are never modified: `rename` and `delete`
write a new zip, and every run checks the input hashes before and after.
Full write-up: `PLCHelper_Tasks.md`, TASK_017. Step-by-step procedure with
Doug: the `ignition-screen-orphans` skill. For views nothing uses on the
**main** gateway, see the `unused` mode below (TASK_018).

Inputs are project export zips (Designer File > Export, or the gateway's
project export), taken fresh: one from Edge, one from main.

## Run

```
python ignition_view_orphans.py propose --edge "<edge export.zip>" --main "<main export.zip>" --out "<list.csv>"
python ignition_view_orphans.py check   --edge "<edge export.zip>" --list "<list.csv>" --main "<main export.zip>"
python ignition_view_orphans.py rename  --edge "<edge export.zip>" --list "<list.csv>" --out "<new.zip>" [--force]
python ignition_view_orphans.py delete  --edge "<edge export.zip>" --out "<new.zip>" --main "<main export.zip>" [--yes] [--force]
```

- **propose** — every Edge view whose path is not on main. CSV columns
  `view path, already_zz_delete, referenced_by, verdict`. Prints counts,
  views not yet renamed, `zz delete` views that are also on main, dynamic
  view-path bindings, and broken references (to views that exist nowhere).
- **check** — read only. For the reviewed list: views missing from Edge,
  still referenced by kept views, named in a kept dynamic binding, or still
  on main. `--main` is optional but without it the main check is skipped
  (warned). Exit 2 = problems.
- **rename** — new zip with each listed view's own folder (last segment
  only) renamed to `zz delete <name>`. Views already under a `zz delete`
  name or folder are skipped. Refuses, writing nothing, if a target path
  already exists as a view or folder (even with `--force`), or if a listed
  view is still referenced by a kept view (unless `--force`).
- **delete** — new zip without every view or folder with any path segment
  starting `zz delete` (whole subtrees, e.g. a `zz delete BOP_old/` folder).
  Lists them, then asks you to type `DELETE` unless `--yes`. Refuses if one
  is still referenced by a kept view, or (with `--main`) exists on main,
  unless `--force`.

The list for `check` and `rename` is the `propose` CSV with the rows Doug
does not approve deleted (any CSV with a `view path` column, or one path per
line). `--out` must be a new file; it is never overwritten.

## Verdicts

- **PROPOSE** — no kept view, page or dock uses it. Views used only by
  other proposed views are proposed too (repeated until nothing changes).
- **REFERENCED-KEEP** — a kept view, page or dock still uses it;
  `referenced_by` names them.
- **DYNAMIC-REVIEW** — a kept view's bound view path names it; cannot be
  resolved from the export, so look in Designer.

"Kept" means not in the list being checked and not already marked
`zz delete`. `zz delete` is matched without regard to case.

## What counts as a reference

`ia.display.view` `props.path` (not `ia.display.icon`), event action
`config.viewPath` (popups, docks), `params.*` / `props.params.*` strings
equal to a view path (e.g. Pan Zoom View `params.viewPath`),
`openPopup`/`openDock`/`toggleDock`/`navigate` calls with a quoted view
path in any script, page-config `viewPath` (pages, docks, sharedDocks),
session-props, and any other string exactly equal to a view path. Bound
`props.path` is listed as dynamic. Navigation to page URLs is not a view
reference.

## unused — report-only, one main export (TASK_018)

A separate mode for the **main** (live development) gateway: which views
does nothing use? Input is ONE fresh main project export; no Edge
comparison. It writes a CSV and nothing else. A view that looks unused may
simply not be planned in yet, so any rename or delete on main is Doug's, by
hand in Designer, after a fresh gateway backup. Procedure with Doug: the
`ignition-unused-views-main` skill.

```
python ignition_view_orphans.py unused --export "<main export.zip>" --out "<report.csv>"
```

CSV columns `view path, already_zz_delete, referenced_by, page_mapped,
verdict`, sorted UNUSED, UNUSED-CHAIN, DYNAMIC-REVIEW, PAGE-ENTRY. IN-USE
views are counted in the printout but not listed. The printout also lists
the dynamic bindings and broken references (a view embedded or opened that
exists nowhere). `--out` must be a new file and not the input.

- **UNUSED** — nothing references it (a view that only embeds itself
  counts as unused).
- **UNUSED-CHAIN** — referenced only by UNUSED or UNUSED-CHAIN views
  (repeated until nothing changes, so a closed loop of views that only use
  each other lands here); `referenced_by` names those users. It would
  become unused if they were removed.
- **DYNAMIC-REVIEW** — no fixed reference, but a bound view path in a used
  view could build its path (the binding names the view, or holds a literal
  its path starts with, e.g. `'Objects/Pump/' + {x}`). Treated as used.
- **PAGE-ENTRY** — a page URL's view or a dock in page-config, and no other
  view uses it. An entry point, never unused.
- **IN-USE** — referenced by a used view, popup, script, param, page-config
  name or session-props.

"Used" grows outward from page-config and session-props: what they name is
used, then what those views reference, and so on. A bound `props.path` fed
by `view.params.<X>` (the Pan Zoom View pattern) is resolved through the
values passed in: the view's own `params.<X>` default and the parents'
`props.params.<X>` strings are counted as references. A parent that binds
`props.params.<X>` instead of passing a literal is treated as an unresolved
dynamic binding. If an unresolved binding names no view and no folder, the
printout warns that UNUSED is not proof.

## Before using an output zip

Safest is doing the renames and deletes by hand in the Edge Designer from
the list (see the skill). Re-import a script zip only if it was made from an
Edge export taken immediately before, after a gateway backup: an Overwrite
import replaces the whole project.
