---
name: plc-equipment-copy
description: Builds the Studio 5000 (L5X) routine or routines for a sister piece of equipment (B) as a functional copy of an existing, working one (A), and delivers small import files plus the checks Doug needs. Use this whenever Doug asks to copy a routine for a second blower, pump, valve, cooler, compressor or similar, for example "copy this routine for the B blower", "make 010B like 010A", "do the same for the other pump", "search and replace this routine for the other equipment", or when a placeholder rung says something like "copy A after bench testing", even if he never says "copy" or "sister equipment". Covers the tag inventory, name substitution in ladder and function block routines, new tags, import files, comparing B's existing tag values with A, and faults that would be copied along. Not for bringing newer add-on instructions into an older program; that is plc-aoi-upgrade-carry-forward.
---

# PLC Equipment Copy: build B from A

*PLCHelper skill. Change history: `CHANGELOG.md` in this skill's folder.*

A copy looks like search and replace, but the errors come from what search and
replace misses: related equipment with its own number, a second name style,
tags that already exist with different values, and faults already in A. The
steps below exist to catch those. Examples use P101A (the source, A) and P101B
(the copy, B).

## Rules kept elsewhere (follow them, not repeated here)

- PLCHelper `CLAUDE.md`: "Rung structure", "Rung comments and descriptions",
  "Translating an existing routine for another device" (the source-tag table
  for the report).
- `PLCHelper_Lessons.md` (local file): search it for "import", "INTERLOCK_AOI"
  and "PIDE" before building.
- `..\plc-aoi-upgrade-carry-forward\references\studio5000-tag-import-csv.md`:
  tags that must be imported on their own go in a CSV, never an L5X.

## Before building

**0. Get a fresh export.** Ask Doug for a fresh full-program export and check
its timestamp. Take every routine, program and tag name from it only, never
from an older export, a note or memory. Names get renamed between exports, and
a build from an old one targets routines that no longer exist.

**1. Read all of A.** Read the A routine, its companion routines (for example a
PID function block routine in another program, or the state-machine routine that
drives the device), and the rungs and JSRs that call them. Read B's current
routines too: they may be placeholders, partly built, or missing. Search for
everything else that reads B's state, since that logic starts acting on it once
B is built.

**2. List every reference in A.** Include tags, members, AOI instances, backing
tags (timers, one-shots, function block tags) and I/O aliases. Mark each one:

| Mark | Meaning |
|---|---|
| B exists | The B counterpart is already in the export |
| B is new | No counterpart exists; it must be created |
| Shared | Plant-wide or common to both; stays unchanged |

If you cannot tell whether a tag is shared or needs a B version, ask Doug.

**3. Prove "new" before using it.** Search the whole export, controller scope
and every program scope, under each name style, before marking a tag new. A
duplicate under a slightly different name splits the logic in two.

- Check each B I/O alias against the IO list (Doug names the file) by rack,
  slot and point, not by name alone.
- A B point that is not in the IO list becomes a memory tag only with Doug's
  OK. Ask; do not pick a point.

**4. Read the AOIs that are called.** From the definitions in the export, get
the parameter order and what each pin does. The call text is positional, so
this is the only way to see that each B argument sits on the right pin.

## Building

**5. Substitute whole equipment names.** Write the full A-to-B name map first,
then apply it to rung text and to function block operands. Match whole names,
not a bare number or letter.

Handle comments separately, one at a time: change those that name A, and leave
the rest alone. Add no notes to rung comments; anything Doug needs to know goes
in the report.

**6. Create only the missing tags.** Copy A's data type and settings (setpoints,
limits, timer presets, enables) and change the description to B. Zero the live
values the export caught (state logs, timer ACC and DN, calculated bits), so B
does not start with A's history. Never put an existing tag or an I/O alias in an
import file: importing it can overwrite live values or the wiring to the card.

