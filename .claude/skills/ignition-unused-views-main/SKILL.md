---
name: ignition-unused-views-main
description: Report which Perspective views on the MAIN Ignition 8.3 development gateway nothing uses - no other view, page, dock, popup or script - from one fresh main project export, using ignition_view_orphans.py unused (TASK_018). Report only: nothing on main is changed. Use this skill whenever Doug asks which screens or views on the main (development) project are unused, unreferenced, dead, orphaned on main or safe to clean up, or asks to run ignition_view_orphans.py unused, even if he does not name the skill. For leftovers on an Edge gateway after a main-to-Edge import, use ignition-screen-orphans instead.
---

# Ignition Unused View Identification (Main Gateway)

Tool: `ignition_view_orphans.py unused` in the PLCHelper folder. Quick help:
`ignition_view_orphans - help.md` ("unused" section). Full write-up:
`PLCHelper_Tasks.md`, TASK_018. Change history: `CHANGELOG.md` in this
skill's folder.

**Not the Edge skill.** "Ignition Screen Orphan Identification and Deletion"
(`ignition-screen-orphans`) compares an Edge export with a main export and
cleans up Edge. This skill looks at main alone and only reports.

## Say this to Doug plainly

- This is **report-only** for the live main development gateway. The tool
  writes a CSV and nothing else; it never renames or deletes anything and
  never changes the export zip (SHA-256 checked before and after).
- UNUSED may simply mean **not yet planned in**. The list is for Doug to
  decide on, view by view.
- Any renaming or deleting on main is **Doug's, by hand in Designer**, with
  a fresh gateway backup taken first.
- Views deleted on main stay on Edge (an import never removes views). After
  the next main-to-Edge sync, use the `ignition-screen-orphans` skill to
  remove them from Edge too.

## Steps

1. **Get a fresh main project export from Doug** (Designer File > Export,
   or the gateway's project export). Do not ask him to mark or rename views
   first; the tool works from the export as it is.
2. **Run** (Python with `-I`; the CSV goes in Doug's working folder,
   `BlueSky\working`, as a new file, never over the export):
   `python -I ignition_view_orphans.py unused --export "<main.zip>" --out "<working folder>\<name>_unused_views_<date>.csv"`
   If any extraction is ever needed, use a new empty scratchpad folder,
   not in place.
3. **Summarize the verdict counts** from the printout: views, UNUSED,
   UNUSED-CHAIN, DYNAMIC-REVIEW, PAGE-ENTRY, IN-USE (and how many are
   already `zz delete`).
   - `UNUSED` - nothing references it (a view that only embeds itself
     counts).
   - `UNUSED-CHAIN` - used only by unused views; would become unused if
     they went. The printout names the users.
   - `DYNAMIC-REVIEW` - only a bound view path could reach it; Doug checks
     in Designer. Treated as used.
   - `PAGE-ENTRY` - a page URL or dock in page-config and nothing else; an
     entry point, never unused.
4. **Report the extras:** dynamic bindings (those fed by `view.params`,
   such as the Pan Zoom View pattern, are resolved through the values passed
   in; any others are listed as unresolved, with a warning if one could
   build any path), and broken references (a view embedded or opened that
   exists nowhere).
5. **Review with Doug.** Show the UNUSED and UNUSED-CHAIN lists. He decides
   what, if anything, to rename or delete on main by hand in Designer, after
   a fresh gateway backup. Do not draft a rename or delete list for him
   unless he asks, because the list is his decision to make view by view.
