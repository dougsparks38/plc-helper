---
name: ignition-designer-import
description: >-
  Ignition Designer and Perspective know-how for PLCHelper. Covers tag History
  for digital vs. analog tags (Deadband Style, Sample Mode, Max Time, Casne
  defaults); importing UDT definitions (TASK_004) and "Import Tags" greyed
  out; replacing a UDT definition that has instances (MergeOverwrite vs.
  Overwrite, override loss); importing tag instances (TASK_005) and the "does
  not have item 'X' for overrides" error; updating existing tag instances from
  the PLC program (TASK_019): engineering high and low limits (EngHigh /
  EngLow, "eng highs and lows", ranges) and blank engineering units (EngUnit);
  and Perspective work: dropConfig UDT drag-and-drop, indirect tag binding
  syntax, reusable equipment views with a Tag_Path parameter, view vs. root
  custom properties, Embedded View params and binding scope,
  Error_ExpressionEval and Error_InvalidPathSyntax (770/777), the tooltip
  self-check, and delivering a view as an import zip.
  Use this whenever Doug configures or reviews tag history, asks to set,
  update or fix engineering highs and lows, limits, ranges or units on
  Ignition tags, imports or troubleshoots a UDT definition or tag-instance
  JSON in Designer, builds, binds or debugs a Perspective view, template,
  embedded view or expression binding, or asks to create, add or change a
  Perspective view, panel, popup, page or screen (or something on one, such as
  a header button or a count), even if he never says "import" or names this
  skill.
---

# Ignition Designer import and Perspective reference

Everyday rules for Ignition tag history, UDT definition and instance
imports, and Perspective template bindings. Each topic below gives the
rules that change what you do, with a short reason. The full original
text (sources, doc and forum quotes, verification notes, worked examples,
open questions) is in `references/`; read the matching file when you need
the evidence, the edge cases or the exact wording.

## Ignition version in use

- A recent job's Edge gateway (Ignition Edge 8.3.8, build b2026071409) and standard gateway both run Ignition **8.3.8**, confirmed 2026-10-05 from the Designer's About box. Read anything here marked as 8.1 only with 8.3.8 in mind; the existing notes have not been re-verified against 8.3.8.
- The Edge gateway's history provider shows as "Edge Historian", and a Historian Core 1.3.8 module is listed as activated there. What that means for the Edge history provider is an **open question, not a conclusion**; keep it open. The exact wording and module list are in `references/tag-history.md`, "Ignition version in use (2026-10-05)".

## Reference files

In `references/` next to this file. None needs loading for everyday work.

| Working on | Read |
|---|---|
| Ignition version facts; tag History settings, the analog findings, the Casne standing defaults and their reasoning | `references/tag-history.md` |
| Backing up a Perspective view; `dropConfig`; indirect tag bindings; building a reusable equipment template; its gotchas and open questions | `references/perspective-templates-and-dropconfig.md` |
| `view` vs. `root` custom properties; Embedded View binding scope; `Error_ExpressionEval` / `Error_InvalidPathSyntax`; the tooltip convention; diagnostic checklists | `references/perspective-binding-scope-and-errors.md` |
| Importing a UDT definition; "Import Tags" greyed out; replacing a definition that has instances; the instance-import override error; the `INTERLOCK_AOI` case | `references/udt-import-replace-and-overrides.md` |
| Setting engineering limits or blank engineering units on existing tag instances; why a partial instance is not safe to import | `references/engineering-limits-and-units.md` |
| Delivering a new or changed Perspective view, panel, popup or page: the import-zip method, zip layout, script checks, resizing every place that embeds a view that grew, what to tell Doug | `references/perspective-view-import-zip.md` |

## Perspective: delivering a new or changed view

When delivering a new or changed Perspective view, read `references/perspective-view-import-zip.md` first. In short: build it into a copy of Doug's fresh full project export and hand over a small, script-checked import zip in the project's `working` folder; Doug must not edit the project between the export and the import. Paste-in-Designer JSON only if Doug asks for it.

- **When a view you build or change grows, resize every place that embeds it** (Embedded View components in other views, templates, popups), in the same zip, so no new scroll bar appears and nothing is cut off on the parent screen. Doug expects this without being told. Check the free room around it, never move other components without asking, and report old and new sizes. Steps: the reference's "When a view grows" section.

## Tag history: digital vs. analog

Rules (detail: `references/tag-history.md`, "Ignition tag History — digital vs. analog configuration" and "Analog-specific findings"):

