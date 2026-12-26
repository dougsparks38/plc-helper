# Reference: importing UDT definitions, replacing a definition that has instances, and the instance-import override error

Purpose: full detail behind the "UDT definition import", "Replacing a UDT definition" and "Instance import override error" rules in SKILL.md (sources, mechanisms, version notes, the known live case).
Moved from SKILL.md on 2026-12-13; wording preserved.

Cross-file pointers: "the History conventions earlier in this file" (in "Replacing a UDT definition that already has instances", paragraph "Where the config lives decides the exposure", last bullet) now lives in `references/tag-history.md`, section "Ignition tag History — digital vs. analog configuration". Every other "above" in this file points within this file. The original text below is unchanged, except for dated correction notes.

---

## Importing generated UDT definitions into Ignition Designer (verified 2026-09-07)

This is the receiving end of TASK_004 — the actual Designer steps for
getting a generated UDT definition JSON in. Written down because "Import
Tags" appearing greyed out cost real time mid-import on 2026-09-07.

**Use the Tag Browser toolbar, not the right-click menu.** The Tag
Browser's **More Options** menu (the hamburger / three-dots icon on the
Tag Browser toolbar) contains the Import and Export buttons, and that
path works in the UDT Definitions tab. The official docs describe both
routes — right-click a folder → `Import Tags > Direct`, *and* More
Options → Import Tags — but the context-menu route is the one that
intermittently comes up unavailable in the UDT Definitions tab. Reach
for the hamburger menu first and the problem never occurs.

**Why right-click → Import Tags shows greyed out.** Import is only
enabled when the selection is a **folder** (or the tag provider root).
A **UDT definition** is not a folder, even though in the UDT Definitions
tab it looks like one — it has an expand arrow and holds members. Select
a definition and you get the exact asymmetry seen on 2026-09-07: *Export
Tags* enabled (you can export a definition), *Import Tags* greyed out
(you cannot import *into* one). Confirmed by a forum thread on 8.1.27
where the fix was "select the folder it resides in, or the root."

Diagnostic order when Import is greyed out:
1. Is the selected node a UDT definition rather than a folder? Most
   likely cause. Click the parent folder — or just use the hamburger menu.
2. Is the Tag Provider Selector on **System** or **Client**? The Tag
   Browser's import/export tool does not work for System tags at all.
   **Confirmed in the field 2026-09-08** while importing MODVLV's UDT
   definition — the Provider Selector was the actual cause of a greyed-out
   Import that day, not a theoretical possibility. Check it early.
3. Does the provider allow editing? Tag provider **Tag Editing
   Permissions** (Gateway → Config → Tags → Realtime) gates edit/create/
   delete, a Standard provider has a **Read Only** checkbox, and a
   **Remote Tag Provider is read only by default** (Default Security
   Zone). Tell them apart in five seconds: if this is the cause, the
   toolbar **Add Tag** button is also unavailable and nothing in that
   provider can be created or renamed anywhere — not just here.

**Unrelated trap on the same operation — empty folders (IGN-2678).** An
import containing an **empty folder** fails with the misleading error
`Udt definitions can only be imported in the UDT Definitions tab`. The
message is wrong about the cause; the empty folder is the problem. Open
as a known bug since 8.1.5 (Jan 2022), still reproducing on 8.1.45 and
8.3.1. Worth knowing because generated JSON can easily carry an empty
folder — if that error appears while importing a TASK_004 output, check
for empty folders before believing the message.

## Replacing a UDT definition that already has instances (verified 2026-09-08)

Extends the import section above. That one covers *getting the JSON in*;
this covers *what happens to the existing instances* when the definition
they depend on is replaced — the regenerate-and-reimport loop TASK_004
creates every time a UDT is regenerated.

**The crux — two different binding mechanisms, and only one is by name.**

1. An instance finds its **definition by name**. The docs define the
   instance's `typeId` property as "The name of the UDT Definition this
   UDT is an instance of." There is no UUID or internal handle tying an
   instance to a *particular* definition object — just the type's name
   string. This is why structure changes reach instances at all, and why
   dropping a new definition in under the original name works.
2. An instance's **per-member overrides are keyed to member IDs**, not
   names. Inductive Automation staff, on the override-loss bug thread:
   overrides are "based on IDs of the members from the UDT Definition."
   Destroying the definition object destroys those IDs. A freshly
   imported definition carries new ones, and any override that pointed at
   an old ID is silently dropped.

**Consequence — rename-first and delete-first are NOT meaningfully
different for instance overrides.** Both destroy the name→definition
association and hand the instances a definition object they have never
seen. Renaming does not preserve overrides; it preserves a *copy of the
old definition* you can still look at. Do not treat the rename procedure
as the safe one and delete as the risky one — for overrides they are the
same operation with different cleanup. Rename's real and only advantages
are recoverability (the old definition is still there to diff or roll
back to) and that it is reversible mid-session; delete is not.

> **Note (2026-12-26, from Doug).** He has only ever used `Overwrite` and has
> never used `MergeOverwrite`. The `MergeOverwrite` advice below is from
> documentation only and is untried by him. Raise it with him first, and
> explain it, before proposing it for anything.

