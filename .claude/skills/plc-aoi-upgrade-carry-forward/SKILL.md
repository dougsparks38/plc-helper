---
name: plc-aoi-upgrade-carry-forward
description: Brings add-on instruction (AOI) upgrades from a newer, improved PLC program forward into an older program of Doug's, starting with an AOI comparison table. Use this whenever Doug says to bring the BOP upgrades into O2, upgrade an old PLC program with the new add-on instructions, carry improvements from one program to another, compare the AOIs in two L5X exports, or asks which add-on instructions in an older program are out of date, even if he never says "carry forward". Part 1 (read-only) inventories every AOI in both L5X files and produces one comparison table plus a list of AOIs that need upgrading. Part 2 compares the wrapper routines that call one AOI, one AOI at a time, so Doug decides per routine what to copy, keep or drop; use it whenever he asks to compare, line up or carry forward the routines that use an AOI. Later parts (Ignition objects) are added as they are built.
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

## Replacing the AOI definitions in the older program (Part 1b, done by hand by Doug)

Proven on 2026-12-13: CONSPD4_AOI, FLOWVLV_AOI, MODVLV_AOI and VARSPD2_AOI
were replaced in O2 this way and all imported with no errors. Doug does the
import in Studio 5000; this skill tells him which method fits each AOI and
what to check afterward.

1. **Compare the Required parameters before saying "replace in place".**
   For old and new definitions, check that the Required parameters have the
   same names, the same order, and the same data type and direction
   (usage). Only Required parameters appear in a ladder call, in definition
   order. Non-Required parameters (for example `TestCall`,
   `FAIL_ACT_tmr_preset`, `FAIL_DEACT_tmr_preset`, or `Global_Alm_Reset` when
   it is optional) never appear in the rung, so adding them leaves every
   existing call unchanged. If the Required parameters match, Doug imports
   the new definition over the old one of the same name (import only) and no
   rung needs editing.
