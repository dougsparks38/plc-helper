# plc-aoi-upgrade-carry-forward: change history

## 2026-12-14: Part 2, wrapper routine comparison for one AOI

- A. New section "Comparing the wrapper routines for one AOI (Part 2)", written from the real CONSPD4_AOI job (BOP Flare_FLR vs O2 A_Air_Compressor_AC001, then dryer and oxygen generator): find every calling routine, compare rung by rung in one numbered list, Doug decides copy/keep/drop, later routines compare against the one just finished, flag real gaps (INTRLK_scdi chain, AUTO_PB_scdo), Doug makes every edit in Studio 5000, record the AOI finished only on Doug's word.
- B. "Later parts" bullet updated: Part 2 written, done first for CONSPD4_AOI; FLOWVLV_AOI, MODVLV_AOI, MODVLV_PIDE_AOI and VARSPD2_AOI still to do one at a time. Swap-sheet bullet removed (folded into Part 2).
- C. Frontmatter description now mentions the routine-comparison part.
- D. Intro sentence of the UDT-to-AOI section corrected: "Every step here is read-only" became "Parts 1 and 2 are read-only ... Part 1b and the UDT-to-AOI section describe edits Doug makes by hand."
- Name unchanged. Script and worked example unchanged.

## 2026-12-14: UDT-to-AOI move steps 3 to 6, from the real O2_MV110 swap

- A. "More steps to come" line in the UDT-to-AOI move section replaced with steps 3 to 6, written from Doug's real O2_MV110 swap (MODVLV UDT onto MODVLV_AOI and MODVLV_PIDE_AOI): 3, swap with one new `_NEW` rung, re-export after each step, delete rungs bottom to top, never a replacement routine; 4, rung import files mark an AOI the target lacks `Use="Context"` (`Reference` fails with Error 12740-0), new instance tags at controller scope, `PID_Auto` set to 1; 5, MODVLV_PIDE_AOI wiring (call it first, PIDE_Name = the FBD's PID_ENHANCED tag, remove old rungs that write what the AOIs write, AUTO_STATUS rungs stay re-mapped); 6, clean-up (list unused tags as a report, Doug deletes and renames).
- B. "Later parts" bullet updated: steps 1 to 6 written, Ignition part still to come.
- Name and description unchanged. Script and worked example unchanged.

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