**7. Compare the B tags that already exist.** They were not created from A, so
their values may be defaults. Compare the configuration values (setpoints,
limits, presets, enable bits, masks, PID settings), the Min/Max tag properties
and the bit descriptions with A's. Skip members the logic writes every scan;
those differences mean nothing. List each real difference as a hand edit for
Doug: tag and member, B's value, A's value. Do not change them in the import.
Flag values copied into new tags that may not suit B.

**8. Write small import files.** One file per routine, plus one rung file for a
JSR that is missing (a routine import does not bring its JSR). Never the whole
program: Doug retests only what he imports. If a B routine already matches A
apart from the name map, report "no file needed"; ignore layout differences such
as block positions on a function block sheet. For each file state the dialog
choices:

- the placeholder routine: Overwrite
- a routine or tag that does not exist yet: Create
- everything else the dialog lists: Use Existing

A new tag used by two routines goes in the first file imported only. Say so, and
give the import order.

For a rung file, say which rung to select; the new rungs land after it.

Tell Doug which import warnings to expect. "Name collision: Add-On Instruction
... not defined in import file" is normal when the file uses the AOIs already in
the project.

When Doug is to type a rung by hand, give it in line editor format (mnemonic,
space, operand; branches as BST/NXB/BND), not the L5X text form:

- Type this: `BST XIC P101A_Run NXB XIC P101A_Test BND OTE P101A_Cmd`
- Not this: `[XIC(P101A_Run) ,XIC(P101A_Test) ]OTE(P101A_Cmd);`

## Checking

**9. Prove the copy with a script.** Do these on the finished files:

1. Parse the XML; any parse error stops the delivery.
2. Diff B against A, rung by rung and block by block (including function block
   wiring). Every difference must be in the name map from step 5 or a listed
   comment change.
3. Confirm every reference in B is in the export or in the new-tag list.
4. Search B for leftover A names and go through every hit: each is either
   shared or a miss.

**10. Review A for faults.** Copying copies faults. Look for wrong or duplicated
references, bits that are set but never used, and comments that contradict the
rung. Compare task rates wherever a bit that is on for one scan is read in
another task: a slower task can miss it. Then check A against the sequence of
operations (SOO), because logic can be consistent and still not do what the SOO
asks; if you do not have the SOO, ask Doug which file it is. Report what you
find for both A and B. Do not fix either without Doug's OK; until then B matches
A, so the diff in check 2 stays clean.

**11. Give the test steps.** Note any step that depends on a B routine that is
still a placeholder. If no PLC is available, the check is a Studio 5000 verify
with 0 errors; record the online test as open, not as passed.

**12. After Doug confirms the import,** archive the import files per Rule 53 in
claude-workflow's `LESSONS_AND_RULES.md`.

## Traps

- **Two name styles for one device.** The AOI instance may be `P101A` and its
  I/O `P_101A_...`. Replacing one style leaves the other pointing at A.
- **Related equipment with a different number.** P101A's discharge temperature
  transmitter may be TT111 and P101B's TT112. Replacing only the pump number
  leaves B reading A's transmitter. Find these from the list in step 2 and
  confirm the counterpart in the IO list.
- **Comments that already say "A/B".** They cover both; replacing gives "B/B".
- **Existing B tags with defaults that disable logic.** For example an
  interlock Visibility mask of 1 where A has 7: only the first interlock works,
  and nothing shows an error.
- **Descriptions copied earlier from other equipment.** An existing B tag can
  describe something else. Do not use a description as proof of what a tag is;
  report it as a hand edit.
- **Ladder and PID routines named differently.** The two routines for one device
  can follow different naming styles, so take each name from the export instead
  of building one from the other.

## Report to Doug

In chat, as one numbered checklist, no report file. Include only what applies:

1. Questions that block the build, each with a recommendation
2. Import files in order, with the dialog choices and expected warnings for
   each, and any routine that needs no file
3. Source-tag table: B exists, new, shared
4. Hand edits for existing B tags
5. Faults found in A, and differences from the SOO
6. Test steps, and anything still open
