---
name: plc-aoi-reference-creation-and-update
description: Builds or updates PLCHelper_Reference.md (the Casne AOI Reference, TASK_001) from L5X files - parses every AOI parameter and UDT member exactly as named, records Source and Last updated lines, and writes the placeholder when there is no top-level description. Also holds Doug's AOI build and upgrade practices - brief revision notes and the test routine every new or upgraded AOI ships with (ZZ pass-bit array, coverage table, routine-only L5X). Use it whenever Doug drops in new L5X files, says "update the AOI reference", "document this AOI", "add this UDT", or asks to build, upgrade or write a test routine for any AOI, even if he does not name this skill.
---
# plc-aoi-reference-creation-and-update
# Skill: PLC AOI Reference — Creation and Update
# Version: 1.4
# Last updated: 2026-11-08 — test routine pass bits go in one ZZ BOOL array; use arrays for other repeated test tags (v1.4). Earlier 2026-11-08: added "AOI build and upgrade practices" (revision notes, test routine) at the end
# Agent: PLCHelper

# TASK_001 — Casne AOI Reference

## Your job

Read every `.L5X` file provided and produce or update the unified
reference document — the general, company-wide Casne AOI Reference —
that documents every Add-On Instruction and User-Defined Data Type
Casne has built and reused across jobs. This reference serves any
consumer who needs to look up what an AOI does before reusing it
(SCADA/Ignition tag design is one consumer, not the only one).

---

## Step 1 — Identify the current reference file

The reference file is `PLCHelper_Reference.md`. It is updated in place —
there is no version-numbered filename and no file-level version counter;
rely on git history (e.g. `git log --follow PLCHelper_Reference.md`) to
see prior versions.

---

## Step 2 — Locate L5X files to process

```bash
find . -name "*.L5X" | sort
```

Process all L5X files found. Determine each file's type by inspecting
the XML:
- If it contains `AddOnInstructionDefinition Use="Target"` → AOI file
- If it contains `DataType Use="Target"` → UDT file

---

## Step 3 — Parse each file

**AOI files** — extract from `<Parameters>`:
- `Name` attribute → `.Name` in output
- `<Description>` text → description in output
- Exclude nothing — include all parameters

**UDT files** — extract from `<Members>`:
- `Name` attribute → `.Name` in output
- `<Description>` text → description in output
- Skip members where `Hidden="true"`
- Skip members whose name starts with `ZZZZZZZZZZ`

**Critical**: Copy every name exactly as it appears in the XML —
character for character, no capitalization changes of any kind.
These names are used directly in PLC and Ignition code; any change
will break the program.

If a parameter or member has no `<Description>`, write a short
plain-English description inferred from the name using the naming
convention table in `CLAUDE.md`.

### Step 3a — Determine and record the vendor/source

Every AOI/UDT entry gets a source tag: **Casne** or the vendor name.

- Check the source element (`AddOnInstructionDefinition` for an AOI,
  `DataType` for a UDT) for a `Vendor="..."` attribute.
- If present, tag the entry with that exact vendor name (e.g.
  `Vendor="Rockwell Automation"` → **Source: Rockwell Automation**).
- If absent, tag the entry **Source: Casne** — this is the normal case
  for in-house-authored AOIs/UDTs.
- If the defining file for an entry was not available to check
  directly (e.g. a UDT whose source `.L5X` lives elsewhere and wasn't
  provided), tag it by inference from the available evidence but say
  so plainly in the entry — do not silently assert certainty you don't
  have.
- Record this as a `**Source:** <name>` line directly under the
  section heading, before the revision/description paragraph.

### Step 3c — Record provenance and freshness (Source enrichment + Last updated)

Every entry carries two lines directly under the section heading: the
`**Source:**` line (Step 3a) and, immediately after it, a
`**Last updated:**` line.

- **Rockwell/vendor entries** — the `**Source:**` line is complete as-is
  (e.g. `**Source:** Rockwell Automation`); no job/file needs to be
  appended, since a vendor-supplied AOI has no Casne job to trace to.
- **Casne entries** — append the job and source `.L5X` file that this
  documentation was drawn from, in this form:
  `**Source:** Casne — <job description> (job <job number>), <L5X filename>`
  If an entry already carries a parenthetical confirmation note (e.g.
  `(confirmed by Doug, <date>)`), keep that note in place and append the
  job/file provenance after it.
- **Last updated** — every entry, Casne and vendor alike, gets
  `**Last updated:** <date>` on the line immediately following Source,
  using the date this entry's information was actually established or
  most recently confirmed. Do not invent a date for older entries with
  no recorded date — only date it when there is a real event (this
  documentation pass, or a later touch) to date it to.

**Standing convention going forward**: whenever an existing entry is
touched again for a substantive reason — documented from a different
job's program, its description rewritten, a parameter added/changed —
update both its `**Source:**` line (to reflect the newest job/file it
was drawn from or confirmed against) and its `**Last updated:**` line
(to the date of that touch). Routine passes that don't change an
entry's content (e.g. reformatting unrelated sections) do not trigger
an update to that entry's Source/Last-updated lines.

