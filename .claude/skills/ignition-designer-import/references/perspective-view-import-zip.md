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
   - If a changed view got bigger: every place that embeds it was resized (next section), and the size comparison numbers are in the report.
6. **Deliver** into the project's `working` folder, named `<what it does> 2026_MMDD.zip` (examples: `Header alarm reset 2026_1211.zip`; a rebuild of the same change adds a word or `v2`, as in `Header alarm reset grey v2 2026_1211.zip`). The newer zip replaces the older one; move the superseded one to `working\archives`.

## When a view grows: resize every place that embeds it

Added 2026-12-16 at Doug's request; he expects this without being told. When you add something to a view and it gets bigger (taller or wider), it must not show a new scroll bar, or get cut off, once it sits inside the screen it is embedded in. Example: `BOP/ModeSelector` (view `defaultSize` 170 wide x 600 high) is embedded in `BOP/BOP` (a coordinate view, `defaultSize` 1780 x 1134) by the Embedded View component `ModeSelector` at x 1596, y 291, width 170, height 600 (`props.path` `BOP/ModeSelector`, param `Tag_Path` = `[default]BOP/BOP_MODE`); all confirmed from the 2026-12-16 12:01 export. Adding a button to ModeSelector makes it taller than 600, so that component on `BOP/BOP` must grow with it.

What the 8.3 docs say (Embedded Views page and Embedded View component page, official Inductive Automation docs): `useDefaultViewWidth` / `useDefaultViewHeight` decide whether the embedded view keeps its own default size, "using scrollbars if the defaults are too large for the embedded setting", or is scaled from its defaults to fit the component; unwanted scroll bars are usually cured by unchecking them. The docs do not say what a flex-root view does when the component is smaller than its content, so do not rely on scaling to hide the growth: make the component as big as the view. The ModeSelector component in the export sets neither property. Do not change these two properties as a shortcut without asking Doug, because that changes how the view scales on every screen. Sources (fetched 2026-12-16): https://docs.inductiveautomation.com/docs/8.3/ignition-modules/perspective/views-in-perspective/embedded-views and https://www.docs.inductiveautomation.com/docs/8.3/appendix/components/perspective-components/perspective-embedding-palette/perspective-embedded-view.

Steps, every time a view you build or change gets bigger:

1. **Find every embedding.** Search every `view.json` in the export for the changed view's path in an Embedded View component's `props.path` (type `ia.display.view`, at any depth). Also search page configuration and scripts/events for popup calls (`system.perspective.openPopup`) or navigation that name the view, because a popup has its own size. The same applies to a view embedded inside a template or a popup: the template/popup view is a parent too.
2. **Resize each embedding component** so it is at least as large as the changed view's new `defaultSize` in the direction it grew. In a coordinate container that is the component's `position.width` / `position.height` (check the parent root's `props.mode`: in a `percent` container the numbers are fractions, not pixels; the 12:01 export has both `fixed` and `percent` coordinate roots). In a flex container it is the component's `position.basis` (and grow/shrink). For a popup, check the size it is opened with and state that size too. Put the edited parent views in the same import zip, as small text-level edits, and prove by scripted diff that only those components' size/position numbers changed.
3. **Check there is room.** Compare the enlarged component's new bounds with every sibling's bounds in the parent view, including rotated components' bounding boxes and pipes/paths drawn in the root (as done for the BOP/BOP panel placement on 2026-12-16), and the parent view's own `defaultSize` (a root with `style.overflow: hidden`, as on `BOP/BOP`, clips anything past its edge). If it does not fit, do not move other components: ask Doug and propose options.
4. **Compare by script and report the numbers:** the changed view's old and new `defaultSize`, and each embedding component's old and new size and position (and any popup size). Tell Doug to check on screen after import that no scroll bar shows and nothing is cut off.

## What to tell Doug

- The zip's name and folder, and which export (by time) it was built from.
- If a view grew: each parent view and component that was resized, with old and new numbers, and to confirm on screen that no scroll bar appears.
- The import steps as recorded in his own checklists: in Designer on the main gateway, File > Import, pick the zip, confirm only the expected views are listed, choose Overwrite, then Save.
- **Warning:** do not edit the project between the export and the import. The zip carries the views as they were at export time, so any edit to those views made in between is lost when the zip is imported. Why: on 2026-12-11 a zip built from the 12:16 export put back an old popup path that Doug had changed by importing another zip at 12:30. If he did edit something, he takes a fresh export and the zip is rebuilt from it. (On 2026-12-15 Doug confirmed nobody had edited the views since the export before importing.)
- The few things to test on screen (keep it to what changed).

## Points to confirm with Doug

Not shown in the evidence; do not guess:

1. **`resource.json` for a brand-new view:** whether to copy one from an existing view in the export unchanged (scope `G`, version 1, `files: ["view.json"]`) or to drop its `attributes` block (`lastModificationSignature`, `lastModification`). The evidence only shows changed views keeping their exported `resource.json`.
2. **Import route on other projects:** the recorded steps (Designer File > Import, Overwrite, Save) come from Blue Sky. Whether Doug ever uses the gateway web page import (Platform > System > Projects > Import Project) instead is not recorded; Doug's own Edge deploy notes say not to use it for that job.
3. **Tag export for the tag-path check:** which tag export to use when none is in `working` (ask Doug for a fresh tag JSON export, or list the paths as unconfirmed).