**Preferred procedure — replace in place, never delete or rename
first.** Import the new JSON straight over the existing definition of the
same name and set **Collision Policy = `MergeOverwrite`**, documented as
"Overwrites the tag with the exception of any properties that aren't
defined in the import folder. Those properties will be merged." The
definition object is never destroyed, so member IDs — and therefore
instance overrides — stay intact. This is strictly better than either of
the delete/rename variants and is the standing recommendation.

**⚠ Do NOT apply Doug's usual "zz delete" habit here (confirmed
2026-09-08).** Doug's normal practice elsewhere is to rename something to
a `zz delete ...` prefix before replacing it, as a safety margin. For a
UDT definition specifically, that habit is actively counterproductive:
renaming the old definition out of the way is the exact "rename-first"
procedure shown above to be no safer than deleting it outright. Every
future task that involves importing an updated UDT definition should
carry this reminder — overwrite the existing definition directly with
`MergeOverwrite`, don't rename or `zz delete` it first.

Two traps on that same operation:
- **`Overwrite` is not `MergeOverwrite`.** As of 8.1.8, `Overwrite`
  *completely* replaces a UDT definition, deleting any member not present
  in the import file. Regenerated JSON that is missing a hand-added
  member will silently remove it.
- **There is no selective-merge option for members.** Confirmed by staff
  on the forum — "keep existing members not included in the import file"
  is a feature request, not a setting. If the generated JSON must not be
  authoritative for the whole member list, the definition cannot be
  updated by import alone.

**⚠ Scope limit — `MergeOverwrite` is the right policy for THIS operation
only, not for every Ignition import (added 2026-09-09).** Everything above
is about replacing a **UDT definition that has live instances**, where the
risk being managed is destroying member IDs and losing per-instance
overrides. `MergeOverwrite` wins there precisely *because* it leaves
alone anything the import file doesn't mention.

That same property makes it the **wrong** choice when the goal is to
*remove* a property. `MergeOverwrite` treats a key absent from the import
file as "leave that property unchanged," so an import that deliberately
omits a key does not clear it — only plain `Overwrite` does. This matters
for TASK_010 (`fix_alarm_tags.py`), whose rule-9 fix works by removing
`sampleMode`/`historyMaxAge`/`historyMaxAgeUnits` from a plain alarm-tag
export: that file must be imported under **`Overwrite`**, and under
`MergeOverwrite` the removals silently do nothing. See
`PLCHelper_Tasks.md` TASK_010 for the full detail and sources — not
duplicated here (Lesson 9).

Rule of thumb: **changing or adding values → `MergeOverwrite` is safe;
removing a property or resetting one to its default → `Overwrite` is
required.**

**Where the config lives decides the exposure.** Read this before
worrying about override loss at all:
- Config set **on the definition** (History enabled on definition
  members, OPC Item Path templates on the definition) propagates to all
  instances automatically and is not at risk from any of this — but it
  *must be present in the regenerated JSON*, or the import removes it.
  That makes TASK_004's output completeness the real exposure, not the
  import procedure.
- Config **overridden per instance** is what the override-loss behavior
  destroys. UDT *parameter* values on instances survive; other tag
  property overrides do not.
- Practical rule: keep configuration on the definition wherever possible
  and treat per-instance overrides as fragile across any definition
  replacement. This also lines up with the History conventions earlier in
  this file, which are defined at the definition level.

**Pre-flight, every time (cheap, and the only real safety net).** Export
the current definition from the UDT Definitions tab *and* separately
export the instances — an instance export does **not** include the
definition, so one export is not a backup of both. For a production
gateway take a Gateway backup as well. There is no undo for a definition
replacement once instances have re-bound.

**Version notes.** Behavior above is 8.1.x. Override loss on
delete-and-re-add is long-standing and staff-described as intended
("always had that behavior"), reported from 8.1.0 through 8.1.25 and
observed as far back as 7.7.5 — do not expect a fix. Two version-specific
items: **8.1.6 had a critical UDT-import bug** triggered by exactly this
kind of `Overwrite`-policy definition modification (including JSON paste
into the Tag Browser, which uses Overwrite implicitly), fixed in
**8.1.7+** — historical only, but it is why Overwrite-policy definition
edits have a bad reputation. And **8.3.1 fixed** an issue where renaming
UDT instances or definition members "would flag existing values as
overrides on Memory tags" — so an 8.3 upgrade improves rename behavior
specifically, while the delete-and-re-add override loss is unchanged.

## Importing tag *instances* — `does not have item 'X' for overrides, and cannot accept children tags` (verified 2026-09-11)

Third entry in the import-troubleshooting run above. The first covers
*getting a definition JSON in*; the second covers *replacing a definition
that has instances*. This one is the **instance** side — TASK_005's
output, not TASK_004's — and it is a different failure with a different
cause, so do not reach for either of the answers above.

**The error.** Advanced Tag Import accepts the file, reports collisions,
then fails per target path with:

