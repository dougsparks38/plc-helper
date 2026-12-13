# plc-aoi-upgrade-carry-forward: change history

## 2026-12-13 (later the same day): replacement method, UDT-to-AOI move, later parts

- A. New section "Replacing the AOI definitions in the older program (Part 1b, done by hand by Doug)": the in-place import method proven on CONSPD4_AOI, FLOWVLV_AOI, MODVLV_AOI and VARSPD2_AOI (compare Required parameters first; `_NEW` or per-rung imports when they change; check new members took their defaults; never trust Revision alone; say what to retest; mark planner sub-items done only on Doug's word).
- B. New section "Moving an old UDT-based device onto an AOI (UDT-to-AOI move)": Doug's steps 1 and 2 (find every tag and UDT using the old UDT; rung-by-rung comparison table plus behavior differences), with a "more steps to come" line. Worked example moved to new file `references/worked-example-o2-mv110.md` (O2_MV110 vs MODVLV_AOI / MODVLV_PIDE_AOI).
- C. "Later parts" updated to match the planner: swap sheet, wrapper routines, Ignition Perspective objects, small L5X import chunks, and the rest of the UDT-to-AOI move.
- Name and description unchanged. Script unchanged.

## 2026-12-13: created, Part 1 (read-only AOI comparison)

- Skill created from the draft Doug approved; name and description kept exactly.
- Part 1 only: compares the AOI definitions in two full-program L5X exports (source = upgraded, target = old) and reports Identical, Different, One program only, possible renames, and an upgrade list.
- Steps now run the bundled script `scripts/compare_aois.py` (Python standard library only, read-only, markdown to stdout). Tested on the BOP and O2 v38 exports: 22 and 24 AOIs, 17 identical, 4 different, 1 source-only, 3 target-only; two runs gave identical output.
- An italic intro line pointing to this changelog was added under the title.
- Later parts (wrapper routines, Ignition objects, import chunks) are not built.
