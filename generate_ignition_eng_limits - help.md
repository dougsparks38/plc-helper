# generate_ignition_eng_limits.py — quick help (TASK_019)

Sets engineering low / high limits, and optionally blank engineering units, on
existing Ignition tag instances from the PLC program. Writes a new import file;
never changes an input. Rules and reasons: the `ignition-designer-import`
skill, `references/engineering-limits-and-units.md`.

## Run

One tag first, then all:

```
python generate_ignition_eng_limits.py --l5x "<program.L5X>" --tags "<tag export.json>" --out "<test.json>" --fill-units --only <TAG>
python generate_ignition_eng_limits.py --l5x "<program.L5X>" --tags "<tag export.json>" --out "<import.json>" --fill-units
```

- `--l5x` — a full-program L5X export.
- `--tags` — a fresh tag export of the folder (not a UDT export).
- `--out` — a new file; an existing one is refused.
- `--fill-units` — also fill `EngUnit` from the rung comment, only where blank.
- `--only TAG [TAG ...]` — write only these tags.

## Import

Select the exported folder itself in the Tag Browser > Import Tags > Direct,
Collision Policy `MergeOverwrite` (the policy proven on 2026-12-25).

## Printout

Every tag with its low and high, a mark where low is not below high, the units
filled in, and program tags that are not in the export. A line starting with
`STOP` means nothing was written.
