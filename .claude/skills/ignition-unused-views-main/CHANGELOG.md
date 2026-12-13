# Ignition Unused View Identification (Main Gateway) - Change History

## 2026-12-13

Restructured to follow skill-creator rules:

- `description` rewritten with more triggers.
- Pointer to this changelog added to the intro.
- "Never" wording softened ("Never ask" became "Do not ask"; "never in
  place" became "not in place").
- A short reason added to the last sentence of Step 5.
- Spaced em dashes in the four verdict bullets changed to " - ".
- Step 2 working-folder path corrected from `BlueSky\AOI_Upgrades\working`
  to `BlueSky\working` at Doug's approval, since that folder moved on
  2026-12-10.

Steps, commands and behavior otherwise unchanged.

### Removed text (word for word)

Original `description:` line:

```
description: Ignition Unused View Identification (Main Gateway) — report, from one fresh main project export, which Perspective views on the MAIN Ignition 8.3 development gateway no other view, page, dock, popup or script uses, using ignition_view_orphans.py unused (TASK_018). Report only; nothing on main is changed. Load when Doug asks which screens/views on the main (development) project are unused, unreferenced, dead or safe to clean up. For leftovers on an Edge gateway after a main-to-Edge import, use ignition-screen-orphans instead.
```

Original Step 1 sentence:

```
Never ask him to mark or rename views
   first; the tool works from the export as it is.
```

Original Step 2 lines (old path and "never in place"):

```
2. **Run** (Python with `-I`; the CSV goes in Doug's working folder,
   `BlueSky\AOI_Upgrades\working`, as a new file, never over the export):
   `python -I ignition_view_orphans.py unused --export "<main.zip>" --out "<working folder>\<name>_unused_views_<date>.csv"`
   If any extraction is ever needed, use a new empty scratchpad folder,
   never in place.
```

Original four verdict bullets:

```
   - `UNUSED` — nothing references it (a view that only embeds itself
     counts).
   - `UNUSED-CHAIN` — used only by unused views; would become unused if
     they went. The printout names the users.
   - `DYNAMIC-REVIEW` — only a bound view path could reach it; Doug checks
     in Designer. Treated as used.
   - `PAGE-ENTRY` — a page URL or dock in page-config and nothing else; an
     entry point, never unused.
```

Original last Step 5 sentence:

```
Do not draft a rename or delete list for him
   unless he asks.
```
