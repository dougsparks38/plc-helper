# plc-aoi-reference-creation-and-update — Change history

## 2026-12-13 — Restructured to follow skill-creator rules

- The four comment lines and the duplicate heading were removed from the top of `SKILL.md`; one title and a short pointer line to this file replace them.
- Step 3 sub-steps reordered 3a, 3b, 3c (they were printed 3a, 3c, 3b).
- The piped `find . -name "*.L5X" | sort` in Step 2 was replaced by the Glob tool, pattern `**/*.L5X`, alphabetical order (piped commands trigger permission prompts).
- Line wrapping joined.
- All other rules word for word; no behavior change otherwise.

Removed text, kept verbatim below.

The old title line (replaced by the new title):

```
# plc-aoi-reference-creation-and-update
```

The four comment lines under the frontmatter:

```
# Skill: PLC AOI Reference — Creation and Update
# Version: 1.4
# Last updated: 2026-11-08 — test routine pass bits go in one ZZ BOOL array; use arrays for other repeated test tags (v1.4). Earlier 2026-11-08: added "AOI build and upgrade practices" (revision notes, test routine) at the end
# Agent: PLCHelper
```

The duplicate heading:

```
# TASK_001 — Casne AOI Reference
```

The old Step 2 code block:

````
```bash
find . -name "*.L5X" | sort
```
````
