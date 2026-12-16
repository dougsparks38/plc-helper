# ignition-designer-import — change history

Change history for `PLCHelper\.claude\skills\ignition-designer-import\SKILL.md`. Not loaded with the skill.

## 2026-12-16 — Perspective view delivery method recorded

- New reference `references/perspective-view-import-zip.md`: Doug's standard way to deliver a new or changed Perspective view. Doug takes a fresh full export; the agent builds the view into a copy (the original export stays untouched); the delivered import zip holds `project.json` plus only the changed view folders (`view.json`, `resource.json`); it is checked by script (JSON parses, expressions balanced, tag paths and view paths exist, diff against the export shows only the intended changes); Doug must not edit the project between export and import. Paste-in-Designer JSON is no longer the default.
- SKILL.md: a reference-table row and a short "Perspective: delivering a new or changed view" section pointing to the new reference.
- Description: added the delivery method and a trigger for any request to create, add or change a Perspective view, panel, popup, page or screen, even without the word "import". Existing coverage kept.
- Why: on 2026-12-16 an agent built a Perspective panel as component JSON to paste into Designer, because nothing in the skill said how Doug gets views into his project. Doug stated the method himself that day; the zip layout and import steps were taken from the 2026-12-11 "Header alarm reset" zips and the Blue Sky work log.
- Open points to confirm with Doug are listed at the end of the new reference.

Previous description, word for word:

```
description: >-
  Ignition Designer and Perspective know-how for PLCHelper. Covers tag History
  configuration for digital vs. analog tags (Deadband Style, Historical
  Deadband, Sample Mode, Max Time, the Casne standing defaults); importing
  generated UDT definitions (TASK_004) and "Import Tags" showing greyed out;
  replacing a UDT definition that already has instances (MergeOverwrite vs.
  Overwrite, override loss, why not to rename or "zz delete" it first);
  importing tag instances (TASK_005) and the "does not have item 'X' for
  overrides, and cannot accept children tags" error; and Perspective template
  work: exporting a view before editing it, dropConfig UDT drag-and-drop,
  indirect tag binding syntax ({1} placeholders), parameterizing a reusable
  equipment view with a Tag_Path parameter, view vs. root custom properties,
  Embedded View params and binding scope, Error_ExpressionEval and
  Error_InvalidPathSyntax (770/777), and the tag-path-in-tooltip self-check.
  Use this whenever Doug configures or reviews tag history, imports or
  troubleshoots a UDT definition or tag-instance JSON in Designer, or builds,
  binds or debugs a Perspective view, template, embedded view or expression
  binding, even if he never names this skill.
```

## 2026-12-13 — Restructured to follow skill-creator rules

- Restructured to follow Anthropic's skill-creator rules: a rewritten, trigger-complete `description`; a short main file with per-topic "Rules" blocks; progressive disclosure into `references/`.
- Main file reduced from 1,123 lines to 161 lines (most rule bullets are single long lines).
- The full original text of all nine topics (original lines 6-1123) moved verbatim, copied by line range, into four reference files:
  - `references/tag-history.md` — topics 1-2 (original lines 6-240)
  - `references/perspective-templates-and-dropconfig.md` — topics 3-4 (original lines 242-431)
  - `references/perspective-binding-scope-and-errors.md` — topics 5-6 (original lines 433-856)
  - `references/udt-import-replace-and-overrides.md` — topics 7-9 (original lines 858-1123)
- Each reference file got a title, a one-line purpose, the "moved on 2026-12-13" line and a "Cross-file pointers" note above the copied text; the copied text itself is unchanged (no heading levels demoted).
- No change to the Ignition knowledge: no fact, number, version, date, error code, syntax or example was changed, added or dropped. Open questions stay as written in the references.
- Approved by Doug 2026-12-13: main file stays at its path and is self-sufficient for everyday use; references in `references\`; wording and structure only; every behavior-changing rule kept in the main file as a short bullet.

### Text removed from the main file and not present verbatim in any new file

Only the original frontmatter `description` (original line 3), replaced by the rewritten description. Preserved word for word:

```
description: Ignition Designer reference for PLCHelper — tag history (digital vs. analog config), importing generated UDT definitions, replacing a UDT definition that already has instances, the tag-instance "does not have item 'X' for overrides" error, and Perspective template work (export-the-view-first backup note, dropConfig UDT drag-and-drop, indirect tag binding syntax, parameterizing a reusable equipment view). Load when configuring Ignition tag history, importing/troubleshooting a TASK_004/TASK_005-generated UDT definition or tag-instance JSON in Designer, or building/reviewing a Perspective view driven by a UDT tag path parameter.
```

Original lines 1, 2 and 4 (`---`, `name: ignition-designer-import`, `---`) are kept unchanged in the new main file. Every other original line is in a reference file verbatim.
