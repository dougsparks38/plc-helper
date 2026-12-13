# Ignition Screen Orphans skill - change history

## 2026-12-13

Restructured to follow skill-creator rules: `description` rewritten with
more triggers; changelog pointer added to the intro; "Never" and "Must"
wording softened with the reason kept; one intro sentence added to the
Refusals section; spaced em dashes in the CSV verdict bullets changed to
" - ". Steps, commands and behavior unchanged.

Removed text, word for word:

Original `description:` line:

```
description: Ignition Screen Orphan Identification and Deletion — find Perspective views left behind on an Ignition 8.3 Edge gateway (views deleted or renamed on the main project survive every main-to-Edge import) and clear them out with Doug, using ignition_view_orphans.py (TASK_017) — propose, review, check, rename to "zz delete", delete. Load when Doug asks about orphaned, leftover, old or "zz delete" screens/views on an Edge gateway, or about cleaning up Edge after a project import. For unused views on the main gateway, use ignition-unused-views-main instead.
```

Folder-rule sentence (Known 8.3.8 bug paragraph):

```
Never create a folder at a deleted view's path; the
script's rename never lands on an existing path.
```

Step 5 (Check):

```
   Must end "OK - no problems found." before going on.
```

Step 6 (Rename in Designer):

```
   gets `zz delete ` in front of its own name only, never a parent folder.
```

Step 2 verdict bullets:

```
   - `PROPOSE` — nothing kept uses it. A view used only by other proposed
     views is also proposed (fixed point); the printout names those users.
   - `REFERENCED-KEEP` — a kept view, page or dock uses it; leave it, or
     fix the user first.
   - `DYNAMIC-REVIEW` — named in a bound view path; Doug checks in Designer.
```