2. **If the Required parameters change** (added, removed or reordered),
   every call changes. Offer one of these instead:
   - import the new definition under a temporary name ending in `_NEW`, then
     swap the calls one at a time; or
   - per-rung L5X imports that carry the updated rung. An imported rung
     lands after the selected rung ("select rung N, the new rung becomes
     N+1"); Doug deletes the old rung by hand.
   Do not offer per-rung imports when the rung text would be identical:
   they add work and change nothing.
3. **After the import, ask Doug to check the new members on existing
   instance tags.** New members should take their parameter defaults (for
   example both preset members should read 3, not 0; a 0 preset would trip
   the fail alarms at once). Word it as a check, not a certainty, because
   whether an existing instance picks up the default is not guaranteed.
4. **Never trust Revision alone.** CONSPD4_AOI and VARSPD2_AOI had the same
   revision in both programs but different content. Part 1 compares content
   for exactly this reason; use its result, not the revision number.
5. **Say what to retest.** Read the source AOI's `RevisionNote` and
   `AdditionalHelpText` and tell Doug in a line or two what the changed
   logic does, so he knows what to retest. Optional test inputs such as
   `TestCall` default to 0, which is normal operation.
6. **Record each finished AOI** by marking its planner sub-item done only
   when Doug says it worked. His verification is fact; never re-verify it or
   ask him to confirm again.

## Moving an old UDT-based device onto an AOI (UDT-to-AOI move)

Some devices in the older program still run on a plain UDT plus a
hand-written routine, where the newer program uses an AOI. These are Doug's
steps, in his order. Parts 1 and 2 are read-only, done from the two L5X
exports. Part 1b and the UDT-to-AOI section describe edits Doug makes by hand.

1. **Find everything that uses the old UDT.** Search the target export for
   the old UDT name (example: `MODVLV`). List every tag of that data type
   (every `Tag` element whose `DataType` equals the UDT name, controller
   scope and every program scope), and every other UDT that contains it as
   a member, since tags of those types use it too. In O2 only one tag used
   MODVLV: `O2_MV110`.
2. **Compare the device's routine with the AOI, rung by rung.** Find the
   routine that runs the device (example: `A2_O2_Flow_MV110`) and compare
   each rung with the AOI from the newer program, using the AOI's
   parameters, help text and logic, to see how much of the routine the AOI
   replaces. Produce a table with columns: routine rung(s) / what they do /
   covered by the AOI (yes, partly, no). Then list the behavior differences
   Doug must decide before anything is swapped. Say plainly if the
   comparison used only parameters and help text rather than a rung-by-rung
   read of the AOI logic.

   Worked example (O2_MV110 onto MODVLV_AOI / MODVLV_PIDE_AOI, 2026-12-13):
   `references\worked-example-o2-mv110.md`. Read it before doing the next
   device; it shows the table shape and the kind of differences to look for.

3. **Swap with one new rung, never a replacement routine.** (Proven on
   O2_MV110, 2026-12-14.) Add one rung that calls the AOI, under a temporary
   instance name ending in `_NEW`, beside the old logic. Wire the Required
   parameters from the old routine's tags; the branches that set the AOI's
   inputs (for example AutoCall and Position_SP) go in the same rung. The
   AOI's command output goes to a new tag, never straight to the output
   card, so the old output rung stays the only writer until Doug re-maps it.
   Then, one step at a time with a re-export after each: re-map the old
   rungs that read the old UDT members, remove the rungs the AOI replaces,
   re-map the output rung. Delete rungs bottom to top so the rung numbers in
   the plan stay valid. Doug does each edit in Studio 5000 and re-exports;
   check each export and say what is next. Never build a whole new copy of
   the routine: it duplicates what the AOI already does.
4. **Rung import files.** An AOI definition the target program does not have
   must be marked `Use="Context"` in the import file. `Use="Reference"`
   means "already in the project" and fails with Error 12740-0 ("Data type
   could not be found"). An AOI the target already has stays `Reference`
   (Use Existing in the dialog). Create new instance tags at controller
   scope, like the device's other tags, and set any value the AOI needs that
   differs from its default (MODVLV_PIDE_AOI's `PID_Auto` defaults to 0 and
   must be 1). Doug may build the rung by hand instead: then give him the
   call text and the tag to create.
   **Tag-only imports are CSV, never L5X.** Tags needed by a rung or routine
   import travel inside that L5X (say "the tags come in with the routine
   import"); tags needed on their own go in a Studio 5000 tag import CSV.
   Never hand Doug a stand-alone tags L5X. Rule, CSV layout and what is not
   confirmed: `references\studio5000-tag-import-csv.md`.
5. **MODVLV_AOI with MODVLV_PIDE_AOI.** Call the PIDE AOI before the valve
   AOI. Its PIDE_Name must be the PID_ENHANCED tag the function block
   diagram runs; after a rename there can be two PID_ENHANCED tags. While
   old rungs remain, any that write what the AOI writes (CV limits,
   ProgProgReq, ProgAutoReq, ProgManualReq, CVProg, Position_SP) run later
   and win every scan: remove them. The AOIs do not write the AUTO_STATUS
   tag, so those rungs stay, re-mapped.
6. **Clean-up.** When the routine no longer uses the old UDT, search the
   whole export for the old tag and each member, and list every tag now
   unused as a report; never delete them. Doug deletes the old UDT tag and
   the unused tags, then renames the `_NEW` tags to the final names.

## Comparing the wrapper routines for one AOI (Part 2)

The AOI definition is only half the upgrade: each routine that calls it was
written around the old behavior, and the routines differ by equipment, so
Doug has to choose per routine. Work one AOI at a time, read-only, from the
L5X exports.

1. **Find every routine that calls the AOI.** Search the L5X rung text for
   the AOI name followed by `(`. Name each routine and its program (the
   nearest preceding Program and Routine tags). Give Doug the list, sorted
   alphanumerically, in a code box.
2. **Compare the newer-program routine with the older-program one that does
   the same job**, rung by rung. Worked example: BOP `Flare_FLR` against O2
   `A_Air_Compressor_AC001`; both use CONSPD4_AOI only to switch something on
   and off. Report the differences as ONE continuous numbered list in groups:
   in the newer program only, in the older program only, same in both, things
   to check. Name where something is by rung number, never line number.
3. **Doug decides each difference: copy it, keep it unique, or drop it.**
   Never decide for him and never assume a difference should be copied. How
   it went in the example:
   - BOP-only items stayed in BOP: the state-driven run request built from
     system state, the Anyfault and Healthy tags, the placeholder interlock
     with AFI(), the NE(x,x) placeholder reference rung.
   - Older-program items stayed in O2: the preheat timer rung, the extra
     interlocks, the continuous run request, the equipment-specific rung
     comments.
4. **Compare each remaining routine against the one just finished**, not
   against the newer program again (dryer against compressor, then oxygen
   generator against dryer). Earlier decisions carry over, so only real new
   differences are raised.
5. **Flag real gaps, not style.** Two examples from this job:
   - An interlock whose bit never feeds INTRLK_scdi although the rung comment
     says it drops the run request (the compressor's preheat-timer interlock,
     Interlocks.2, was lit but not in the INTRLK_scdi chain).
   - An auto-mode rung that only reads AUTO_PB_scdo into a NOP while a sibling
     routine latches it on: check what actually writes that bit. Doug chose
     the read-only NOP form for all three routines (AUTO_PB_scdo and
     MAN_PB_scdo contacts into NOP, no comment), matching BOP, and deleted the
     old "Auto mode is hard-coded" comment.
6. **Doug makes every edit in Studio 5000.** Give each edit as rung text in a
   code box and say which rung to replace, delete or clear the comment on.
   Delete leftover test-bit contacts (testbits.n) that were only there for
   earlier AOI tests when Doug says so. Check the result from a fresh export
   (file in the project working folder; check its timestamp first) and do not
   ask Doug to re-verify.
7. **Record the AOI as finished** (planner sub-item and work log) only when
   Doug says every routine that uses it is done.

## Later parts (not built yet)
Doug will add these one at a time, matching the planner; do not guess at
them:
- Part 2 (wrapper routine comparison, one AOI at a time) is written and was
  done first for CONSPD4_AOI. Still to do, one at a time with the same steps:
  FLOWVLV_AOI, MODVLV_AOI, MODVLV_PIDE_AOI, VARSPD2_AOI.
- Updating the matching Ignition Perspective objects.
- Delivering small L5X import chunks, routine-only, so Doug retests only
  what he imports.
- Finishing the UDT-to-AOI move (section above): steps 1 to 6 are
  written; the Ignition part is still to come.
