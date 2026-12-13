---
name: plc-aoi-upgrade-carry-forward
description: Brings add-on instruction (AOI) upgrades from a newer, improved PLC program forward into an older program of Doug's, starting with an AOI comparison table. Use this whenever Doug says to bring the BOP upgrades into O2, upgrade an old PLC program with the new add-on instructions, carry improvements from one program to another, compare the AOIs in two L5X exports, or asks which add-on instructions in an older program are out of date, even if he never says "carry forward". Part 1 (read-only) inventories every AOI in both L5X files and produces one comparison table plus a list of AOIs that need upgrading. Later parts (routine wrappers, Ignition objects) are added as they are built.
---

# PLC AOI Upgrade Carry-Forward

*PLCHelper skill. Change history: `CHANGELOG.md` in this skill's folder.*

Doug improves add-on instructions (AOIs) and their wrapper routines in one
program (the newer, upgraded one, currently BOP) and needs the same
improvements in an older program that predates them (currently O2). This
skill finds what is out of date. It changes nothing.

## Part 1 -- AOI comparison table (read-only)

### Inputs
Two fresh full-program L5X exports: the **source** (upgraded, e.g. BOP) and
the **target** (old, e.g. O2). Doug drops them in the project's `working`
folder. Use only those exports; never an older zip or import file.

### Why revision numbers are not enough
`Revision` and even `EditedDate` can lie: the same revision number can hold
different logic (O2 and BOP both show CONSPD4_AOI 2.4 and VARSPD2_AOI 2.2, but
the edit dates differ), and a higher number does not prove a real change.
Doug's rule is simple: **if the definitions differ, the target gets updated.**
So decide "same" or "different" by comparing the definition **content**, and
show revision and edited date only as context.

### Steps
1. Run the bundled script, one command, source first, then target:

   ```
   python -I "<PLCHelper folder>\.claude\skills\plc-aoi-upgrade-carry-forward\scripts\compare_aois.py" "<source.L5X>" "<target.L5X>"
   ```

   It is read-only and prints markdown to stdout; it never writes a file.
   Do not redirect its output into the exports' folder. A non-zero exit
   with an `ERROR:` line means a file could not be read or parsed: report
   that line to Doug and stop.
2. What the script does (so the output can be explained if asked):
   - Reads every `AddOnInstructionDefinition`: name, revision, edited date,
     parameters (name, data type, usage, required, visible, external
     access), local tags, and routine logic.
   - Makes a content fingerprint (sha256) of each definition after
     dropping values that change without the logic changing: `EditedDate`,
     `EditedBy`, `SoftwareRevision`, `CreatedDate`, `CreatedBy`, `Use=`
     attributes, the RevisionNote, and signature or checksum values.
     Whitespace in text is normalised. Descriptions and help text are kept,
     because any real difference means "update it".
   - Counts AOI instance tags in each program (Tag elements whose DataType
     is the AOI name, controller scope and every program scope), so Doug
     sees how much each upgrade touches.
   - Matches AOIs by name into three groups: **Identical** (same
     fingerprint), **Different** (same name, different fingerprint, with a
     parameter diff, the parts that differ, and which side has the higher
     revision and later edit date), and **One program only**.
   - For one-program-only AOIs, lists **possible renames**: pairs whose
     parameter names overlap 50% or more (EnableIn/EnableOut ignored),
     labelled "possible match, needs your call". It never assumes a match.
   - Ends with the **upgrade list**: every Different AOI plus every
     source-only AOI ("consider adding"), each with its target instance
     count, sorted alphanumerically.
3. Put the script's markdown output in the chat reply as it stands. Add
   only what Doug needs to act on: a lower revision or earlier edit date on
   the source side for a Different AOI, any possible-rename pair, and
   target-only AOIs (just listed, not flagged as errors).

### Output
Reply in chat only (no report file). A table per group, then the upgrade
list as a numbered checklist (⬜ items per the checklist skill), all sorted
alphanumerically by AOI name. State at the top which two files were
compared and their export times. Do not explain what an AOI is.

### Do not
- Edit, rewrite, or import anything. Part 1 produces a table and a list only.
- Treat a lower revision in the source as "no upgrade needed" without
  telling Doug: report it so he can decide.
- Flag naming drift between programs as an error; just list it.

## Later parts (not built yet)
Doug will add these one at a time; do not guess at them:
- Carrying the AOI wrapper routines (valve, motor, etc.) forward.
- Updating the matching Ignition Perspective objects.
- Delivering small L5X import chunks, routine-only, so Doug retests only
  what he imports.