### Step 3b — Top-level description, or the placeholder

Every entry needs one summary paragraph under its heading (in addition
to the Source line) describing what the AOI/UDT does, sourced only
from that entry's own top-level `<Description>`, `<RevisionNote>`, or
`<AdditionalHelpText>` — whichever exist. Combine what's there into a
short natural-language paragraph; do not add claims beyond what those
fields actually say.

If none of those fields exist or none contain usable content, do
**not** guess at the AOI's purpose from its logic or parameter list.
Write this exact placeholder instead:

```
[No description in source — needs to be written]
```

This is a hard requirement, not a preference — a wrong guess is worse
than an honest gap. (This placeholder rule is only for the top-level
summary; individual parameters/members with no `<Description>` still
get a short inferred description per the naming-convention rule above.)

---

## Step 4 — Merge and sort

Combine all parsed sections (AOIs and UDTs) into a single list sorted
alphabetically by section name.

---

## Step 5 — Write the output file

Use this format for every section:

```
## SECTION_NAME

**Source:** Casne — <job description> (job <job number>), <L5X filename>
**Last updated:** <date>

Revision X.Y. Summary paragraph (or the placeholder from Step 3b).

.MemberName - Description
.MemberName - Description
```

- Do not include local tags
- Do not include dependent AOI information
- Preserve any existing `[exclude]` markers if updating an existing file
- Do not add or remove `[exclude]` markers

Save by updating `PLCHelper_Reference.md` in place — do not create a new
versioned filename, and do not keep old copies. Git history preserves
prior versions.

---

## Step 6 — Confirm

- Print a summary of all sections documented
- Flag any files that were missing or could not be parsed
- Confirm no section is empty or missing

---

# AOI build and upgrade practices (Doug's decision, 2026-11-08)

Apply whenever an AOI is built or upgraded, for any job. These sit beside
the AOI conventions in PLCHelper's own `CLAUDE.md` ("AOI conventions" and
"Rung structure"); they do not repeat them.

## Revision notes are brief

Why: long notes get skipped and bury the important points.

- One line per change: the date plus a few words (e.g. "added faults",
  "corrected fault misfiring", "Help text corrected").
- No rung numbers, no parameter lists, no implementation detail, no
  "revision number not changed" boilerplate.
- Detail goes in Help text only if a reader needs it to use the AOI.
- When upgrading an AOI whose existing revision note is long, shorten it
  to this style as part of the upgrade. Never drop a real change.

## Every new or upgraded AOI ships with its test routine

- **Cover all functions.** Before writing the routine, read the whole AOI
  (every parameter, local, rung, output, config value, alarm, command
  mode, timer) and list every function it performs. Build at least one
  test step for each, not only the ones that changed or that Doug listed.
- **Coverage table.** Include a table (function, test step, pass bit) in
  the report and in the AOI upgrades log.
- **New vs. upgraded.** A new AOI gets a new test routine. An upgraded AOI
  gets its existing routine extended or regenerated so it still covers
  all functions.
- **Deliverable.** A separate routine-only L5X: the routine plus its test
  tags. No AOI or UDT definitions inside it, no JSR (Doug adds the JSR).
  Name it `<AOI name>_Test_Routine`.
- **Style.** Copy the project's own state-machine routine style: a state
  tag, one rung per step, step comments, an init rung, a done rung. If the
  template routine is not stated, ask Doug which one to copy.
- **Fake equipment.** Use the matching simulator AOI where it can supply
  the feedback. Drive an input directly from a test tag for anything the
  simulator cannot produce, and say so in the report. If no simulator AOI
  exists, say so and ask Doug before building one.
- **Results the routine writes**, so Doug can watch it run online:
  - one pass bit per step (1 = pass, 0 = fail), all cleared at start. Keep
    them in ONE ZZ-prefixed BOOL array of 100 (or the next size that fits),
    one element per step, instead of one tag per step, so cleanup deletes
    one tag (Doug, 2026-11-08, after the 57-tag ModValve test). Use arrays
    for other repeated test tags too;
  - an ALL PASS bit, a test-complete bit, a current-step number and a
    failed-step number, so a failed step can be told from one that never
    ran.
- **No hangs.** Every step has a timeout and fails rather than hangs. A
  step that breaks a "must stay OFF" condition fails.
- **Short runs.** Do not rely on timer presets that make a run take much
  longer than needed. The routine may set the AOI's alarm presets to short
  values for the run; say so in the report.
- **ZZ prefix.** Every tag created only for the test routine starts with
  `ZZ` (e.g. `ZZ_<short AOI code>_...`) so Doug can find and delete them
  later. Verify none lacks the prefix.
- **Rungs end in an output.** Follow PLCHelper `CLAUDE.md` "Rung structure":
  every rung and branch ends in an output; NOP goes last, never first.
- **Verify before reporting:** file exists, XML well-formed, no tag or
  routine name clashes with the project export, nothing added outside the
  routine and ZZ tags. Doug does all Studio 5000 testing: never add
  "untested" caveats.