```
Bad_Unsupported("The target path '[default]<folder>/<TagName>' does not
have item 'EnableIn' for overrides, and cannot accept children tags.")
```

**What it actually means — and what it does not.** A `UdtInstance` node
can hold exactly two things: **parameter values**, and **overrides of
members its UDT definition already declares**. It cannot hold a child the
definition does not declare, because an instance is not a folder. The
message's two clauses map straight onto that: *"does not have item 'X'
for overrides"* = the definition declares no member named `X`; *"and
cannot accept children tags"* = and an instance can't take it as a new
child either. Decisive forum quote: **"Ignition doesn't support this at
all. You must change the definition to include more members... UDT
instances are not folders."** See `claude-workflow/TRUSTED_SOURCES.md`,
entry "Forum: `Bad_Unsupported(...does not have item 'X' for
overrides...)`", for the sources and the other reported forms.

**So it is a member-NAME mismatch between the import file and the UDT
definition.** Three things it is *not*, each ruled out rather than
assumed:

- **Not a Collision Policy problem.** No policy makes an instance accept
  an undeclared child. `Overwrite` vs `MergeOverwrite` changes what
  happens to properties that *do* resolve; it cannot conjure a member.
  `Ignore` only appears to help because it skips the colliding paths
  entirely — it imports nothing for them.
- **Not the `MergeOverwrite` guidance from the section above.** That
  guidance is scoped to **replacing a UDT definition that has live
  instances**. This is importing **instances** into a folder. Different
  operation, different failure; the two do not transfer.
- **Not a `--folder-mode flat` / `wrap` problem.** `flat` is correct and
  matches the shape of a real Ignition instance export. The error is
  raised *inside* a target tag, after the destination folder has already
  been resolved.

**Read the count correctly.** The error is reported **once per target
path**, and it names only the **first** offending child. "Error 1 of 9"
means nine target paths failed — not nine bad members, and not that the
other members are fine. Expect every undeclared member to be a problem.

**Diagnostic — one step, settles it.** Export the target type's
**definition** from the UDT Definitions tab and compare its member names
against the `name` values in the import file's per-instance `tags` array.
No overlap, or a missing name, is the whole answer. Do not start by
reading the tag at the failing path — the tag is usually fine; it is the
*definition behind it* that disagrees with the file.

**The structural trap this exposes, worth understanding once.** An
Ignition export of a UDT instance emits a **bare stub per member** —
`{"name": "...", "tagType": "AtomicTag"}` with no properties at all.
`generate_ignition_tags.py` mirrors that shape, taking the member names
from the **L5X AOI parameter list**. Those stubs carry **zero
information**: members are inherited from the definition, and a stub with
no properties overrides nothing. They are pure redundancy on a new
instance import — and they are the **only** part of the file that can
raise this error. Whenever the Ignition UDT was hand-built rather than
generated from the same L5X, the two name lists are free to disagree and
this is what it looks like.

**Fix, in order:**
1. Strip the per-instance `tags` array from the import file (or emit it
   empty). A `UdtInstance` object with just `name` / `tagType` / `typeId`
   / `parameters` is legal and imports cleanly on definition defaults.
2. Re-import with **`Overwrite`** (changed 2026-12-26; this step used to say
   `MergeOverwrite`). `Overwrite` is a complete overwrite of the tag and
   will drop any parameter override the file does not mention, so if the
   instances already exist, write each one complete from a fresh export
   first. A generated blank `Description` will overwrite a hand-typed one.
3. Only if members genuinely need to exist on the instances, fix the
   **definition** (TASK_004 side) — never the instance file.

> **Correction (2026-12-25, updated 2026-12-26) to steps 1 and 2.** Step 1 is
> safe only when the member entries are bare stubs; an entry with alarms,
> limits or any other setting is a real override and must stay in the file.
> For step 2: a partial-instance import under `Overwrite` blanked the
> parameters of live instances on 2026-12-25. For instances that already
> exist, write each one complete from a fresh export and test one tag first.
> Detail: `engineering-limits-and-units.md`, "Why each instance is written
> complete".

**Known live case: `INTERLOCK_AOI` (Blue Sky).** Confirmed 2026-09-11 by
reading Doug's own definition export. The real Ignition `INTERLOCK_AOI`
UDT (`tagType: UdtType`) declares **64 members** — `Interlock_00`..`_31`
and `Visibility_00`..`_31`, each an OPC tag bound per bit
(`...{InstanceName}.Interlocks.9`). The generated instance file declares
five — `EnableIn`, `EnableOut`, `Interlocks`, `Visibility`,
`OutputState`, straight from the L5X parameter list. **Zero overlap**, so
the import fails on the first of those five in document order,
`EnableIn`. Its top-level `parameters` (`DeviceName`, `Description`) are
correct and *do* exist on the definition. This is the manual bitfield
expansion already recorded in `BlueSky/BLUE_SKY_STATUS.md` (Open Work
Item 1, sub-item 5) and flagged in advance as watch-item 3 of
`PLCHelper_Tasks.md`'s "Fifth run — `INTERLOCK_AOI`" — the prediction was
right, and this is its confirmation.
