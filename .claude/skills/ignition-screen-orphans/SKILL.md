---
name: ignition-screen-orphans
description: Find and clear out orphaned Perspective views on an Ignition 8.3 Edge gateway - views deleted or renamed on the main project survive every main-to-Edge import, so they pile up on Edge. Uses ignition_view_orphans.py (TASK_017) through the steps propose, review with Doug, check, rename to "zz delete", delete. Use this skill whenever Doug asks about orphaned, leftover, old, stale or "zz delete" screens or views on an Edge gateway, about cleaning up Edge after a project import, or about running ignition_view_orphans.py propose, check, rename or delete, even if he does not name the skill. For unused views on the main (development) gateway, use ignition-unused-views-main instead.
---

# Ignition Screen Orphan Identification and Deletion

Tool: `ignition_view_orphans.py` in the PLCHelper folder. Quick help:
`ignition_view_orphans - help.md`. Full write-up: `PLCHelper_Tasks.md`,
TASK_017. Change history: `CHANGELOG.md` in this skill's folder.

**Not the main-gateway skill.** To find views that nothing uses on the main
development gateway (one main export, report only), use "Ignition Unused
View Identification (Main Gateway)" (`ignition-unused-views-main`). Views
Doug deletes on main come back here after the next sync.

## Why orphans happen

Doug keeps Edge in step by exporting the main project and importing it into
Edge. The import adds and updates views but never removes one, so every view
deleted or renamed on main stays on Edge. Only Edge is ever cleaned up.
**Main is never touched, and no input zip is ever modified.**

## The safe route (say this to Doug plainly)

1. Take a fresh gateway backup of the Edge gateway.
2. Take a fresh Edge project export immediately before starting, and a
   fresh main export.
3. Run `propose`, review the list with Doug, run `check`.
4. Do the renames and deletes **by hand in the Edge Designer**, working from
   the list. There is no scripting API for renaming or deleting views, and a
   gateway Overwrite import replaces the whole project, losing anything
   changed on the live Edge since the export was taken.

The `rename` and `delete` output zips are optional. Use one only for a
re-import, and only if it was built from an Edge export taken immediately
before (nothing changed on Edge since), after the gateway backup.

Known 8.3.8 bug: a folder created where a deleted view used to be swallowed
that folder's contents. Do not create a folder at a deleted view's path; the
script's rename never lands on an existing path.

## Steps

Inputs are read-only. Put the CSV and any output zip in the job's working
folder (or the scratchpad for a trial), never over an input. Run Python that
reads export zips with `-I`.

1. **Propose.**
   `python -I ignition_view_orphans.py propose --edge "<edge.zip>" --main "<main.zip>" --out "<list.csv>"`
   Every Edge view not on main is a candidate. Report the printed counts:
   Edge, main, in both, Edge only, already `zz delete`, not yet renamed, and
   the verdict counts.
2. **Read the CSV** (`view path, already_zz_delete, referenced_by,
   verdict`):
   - `PROPOSE` - nothing kept uses it. A view used only by other proposed
     views is also proposed (fixed point); the printout names those users.
   - `REFERENCED-KEEP` - a kept view, page or dock uses it; leave it, or
     fix the user first.
   - `DYNAMIC-REVIEW` - named in a bound view path; Doug checks in Designer.
3. **Report the extras** the printout lists: `zz delete` views that are
   also on main (they must be deleted on main first, or the next import
   brings them back), dynamic bindings, and broken references (views pointing
   at a view that exists nowhere). A broken reference inside a proposed view
   goes away with it.
4. **Review with Doug.** Show the not-yet-renamed views and anything not
   `PROPOSE`. Doug deletes the CSV rows he does not approve; the rest is the
   approved list.
5. **Check** the approved list (read only):
   `python -I ignition_view_orphans.py check --edge "<edge.zip>" --list "<list.csv>" --main "<main.zip>"`
   It must end "OK - no problems found." before going on.
6. **Rename in Designer** (preferred): each approved view not yet prefixed
   gets `zz delete ` in front of its own name only, not a parent folder.
   Let it sit while Doug confirms nothing on Edge broke. Optional script
   equivalent: `rename --edge ... --list ... --out "<new.zip>"`.
7. **Delete in Designer** once Doug is satisfied: every view or folder
   whose name starts `zz delete` (a whole `zz delete` folder goes at once).
   Optional script equivalent, run on a fresh export taken after the
   renames: `delete --edge ... --main ... --out "<new.zip>"` (asks for typed
   `DELETE` unless `--yes`).
8. Take a new Edge export and re-run `propose`; the Edge-only count should
   now be 0 apart from anything Doug chose to keep.

## Refusals (by design)

The script refuses these cases so a mistake cannot remove a view something
still uses:

- `rename` writes nothing if any target already exists as a view or folder
  (no `--force` override) or a listed view is still referenced by a kept
  view (override: `--force`).
- `delete` writes nothing if a `zz delete` view is still referenced by a
  kept view or (with `--main`) exists on main (override: `--force`).
- `--out` must be a new file, never an input.