- These rules say what the History settings mean and which values are correct per signal type. They do not decide *which* members get historized; that stays a per-member engineering decision (see `PLCHelper_Tasks.md` TASK_004's history-tag note and its Hard scope boundary).
- **Deadband Style is the one setting that must differ by signal type.** Digital (`_hwdi`, `_hwdo`, `_scdi`, `_scdo`, `_alm`, any BOOL): **Discrete**. Analog (`_hwai`, `_hwao`, `_scai`, `_scao`, any REAL/Float4): **Analog**, or Discrete. Why: Discrete returns the previous known value (step), while Analog interpolates linearly, which on a Boolean produces meaningless values like 0.4 on a trend.
- Set Discrete explicitly on a BOOL even though `Auto` already picks it, because explicit survives a later data-type change on the member.
- Deadband Mode: Absolute for both (Percent is a percentage of the EU span and is meaningless without one; on a 0–100 span the two are numerically identical).
- **Historical Deadband on a BOOL must be less than 1** (0 or 0.01 both fine). A value of 1 or greater silently suppresses *all* history for that tag, since a BOOL change is exactly 1. When reviewing an inherited UDT, check the deadband's magnitude on digital members, not just the style. A non-zero value below 1 is harmless but inert.
- `Auto` can never give Discrete on a Float. If Discrete is wanted on an analog member, set it explicitly.
- Analog vs. Discrete style on an analog member is a judgment call; Casne has no standing convention on it. The 8.3 docs' "Using Deadband with the Core Historian" note recommends Discrete (or deadband off with Periodic Sample Mode), but it is an 8.3 + Core Historian performance note, not a general correctness rule. Whether it applies depends on the Ignition version and on whether the provider is Core Historian or a SQL provider; do not assume either way.
- Do not invent a Historical Deadband value for an analog tag. The docs give no method; it is an engineering judgment call about how much noise is worth storing.
- **Casne standing default, digital and analog alike (decided 2026-09-04):** Sample Mode **On Change**, Max Time Between Samples **20**, Max Time Units **Minutes**. Why: On Change cannot miss a transition shorter than a polled interval (on an OPC tag it is already bounded by the tag's own scan rate), and the 20-minute forced log makes a dead connection visible as a gap in history instead of silence. This is Casne's own choice, not a documented requirement; the Deadband Style/Mode rules above are the non-optional ones.
- Under **Tag Group** sample mode, the tag group's Max Time overrides the tag's, except when the tag group is on its default values, so the number in the tag editor is not proof it is in force. A Historical Tag Group should run at the same rate as the tag's own Tag Group or slower.

## Perspective: export the view before editing it

(Detail: `references/perspective-templates-and-dropconfig.md`, "Perspective — export the view before editing it".)

- Before editing a Perspective view in Designer, export the view as a backup. The original records this as a note rather than a rule. Why: an edit can remove more than you meant (on 2026-09-11, deleting the `Fault` parameter also deleted `Tag_Path`), and the export is how the view comes back. Same reasoning as the UDT pre-flight export below.

## Perspective: templates, `dropConfig` and indirect bindings

Rules (detail: `references/perspective-templates-and-dropconfig.md`, "Perspective — drag-and-drop UDT-to-template binding..."):

- Applies to Perspective only, not Vision; the differences from Vision are the point.
- Drag-a-UDT-onto-a-template exists as the **view's own `dropConfig` property** (root level of the View object, next to `params`, not on a component). It works only on views set up for it. It has `udts` and `dataTypes` arrays; each entry has `type`, `param` (a view parameter on the same view) and `action` (`path` or `bind`).
- For a reusable equipment template, use the **tag-path-parameter** pattern: (1) one view parameter, e.g. `Tag_Path`, typed string, as the only per-instance input; (2) every internal component property bound with an **Indirect Tag Binding** built from that parameter plus the member name, so no component has its own tag path; (3) `dropConfig.udts[0]` = `{ type: <the UDT>, param: "Tag_Path", action: "path" }`.
- The alternative (Inductive University 8.3): a UDT-typed Object parameter with `action: "bind"` and components bound to `view.params.<param>.<memberName>`. Both are legitimate; pick one per template and do not mix them.
- The drop fills **only** the one parameter named in `param`. It never creates, audits or repairs bindings inside the view, so it is not a safety net against a badly parameterized template.
- **Perspective indirect binding syntax is not Vision's.** Use numbered placeholders, e.g. `[default]Motors/Motor {1}/Amps`, and point each placeholder at a property or view parameter in the binding editor's reference list. Do not rely on typing `{view.params.Tag_Path}` into the indirect tag path field; that was not verified.
- The `{view.params.X}` form is documented for property and expression bindings. Only properties on components in the same view are reachable that way; cross-view sharing goes through session custom properties.
- To audit a template, search the view JSON for any tag path that does not derive from the parameter; in a correct template the equipment identifier appears exactly once, in the parameter. If only one piece of equipment on a screen shows a stray hardcoded path, suspect copy-pasted containers rather than instances of one embedded view.
- Community-grade gotchas, verify on the actual gateway before designing around them: inherited/child UDT instances reportedly not recognized by `dropConfig`; `udts` and `dataTypes` together on one view reportedly leaves the data-type half blank; spaces in UDT member names reportedly break tag-drop bindings (avoid spaces anyway).
- Do not paper over the unresolved points (whether a drop onto an existing embedded view re-points it; whether `{view.params.X}` works in the indirect path field; the gotchas above). They are listed in the reference under "What remains genuinely unresolved".
- No 8.1 vs. 8.3 difference was found for `dropConfig` or indirect tag bindings.

## Perspective: `view` vs. `root` custom properties

Rules (detail: `references/perspective-binding-scope-and-errors.md`, "Perspective — `view` vs. `root` are different objects..."):

- The **View** and the **`root` container** are different objects, each with its own `custom` category. A custom property on `root` is not reachable as `{view.custom.X}`, and vice versa. Getting it backwards gives a bare `Error_ExpressionEval` with no detail.
- Reference syntax, from a nested component:

  | Property lives on | Reference |
  |---|---|
  | View, `params` | `{view.params.MyParam}` |
  | View, `custom` | `{view.custom.MyProp}` |
  | `root` container, `custom` | `{/root.custom.MyProp}` |
  | A named child component | `{/root/Flex_0/Pump.custom.MyProp}` |

- Write the root case as `/root.custom.X`: leading slash, no second slash before `custom`. The grammar: slashes locate the component; the first dot switches into the property namespace. So `{parent.parent.parent.meta.name}`, `{parent/Container/Comp.custom.X}`, `{../../custom.X}` and `{/root/custom.X}` are all invalid.
- Keep component names identifier-safe (`Fault_Panel`, not `Fault Panel`) in any view whose components reference each other; spaces or dashes break path resolution.
- Never bind `meta.name` on a component that appears in another binding's path. Those bindings return null at session startup, and the failure does not show in the Designer.
- To diagnose, click the view node and then the `root` node in the Project Browser and see which one lists the property; in an exported `view.json`, View custom sits at the top level beside `params` and `root`, root custom sits inside `root`.
- Put a view-wide computed value on the **View's** `custom` category and reference it as `{view.custom.X}` (the docs and two IA staff recommend this; it survives restructuring under root). Root custom with `{/root.custom.X}` is also valid; be consistent within a project and never mix the two spellings for one value. Use `session.custom.X` only when the value must be shared across pages.
- Chained bindings are normal; when one errors, suspect a wrong scope keyword, not the chaining.
- A binding error that sits steadily in the preview is a path/syntax problem; evaluation order causes only transient flicker. Use the 8.1.21 "wait on all" option on Expression *Structure* bindings only for genuine flicker, never to fix an unresolvable path.

## Perspective: Embedded View scope, the 770/777 errors, and the tooltip convention

Rules (detail: `references/perspective-binding-scope-and-errors.md`, "Perspective — binding scope on an Embedded View component...", including its subsections on the failure chain and other causes):

- `view.` always means the view the bound component physically sits in, never the view it embeds. A binding **on** an Embedded View component belongs to the parent screen.

  | Where the binding is configured | Reference to `Tag_Path` |
  |---|---|
  | Inside the template, on any of its child components | `{view.params.Tag_Path}` |
  | On the Embedded View component itself, from the parent screen | `{this.props.params.Tag_Path}` |
  | On a sibling of the embedded instance | `{../RB010A_0.props.params.Tag_Path}` |

- Parameters flow parent to child only; nothing reads down into an embedded child's params. If the parent needs the value, the parent must own it and bind it into the instance's `props.params`.
- **Braces belong only to Expression bindings.** In a Property binding's path field write the bare path (`this.props.params.Tag_Path`). Braces in a Property binding become literal path characters and give `Error_InvalidPathSyntax`, so check the binding type before doubting the path.
- `Error_InvalidPathSyntax` (777) means the path text is malformed and never got looked up. `Error_ExpressionEval` (770) means the path parsed, resolved to null, and a downstream function (typically `if()`) rejected the null. A valid path to something that does not exist returns null quietly, not 777. Known 777 triggers: braces in a Property binding path; illegal characters in a component or key name; a runtime-built path that came out malformed because a null was spliced into it.
- Name components like JavaScript identifiers: letters, digits, underscore (`RB010A_0`, not `RB010A-0`).
- Read `Error_ExpressionEval` on an `if()` as "something inside me is null". First suspect an unresolving property reference; `tag()` before its first value arrives gives the same error. Other causes, in order: a typo or case mismatch (paths are case-sensitive), a `tag()` path that does not resolve (preview the `tag(Concat(...))` fragment alone), a non-Boolean in `if()`.
- Wrap with `coalesce(x, false)` only after the path is fixed and previews correctly, because `coalesce` also masks a wrong path forever.
- Use the binding editor's property-picker button instead of hand-typing paths; it gets the scope and the braces right.
- **Tooltip convention (Doug's standing pattern for every equipment template):** show the bound tag path in the tooltip so a mis-parameterized instance is visible on hover. Prefer **(a)** inside the template, an Expression binding on `meta.tooltip.text`: `{view.params.Tag_Path}`, and enable `meta.tooltip.enabled`. Every instance inherits it, including `dropConfig` ones. Use **(b)** `{this.props.params.Tag_Path}` on the Embedded View component only when the hover target must be the outer wrapper. The two are not interchangeable. Useful variant for (a): `"Tag: " + coalesce({view.params.Tag_Path}, "UNBOUND")`; "UNBOUND" on a live screen means the parameter was never set.
- When a tooltip binding on an embedded instance errors: check binding type first; confirm the component really is an Embedded View (a Flex Container has no `props.params`, which gives null, not a path error); use the property picker; check names are identifier-safe.
- `[IGN-17677]` (Project Browser tooltip bug) is unrelated to runtime `meta.tooltip.text`; do not chase it.
- No 8.1 vs. 8.3 difference was found for any of this.

## Importing generated UDT definitions

Rules (detail: `references/udt-import-replace-and-overrides.md`, "Importing generated UDT definitions into Ignition Designer"):

- Import through the Tag Browser's **More Options** (hamburger) menu, not right-click → Import Tags. The context-menu route intermittently comes up unavailable in the UDT Definitions tab.
- When Import shows greyed out, check in this order: (1) the selected node is a UDT definition rather than a folder (Import is only enabled on a folder or the provider root); (2) the Tag Provider Selector is on System or Client (field-confirmed as the cause on 2026-09-08, so check it early); (3) the provider does not allow editing (Tag Editing Permissions, Read Only, or a Remote Tag Provider; if so, Add Tag is unavailable too).
- The error `Udt definitions can only be imported in the UDT Definitions tab` usually means the import contains an **empty folder** (IGN-2678, a known bug still reproducing on 8.1.45 and 8.3.1). Check generated JSON for empty folders before believing the message.

## Replacing a UDT definition that already has instances

Rules (detail: `references/udt-import-replace-and-overrides.md`, "Replacing a UDT definition that already has instances"):

- An instance finds its definition **by name** (`typeId`), but its per-member overrides are keyed to **member IDs**. Destroying the definition object destroys those IDs, and overrides are silently dropped.
- **Doug has only ever used `Overwrite`, and has never used `MergeOverwrite` (his word, 2026-12-26).** So import instructions for a definition say `Overwrite`, and the file must carry the complete definition: export the live one first and check no member is missing. The `MergeOverwrite` advice in this section comes from documentation only and is untried by him. Before proposing `MergeOverwrite` for anything, raise it with him first and explain what it does and why.
- **Replace in place:** import the new JSON straight over the existing definition of the same name. The documentation points to **Collision Policy = `MergeOverwrite`** for this (see the bullet above before proposing it). Never delete or rename the definition first; for overrides, rename-first and delete-first are the same operation.
- **Do not apply Doug's "zz delete" rename habit to a UDT definition**; renaming it out of the way is the rename-first procedure. Carry this reminder into every future task that imports an updated UDT definition.
- `Overwrite` (as of 8.1.8) completely replaces a definition and deletes any member missing from the file, so regenerated JSON missing a hand-added member silently removes it. There is no selective-merge option for members.
- Per the documentation, `MergeOverwrite` fits this operation only. To **remove** a property or reset it to default, plain **`Overwrite`** is required, because `MergeOverwrite` leaves absent keys unchanged (example: TASK_010 `fix_alarm_tags.py` rule-9 output; detail in `PLCHelper_Tasks.md` TASK_010). Documented rule of thumb for definitions: changing or adding values → `MergeOverwrite`; removing or resetting → `Overwrite`. It does not apply to tag instances: those use `Overwrite` with complete instances; see "Updating existing tag instances" below.
- Keep configuration on the definition wherever possible and treat per-instance overrides as fragile across any definition replacement (UDT parameter values on instances survive; other property overrides do not). Definition-level config must be present in the regenerated JSON or the import removes it, so TASK_004's output completeness is the real exposure.
- **Pre-flight every time:** export the definition *and* separately export the instances (an instance export does not include the definition); on a production gateway also take a Gateway backup. There is no undo once instances re-bind.
- Override loss on delete-and-re-add is long-standing, staff-described as intended; do not expect a fix. Version specifics (8.1.6 bug, 8.3.1 rename fix) are in the reference.

## Updating existing tag instances: write each one complete

- Start from a **fresh tag export** and write each instance exactly as exported (`parameters`, every member entry, alarms, all other overrides), changing only the intended values. Import with **Collision Policy = `Overwrite`**, the only policy Doug uses; never tell him to choose `MergeOverwrite` for tag instances.
- Never send a partial instance. Why: on 2026-12-25 a file without the `parameters` block, imported with `Overwrite`, blanked Description, DeviceName and EngUnit on a live system and put the members in Error. That is consistent with `Overwrite` replacing a tag with only what the file holds.
- Check by script that nothing else differs from the export, and **test one tag first**. Keep the original export as the restore file.

## Engineering limits and blank engineering units on existing instances

Tool: `generate_ignition_eng_limits.py` (run steps: `generate_ignition_eng_limits - help.md`; detail: `references/engineering-limits-and-units.md`).

- Set `engLow` / `engHigh` on each tag **instance**, never in the UDT, because a UDT change would give every device the same range.
- `LEVELIN3_AOI`: copy the PLC tag's `ENG_Lo` / `ENG_Hi` to `HiHi_scao`, `Hi_scao`, `Lo_scao`, `LoLo_scao` exactly as they are, even 0 and 0. Doug wants a faithful copy and fixes the PLC later; report the odd values, do not skip or correct them.
- `FLOWIN3_AOI`: take the range from the calling rung's comment (`4 to 20 mA = X to Y units`) for `Hi_scao`, `Lo_scao`.
- `CONSPD4_AOI`, `MODVLV_AOI`, `VARSPD_AOI`: skip. For any other type, ask Doug for the source and members.
- Units (`--fill-units`): from the same rung comment, only where `EngUnit` is blank. TASK_005 creates it blank, so expect this after new instances are generated.
- Import with the exported folder selected and Collision Policy `Overwrite`; `Overwrite` with complete instances is the combination proven on 2026-12-25.

## Importing tag instances: "does not have item 'X' for overrides"

Rules (detail: `references/udt-import-replace-and-overrides.md`, "Importing tag *instances* — ..."):

- The error `Bad_Unsupported("The target path '...' does not have item 'X' for overrides, and cannot accept children tags.")` on a TASK_005 instance import means a **member-name mismatch** between the import file and the UDT definition: an instance can hold only parameter values and overrides of members its definition declares, because an instance is not a folder.
- It is not a Collision Policy problem, not the `MergeOverwrite` definition-replacement guidance above (different operation), and not a `--folder-mode flat`/`wrap` problem.
- The error is reported once per target path and names only the **first** offending child; "Error 1 of 9" means nine target paths, and every undeclared member is likely a problem.
- Diagnose in one step: export the target type's **definition** and compare its member names with the `name` values in the import file's per-instance `tags` array. Do not start with the tag at the failing path.
- Fix, in order: (1) strip the per-instance `tags` array (or emit it empty); an instance with just `name` / `tagType` / `typeId` / `parameters` imports cleanly on definition defaults. Do this only when the member entries are bare stubs; check first that none carries an override. (2) Re-import with `Overwrite`. If the instances already exist, put their current parameter values and overrides in the file first, from a fresh export (see "Updating existing tag instances" above): `Overwrite` drops anything missing, and a generated blank `Description` overwrites a hand-typed one. (3) Only if members genuinely must exist, fix the **definition** (TASK_004 side), never the instance file.
- Why stripping bare stubs is safe: they carry only `name` and `tagType`, so they override nothing and are the only part of the file that can raise this error. A real export can also hold member entries with alarms, limits or other settings; stripping those would lose them from the file. The confirmed `INTERLOCK_AOI` case is written up in the reference.
