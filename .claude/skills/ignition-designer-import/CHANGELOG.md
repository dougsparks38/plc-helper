# ignition-designer-import — change history

Change history for `PLCHelper\.claude\skills\ignition-designer-import\SKILL.md`. Not loaded with the skill.

## 2026-12-26 — Collision policy corrected: Doug only uses Overwrite

- Corrected: both 2026-12-25 imports (the bad partial-instance file and the good complete-instance files) used `Overwrite`. The entry below, which says the good import used `MergeOverwrite` and the failed one's policy is not known, is wrong.
- Tag instances (limits and units, TASK_019, and the TASK_005 override-error fix): the instruction is now `Overwrite` with complete instances from a fresh export; never `MergeOverwrite`. Changed in SKILL.md, both references and `generate_ignition_eng_limits - help.md`.
- UDT definition replacement: documented facts kept, now marked as documentation only and untried by Doug; `MergeOverwrite` must be raised with him and explained before it is proposed. The warning that `Overwrite` deletes members missing from the file stays.
- Later the same day: the UDT definition section now also says import instructions use `Overwrite` with a complete definition file, matching the text `generate_ignition_udt.py` prints.
- Description unchanged.
- Why: Doug, 2026-12-26: "I never use any method except overwrite I have never done merge overwrite".

## 2026-12-25 — Engineering limits and units on existing instances; partial-instance advice corrected

- New reference `references/engineering-limits-and-units.md` and a short SKILL.md section: how to set `engLow` / `engHigh` and blank `EngUnit` on existing tag instances with `generate_ignition_eng_limits.py` (TASK_019), with the source per AOI type.
- New SKILL.md section "Updating existing tag instances: write each one complete".
- Corrected: the instance-import Fix step 2 implied `MergeOverwrite` protects parameters the file leaves out; it now says to write existing instances complete. Fix step 1 (strip the `tags` array) is now limited to bare stubs with no overrides. The reference keeps its original text with a dated correction note.
- Description: added engineering limits, ranges and units on tags, and updating existing instances, as triggers. Topic wording shortened to make room; every existing topic and trigger kept. The previous description is in git history (commit 70eb58f and earlier).
- Why: on 2026-12-25 a partial-instance import file blanked the parameters of live instances. The rebuilt complete-instance file passed on one tag, then on the full set with `MergeOverwrite`. The policy used on the failed import is not known.
- Formal test runs and description optimization skipped, approved by Doug.

## 2026-12-16 — A view that grows: resize every place that embeds it

- `references/perspective-view-import-zip.md`: new section "When a view grows: resize every place that embeds it". When a built or changed view gets bigger, find every Embedded View component (and popup call, page config, template) that shows it, resize each embedding component to at least the view's new size in the direction it grew, in the same import zip, prove by scripted diff that only those size/position numbers changed, check free room against every sibling (rotated bounds, pipes, the parent's size and `overflow: hidden`) and ask Doug rather than move anything, and report old and new numbers. Worked example: `BOP/ModeSelector` (170 x 600) embedded in `BOP/BOP` at x 1596, y 291, 170 x 600, confirmed from the 2026-12-16 12:01 export. Also one new script-check bullet in "The method" step 5 and one new bullet in "What to tell Doug".
- SKILL.md: one bullet in "Perspective: delivering a new or changed view" and the reference-table row mention the resize rule.
- Description unchanged: an 8-prompt trigger check showed the existing "create, add or change a Perspective view, panel, popup ..." wording already covers it.
- Why: Doug's request (2026-12-16). He kept having to remind the agent that a view that grows shows an unwanted scroll bar inside its parent screen unless the embedding component is resized.
- Sources: Doug's request; Inductive Automation 8.3 docs, "Embedded Views" (https://docs.inductiveautomation.com/docs/8.3/ignition-modules/perspective/views-in-perspective/embedded-views) and "Perspective - Embedded View" (https://www.docs.inductiveautomation.com/docs/8.3/appendix/components/perspective-components/perspective-embedding-palette/perspective-embedded-view).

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
