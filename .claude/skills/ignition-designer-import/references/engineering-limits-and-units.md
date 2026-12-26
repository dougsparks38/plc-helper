# Reference: engineering limits and blank engineering units on existing tag instances

Purpose: set `engLow` / `engHigh` (Engineering Low / High Limit) on the set
point members of existing UDT instances, and fill in blank `EngUnit`
parameters, using the PLC program's own values. Tool:
`generate_ignition_eng_limits.py` in the PLCHelper root (TASK_019).
Added 2026-12-25 after a live import passed.

## Where the values go

On each tag **instance**, as a member override. Never in the UDT definition:
a definition change reaches every instance, and each device has its own range.

## Where the values come from

| AOI type | engLow / engHigh source | Members set |
|---|---|---|
| `LEVELIN3_AOI` | the PLC tag's own `ENG_Lo` / `ENG_Hi` | `HiHi_scao`, `Hi_scao`, `Lo_scao`, `LoLo_scao` |
| `FLOWIN3_AOI` | the comment on the rung that calls the AOI for that tag, `4 to 20 mA = <low> to <high> <units>` | `Hi_scao`, `Lo_scao` |
| `CONSPD4_AOI`, `MODVLV_AOI`, `VARSPD_AOI` | skipped (Doug, 2026-12-25) | none |

- **LEVELIN3 is a faithful copy**, even when the PLC values are plainly not
  configured yet (0 and 0, or 100 on a flow that reads higher). Do not skip,
  correct or guess them. Doug fixes the PLC, then the tool is run again. List
  the odd ones in the report, including any range that disagrees with the
  tag's rung comment, because that is how he finds them.
- **FLOWIN3 has `Eng_Hi` / `Eng_Lo` parameters, but they are hidden and not
  used for this**; the rung comment holds the real range.
- **Units (`--fill-units`)** come from the same rung comment and only fill an
  `EngUnit` that is blank. One that already has a value is never changed, even
  if the comment disagrees; report the disagreement.
- Another AOI type needs a new line in the script's `RULES` table. Ask Doug
  for its source and members first.

## Steps

1. Get a fresh **tag export** of the folder (not a UDT export) and a full
   program L5X.
2. Build a one-tag test file with `--only <TAG>`. Pick a tag whose brief loss
   would not matter, because the system may be live.
3. Doug imports it with the exported folder itself selected in the Tag Browser
   (Import Tags > Direct, Collision Policy `Overwrite`), then checks the parameters, the member quality and
   the limits.
4. Only after that passes, build and import the full file. If units are being
   filled, use `--fill-units` on both files.
5. Keep the original export as the restore file.

Commands are in `generate_ignition_eng_limits - help.md`. The script refuses to
write a file if anything other than the intended values would differ from the
export, and stops if a tag has no range, conflicting ranges or missing members.

## Why each instance is written complete

The first version of the file held only the targeted members, relying on the
documented `MergeOverwrite` wording that properties missing from the file are
kept. On import, the instances' `Description`, `DeviceName` and `EngUnit`
came in **blank** and their members went to Error (the members' OPC item paths
are built from `{DeviceName}`). The system was live, and Doug had to restore
from the original export.

That import used **`Overwrite`**, the only policy Doug uses. The blanked
parameters are consistent with `Overwrite` replacing a tag with only what the
file holds, so a partial instance is not safe to hand over.

The rebuilt file carries every instance exactly as exported (parameters, all
member entries, alarms, other overrides) with only the intended values changed.
Doug imported it with `Overwrite` on 2026-12-25, one tag and then the full set:
parameters kept, units filled, limits correct, no errors. Complete instances
under `Overwrite` are the proven combination. Never tell Doug to choose
`MergeOverwrite` here.

> **Correction (2026-12-26, from Doug).** This section first said the policy on
> the failed import was not known and that the good import used
> `MergeOverwrite`. Both were wrong: he has only ever used `Overwrite`.

## A 0/0 range

The docs do not say what happens when low equals high, or whether a write
outside the limits is refused. They do say the limits feed Engineering Limit
Mode, Out of Range alarms and history deadband calculations. A screen entry
that takes its min and max from `engLow` / `engHigh` could end up accepting
only 0 until the PLC values are fixed, so point 0/0 tags out to Doug.

## Sources

- Exporting and Importing Tags (8.3): https://www.docs.inductiveautomation.com/docs/8.3/platform/tags/exporting-and-importing-tags
- Tag Properties (8.3): https://www.docs.inductiveautomation.com/docs/8.3/platform/tags/tag-properties
- `system.tag.configure` (8.3): https://www.docs.inductiveautomation.com/docs/8.3/appendix/scripting-functions/system-tag/system-tag-configure
- Field result, 2026-12-25 (failed partial import, then passed complete import).
