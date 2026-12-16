# Reference: delivering a new or changed Perspective view as an import zip

Purpose: Doug's standard method for getting a new or changed Perspective view into his project, and the checks to run before handing the zip over.
Added 2026-12-16. Sources: Doug's own statement of the method (2026-12-16); the four `Header alarm reset ... 2026_1211.zip` files in `BlueSky\working\archives`; the Blue Sky work log (2026-12-07 to 2026-12-15 entries); the Blue Sky Ignition deploy procedures and the 2026-12-08 `_screenfix.md` checklist (import steps).

Cross-file pointers: "export the view before editing it" (SKILL.md and `references/perspective-templates-and-dropconfig.md`) is about Doug editing a view by hand in Designer; this file is about an agent building the view. The binding rules in `references/perspective-binding-scope-and-errors.md` apply to whatever goes into the view.

---

## When it applies

Any new or changed Perspective view for Doug's projects: a screen, panel, popup, template, embedded view, header or nav bar change. Also a change to page configuration (a new page), which travels the same way.

**Paste-in-Designer component JSON is not the default.** Use it only when Doug asks for it for a one-off. Why: on 2026-12-16 a panel was delivered as paste JSON because this method was not written down; the import zip is what Doug actually uses, and it is the only form that can be checked by script against the whole project before he touches anything.

## The method

1. **Doug takes a fresh full export.** He saves the project in Designer, then File > Export, select all, and puts the zip in the project's `working` folder (for Blue Sky: `BlueSky\working\`). The export file name has the form `<Project>_YYYY-MM-DD_HHMM.zip`. Use the newest one, and say which one (by its time) you built from. Why save first: in Designer an import changes only the open copy until the project is saved, so an unsaved import is missing from the export (2026-12-15, first Edge deploy attempt).
2. **Never edit the original export.** Unpack it into a scratch folder and work on a copy. The original is the "before" for the diff in step 4 and Doug's undo.
3. **Build the view into the copy**, at the same path the project uses:
   - `com.inductiveautomation.perspective/views/<folder>/.../<ViewName>/view.json`
   - `com.inductiveautomation.perspective/views/<folder>/.../<ViewName>/resource.json`
   - For a changed view, edit `view.json` only and leave its `resource.json` exactly as exported. The 2026-12-11 Header zips carried the exported `resource.json` unchanged (scope `G`, version 1, `files: ["view.json"]`, the old `lastModificationSignature` and `lastModification`), and all imported cleanly.
   - For a new view, a `resource.json` is needed too. To confirm with Doug: what goes in it (see the last section).
   - A new page also changes the page configuration resource (`com.inductiveautomation.perspective/page-config/`), which then goes in the zip as well (the 2026-12-08 Development screen zip carried a view, `Shell/NavBar` and page-config).
4. **Build the import zip** holding only the changed resources plus `project.json`, not the whole project:
   - `project.json` at the zip root, copied unchanged from the export (title, description, enabled, inheritable, parent).
   - Each changed or new view's folder (`view.json` and `resource.json`), with paths inside the zip exactly as in the export (forward slashes, no extra top folder).
   - Example, the 2026-12-11 Header zips (3 entries each): `project.json`, `com.inductiveautomation.perspective/views/Shell/Header/resource.json`, `com.inductiveautomation.perspective/views/Shell/Header/view.json`.
   - Why only the changed views: the import merges (same-named resources are overwritten, others are left alone, nothing is deleted), so a small zip changes only what was meant and Doug retests only that.
5. **Check the zip by script before handing it over.** Report each result:
   - The zip opens and lists only the intended entries plus `project.json`.
   - Every `view.json`, `resource.json` and `project.json` parses as JSON.
   - Every expression is balanced (parentheses, braces, quotes). Why: on 2026-12-09 a zip whose JSON parsed still showed "null" and ERROR after import because one expression had an extra `)`.
   - Every bound tag path matches an existing tag (from a current tag export, such as `UDT tags.json` or a tag JSON export Doug provides) or a tag created in the same delivery. If no tag export is available, list the paths as unconfirmed.
   - Every embedded view path and popup `viewPath` points at a view that exists in the export or in the zip.
   - A diff of each zipped file against the same file in the export lists only the intended differences; for a new view, there is no same-named view in the export.
6. **Deliver** into the project's `working` folder, named `<what it does> 2026_MMDD.zip` (examples: `Header alarm reset 2026_1211.zip`; a rebuild of the same change adds a word or `v2`, as in `Header alarm reset grey v2 2026_1211.zip`). The newer zip replaces the older one; move the superseded one to `working\archives`.

## What to tell Doug

- The zip's name and folder, and which export (by time) it was built from.
- The import steps as recorded in his own checklists: in Designer on the main gateway, File > Import, pick the zip, confirm only the expected views are listed, choose Overwrite, then Save.
- **Warning:** do not edit the project between the export and the import. The zip carries the views as they were at export time, so any edit to those views made in between is lost when the zip is imported. Why: on 2026-12-11 a zip built from the 12:16 export put back an old popup path that Doug had changed by importing another zip at 12:30. If he did edit something, he takes a fresh export and the zip is rebuilt from it. (On 2026-12-15 Doug confirmed nobody had edited the views since the export before importing.)
- The few things to test on screen (keep it to what changed).

## Points to confirm with Doug

Not shown in the evidence; do not guess:

1. **`resource.json` for a brand-new view:** whether to copy one from an existing view in the export unchanged (scope `G`, version 1, `files: ["view.json"]`) or to drop its `attributes` block (`lastModificationSignature`, `lastModification`). The evidence only shows changed views keeping their exported `resource.json`.
2. **Import route on other projects:** the recorded steps (Designer File > Import, Overwrite, Save) come from Blue Sky. Whether Doug ever uses the gateway web page import (Platform > System > Projects > Import Project) instead is not recorded; Doug's own Edge deploy notes say not to use it for that job.
3. **Tag export for the tag-path check:** which tag export to use when none is in `working` (ask Doug for a fresh tag JSON export, or list the paths as unconfirmed).
