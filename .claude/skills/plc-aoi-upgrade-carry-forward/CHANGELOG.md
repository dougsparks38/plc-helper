# plc-aoi-upgrade-carry-forward: change history

## 2026-12-13: created, Part 1 (read-only AOI comparison)

- Skill created from the draft Doug approved; name and description kept exactly.
- Part 1 only: compares the AOI definitions in two full-program L5X exports (source = upgraded, target = old) and reports Identical, Different, One program only, possible renames, and an upgrade list.
- Steps now run the bundled script `scripts/compare_aois.py` (Python standard library only, read-only, markdown to stdout). Tested on the BOP and O2 v38 exports: 22 and 24 AOIs, 17 identical, 4 different, 1 source-only, 3 target-only; two runs gave identical output.
- An italic intro line pointing to this changelog was added under the title.
- Later parts (wrapper routines, Ignition objects, import chunks) are not built.
