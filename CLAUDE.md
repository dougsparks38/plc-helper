<!-- RULES POINTER START — verify this pointer whenever LESSONS_AND_RULES.md changes (Rule 26) -->
@../claude-workflow/LESSONS_AND_RULES.md
<!-- RULES POINTER END -->

# CLAUDE.md

This file provides guidance to Claude Code for the PLCHelper project —
a growing collection of tools and prompts to assist with common PLC
engineering tasks for Rockwell Automation RSLogix 5000 / Studio 5000.

## Reference tip — resetting an Ignition gateway without a full PC reboot

Found 2026-09-10: [Schulman Engineering — Ignition Gateway Reset with
gwcmd.bat](https://schulmanengineering.com/ignition-gateway-reset-with-gwcmd-bat-how-to-unlock-and-restart-your-scada/).
Not independently verified against Casne's own systems — a starting
point, not a confirmed procedure. Also saved in `BlueSky/CLAUDE.md` — not
consolidated into one shared location since there isn't a natural common
home for both projects the way `CPKCR-Systemwide` serves the CPKCR
folders.

- Tool location (per source): `C:\Program Files\Inductive Automation\Ignition`
- Open Command Prompt as Administrator, `cd` into that folder
- `gwcmd.bat -p` — resets the gateway admin credentials and prompts for a
  service restart; does not overwrite existing projects
- `gwcmd.bat -r` — restarts the Ignition service directly from the
  command line; may require recommissioning via the web interface
  afterward
- **Caution (from the source):** a restart halts the system temporarily
  — notify operators/supervisors, plan for downtime, and confirm no
  safety/production risk before running this on a live system

## Confidentiality / PII intake — read before adding any file here

The general PII intake process (the `PII_Review` staging folder, the scan,
the confirmed-override mechanism) is shared across all Casne projects —
see `claude-workflow/CASNE_PII_INTAKE_PROCESS.md` for the full process.
That file is the single source of truth (Rule 9); do not restate its steps
here.

**Why this matters differently in PLCHelper — this folder IS a git repo.**
The other Casne folders that use this intake process (BlueSky, Augean,
UW_WCUP, UPRR_Systemwide) are deliberately **not** git repos and are never
pushed anywhere — their risk is client confidentiality, contained to this
machine. PLCHelper is the opposite shape: it is a real git repo
(`github.com/dougsparks38/plc-helper`) and its contents get committed and
**pushed to GitHub**, on Doug's personal account. So the intake discipline
here is guarding a different exposure — anything that lands in this folder
and gets committed leaves the machine permanently and lands in a personal
repo, separate from any question of which client it belongs to.

Practical consequences:

- **`PII_Review\` contents are git-ignored on purpose.** The folder itself
  is tracked (via a `.gitignore` inside it that ignores everything but
  itself — this repo had no prior empty-folder convention, so this is the
  standard git idiom). A document staged there has not yet been scanned, so
  it must not be committable. Do not remove or weaken that `.gitignore`,
  and do not `git add -f` anything out of that folder.
- **Passing the scan clears a document for the folder, not automatically
  for the repo.** Moving a CLEAN document out of `PII_Review` into the
  project folder proper makes it readable, and it then becomes a normal
  tracked file that will be pushed. For any document whose value is as
  local reference material rather than something that belongs in a public-
  facing repo, ask Doug before committing it — being CLEAN on `pii_scan.py`
  is not the same as "should live on GitHub."
- **Rule 36 still applies to every push from this folder** —
  `python pii_scan.py --agent PLCHelper` before any `git push`.

**Scope note:** most PLCHelper content is general, company-wide engineering
methodology (AOI/UDT conventions, audit tasks), which per the shared process
doc is not client-confidential by itself. This section exists because
PLCHelper is now also taking in general Casne internal reference material —
e.g. the PLC-engineer onboarding document — which is internal-to-Casne
content sitting in a repo that gets pushed publicly.

## Project context

- Platform: Allen-Bradley / Rockwell Automation
- Software: RSLogix 5000 / Studio 5000
- File format: L5X (XML export format)
- Controller context: `BOP_O2_CombinedTest`, software revision v35.01
- Communications software (2026-09-30, Doug): older RSLinx Classic and
  FactoryTalk Linx are both in use across Rockwell projects, and a project
  usually standardizes on one — always ask or check which one a given
  project uses before giving browse/driver instructions.

## L5X file format

L5X files are XML exports from Studio 5000. Two types are used in this
project:

**AOI files** (`AddOnInstructionDefinition` with `Use="Target"`):
```
RSLogix5000Content
  Controller (Use="Context")
    DataTypes (dependent UDTs, if any)
    AddOnInstructionDefinitions
      AddOnInstructionDefinition (Use="Target")
        Parameters       — inputs/outputs visible at the call site
        LocalTags        — internal variables (timers, ONS bits, accumulators)
        Routines/Logic   — Relay Ladder Logic (RLL) rungs in structured text
```

**UDT files** (`DataType` with `Use="Target"`):
```
RSLogix5000Content
  Controller (Use="Context")
    DataTypes
      DataType (Use="Target")
        Members          — the data members of the UDT
```

## Naming conventions

| Suffix | Meaning |
|--------|---------|
| `_hwai` | Hardware analog input — physical signal wired to I/O card |
| `_hwao` | Hardware analog output — physical signal to I/O card |
| `_hwdi` | Hardware digital input |
| `_hwdo` | Hardware digital output |
| `_scao` | Setpoint written from SCADA/HMI to PLC |
| `_scai` | Value reported from PLC to SCADA/HMI |
| `_scdo` | Digital command from SCADA/HMI to PLC |
| `_scdi` | Digital status reported from PLC to SCADA/HMI |
| `_alm`  | Alarm output bit |
| `_alm_dis` | Alarm disable input |
| `_alm_res` | Alarm reset input |
| `_alm_ack` | Alarm acknowledge bit |
| `_Tmr` | TIMER local tag |
| `_ONS` | One-shot latch bit |
| `_intm` | Intermediate accumulator (pre-rollover value) |
| `_` prefix | Internal implementation detail |

## AOI conventions (Doug's standing rules, 2026-10-29)

Apply to every AOI written or edited, for any job.

1. **Alphabetical order.** Parameters (inputs, outputs, in/outs) are kept
   in alphabetical order; local tags are a separate list, also
   alphabetical. Studio 5000 cannot reorder them, so edit the L5X.
   Caution: the ladder text of an AOI call lists only the Required
   parameters, in definition order, so reordering can change the argument
   order of existing calls. Keep the existing order of the Required
   parameters (e.g. inputs A-Z then outputs A-Z) unless the calls are
   rewritten too.
2. **Leading underscore means local.** Every local tag name starts with
   `_`; no parameter starts with `_`.
3. **Direction prefix on SCADA-side suffixes.** `h` suffixes (hwdi, hwdo,
   hwai, hwao) need nothing special. `s` suffixes (scdi, scdo, scai, scao)
   are named from the SCADA side (historical, too late to rename), so the
   description of every `s`-suffix parameter begins with the direction:
   scdi/scai → "PLC - to - SCADA"; scdo/scao → "SCADA - to - PLC".
4. **Config parameters are Visible, not Required (added 2026-10-30).** Every
   `config_` parameter is Visible and not Required. Config values are set
   once by hand in the instance data structure, not wired in the call (and a
   non-Required parameter does not force edits to existing calls).
5. **Help file rule (added 2026-10-30).** Any change to a config value (its
   meaning, allowed values, default, or effect) or any new config value
   always requires a matching update to the AOI's Help text
   (`AdditionalHelpText`) in the same change. A config change with no Help
   update is incomplete. In the report, state which Help text was updated, or
   that none was needed and why.
6. **Short descriptions (added 2026-10-30).** Descriptions on AOI
   parameters, tags and sub-elements must be descriptive but SHORT. They
   display above the instruction in the ladder and wrap on every line, so a
   long one swamps the rung. Style: a short label, then the value legend in
   "n = meaning" form. No sentences and no signal names. Keep the parameter's
   own text to about 60 characters, 80 at most. Detail about what each value
   does belongs in the AOI Help text (`AdditionalHelpText`), not in the
   description. Examples (Doug's wording): `config_binary` "1 = ON/OFF valve
   0 = modulating"; `config_type` "Valve position type: 0= analog / analog
   1= analog / digital". The `s`-suffix direction prefix (rule 3) is extra to
   this length. Rule 4 has no exceptions: every `config_` parameter is
   Visible, not Required.

Rules 1 to 3 do not renumber or re-sort existing lists that predate them.

Also required whenever you build or upgrade an AOI: the revision-note and
test-routine rules in the "AOI build and upgrade practices" section of
`.claude/skills/plc-aoi-reference-creation-and-update/SKILL.md`
(brief one-line revision notes; every new or upgraded AOI ships with its own
test routine covering all its functions). Read that section before starting.

**Test-routine pass bits (Doug, 2026-11-08).** Every test routine (AOI or
program) records its pass bits in one ZZ-prefixed BOOL array of 100 (or the
next size that fits), index = step number, 1 = pass and 0 = fail, not one
tag per step. Other repeated test values (saved presets, timeouts) also go in
ZZ-prefixed arrays. Cleanup then deletes one tag instead of dozens. The report
shows which index maps to which step.

## Designing for testability (Doug, 2026-11-08)

Source: `Testability_Research_2026_1108.md`. Rockwell publishes no guidance on
this; these are engineering practice, not Rockwell recommendations. Doug tests
in Studio 5000 with I/O inhibited. Pass bits follow the "Test-routine pass
bits" rule above, not repeated here.

**Scope of every rule below.** They describe what PLCHelper does when it
BUILDS new program code. They never change an existing tag definition and
never add a tag to a project without Doug's say-so. List the tags a build
needs in the plan and wait for his yes.

1. **Timer presets.** When building a timer, load its preset from one config
   array (DINT ms), scaled by a test scale tag (DINT percent, default 100):
   `Cfg_Tmr[n] * Tmr_Scale / 100 -> .PRE`. No literal preset in a timer rung.
   Never shorten a preset by editing it; scale it.
2. **Simulators.** When building a simulator, put it in its own ZZ-prefixed
   routine with a travel-time speed parameter (run through the same scale as
   the timers), an instant mode, and fail bits per simulated device (fail
   open, fail close, stuck mid, no feedback) that gate its limit-switch rungs.
3. **One test-mode bit.** Use one `ZZ_TestMode` BOOL. All test writes live in
   the ZZ test routine plus a few clearly marked substitution rungs.
4. **Writes, not forces.** Test inputs are written to mapped (non-I/O) tags,
   read through `XIC(ZZ_TestMode)` / `XIO(ZZ_TestMode)` MOV pairs from the
   hardware tag. Never rely on forces. With I/O inhibited, hardware input tags
   are inert.
5. **Scan order.** Do not assume a fixed position for a test routine. Work
   out where in the scan it must run for the test to succeed: an override
   test after every routine that writes the tags it overrides, a sampler
   right after the logic under test, an input-substitution or simulator
   routine before the logic that reads those inputs. The test procedure
   includes placing the JSR to that routine at that spot in the main routine
   (or whichever routine calls it). Never let two routines write the same
   tag, except an override test routine, which writes only the tags it
   overrides.
6. **State machines.** One transition per scan, with the state number
   mirrored in a plainly named DINT tag (and step-timer ACC in its own plain
   tag). The test drives inputs; it does not write the state, except through
   one named `ZZ_ForceState` rung used in development only.
7. **Plan the hooks first.** Before building any state machine, the plan
   states its test hooks (scale tag, simulator, fail bits, observable state).
   Test timeouts run on real, unscaled time.
8. **Guard against test code left in.** Build a `TestActive` alarm rung
   (`ZZ_TestMode OR Tmr_Scale <> 100`) for the HMI. Tmr_Scale defaults to 100
   in its tag. Before release, search for `ZZ_` and `Tmr_Scale` outside the
   test routine and confirm the scale is 100; report any hits. Doug removes
   the JSR to the test routine. Keep ZZ_ tags out of HMI/Ignition imports.
9. **Results readable at a glance.** One screenshot of the tag monitor
   filtered on `ZZ` must show whether the test passed and, if it failed, why.
   On top of the pass-bit array, keep scalar ZZ_ summary tags (BOOL or DINT),
   never results only in arrays or logs: steps passed, failed and skipped,
   the first failing step, and a verdict bit. On a failure, latch the state
   before and after, the time to the change, and the values the logic
   actually read, captured in the scan where the logic acts (a test routine
   that runs last sees different values). Pre-check that every override takes
   effect where the logic reads it. Continue after a failure when safe. Never
   ask the user to watch a live tag or dig through a log.
10. **Result tags sort to the top (Doug, 2026-11-10).** Name test tags so
    that, sorted alphabetically within the test's `ZZ_<test>_` prefix, the
    tags Doug must read come first and every working tag comes after them.
    Scheme: result tags take a two-digit number right after the test prefix,
    working tags take none. `00`-`09` are the summary, in this order: verdict
    (pass/fail), steps passed, failed and skipped, first failing step, run
    time. `10`-`19` are the failure snapshot. `20` is the pass-bit array.
    Saves, holds, timers, per-step helpers and sampler copies start with a
    letter, so they sort below. Example: `ZZ_<test>_00_AllPass` (result),
    `ZZ_<test>_ExtSaved` (working). Every numbered result tag (`00`-`09`
    summary, `10`-`19` failure snapshot, `20` pass-bit array) carries a short
    description of a few words; working tags (saves, holds, timers, helpers)
    may stay blank, so the tags with a description are the ones Doug reads
    (Doug, 2026-11-13, after the CV_TEST PIDE test run left nearly all test
    tags blank). Applies to new tests and tests built from now on; existing
    test routines (for example the current `ZZ_BSM_` set) are not renamed or
    changed mid-test.

### AOI lessons (added 2026-10-29)

- **Required has a large blast radius.** Making a parameter Required forces
  every call of the AOI, in every routine and project that uses it, to be
  edited to supply the new argument (Studio 5000 lists the affected calls
  and asks before applying). Only Required parameters appear in a call's
  ladder text. A non-Required parameter can be added without touching any
  call, so decide Required-ness deliberately.
- **Latch inside the AOI when the AOI unlatches.** If an AOI unlatches a
  SCADA command bit (e.g. start/stop) every scan, a rung after the AOI call
  that latches or reads that bit can miss a command written before the AOI
  ran that scan. Put the latching inside the AOI, ahead of its unlatch rung.
- **Update EditedDate on a hand-edited L5X.** After editing an AOI's L5X by
  hand, set EditedDate (and TargetLastEdited in the header) to the current
  time, or an import will not overwrite the existing AOI. (Source:
  Rockwell's Logix 5000 import/export reference.)
- **Check for an old-type tag when an instance changes AOI type.** When an
  instance (e.g. a valve) is moved from one AOI type to another, first look
  for an existing tag of the same name with the old AOI type. Studio 5000
  accepts the name when typed into the new instruction, then reports a type
  mismatch on verify, without saying a tag of that name already exists, so
  the cause can take a long time to find. Fix: if the old tag is not used
  anywhere, delete it and create a new tag of the correct AOI type.

## Lessons copied from job work (Doug's decision, 2026-11-01)

Lessons Doug asks to have copied from job work are appended to
`PLCHelper_Lessons.md` in this folder. That file is git-ignored and local
only (OneDrive backup) — never `git add` it and never push it. No
client-neutral scrubbing is required for it (Rule 48).

## Analog input diagnostic bits and I/O-wiring convention

Two related conventions: how a client-provided IO list's tag names become
real PLC tags, and how the resulting hardware IO actually gets referenced
in logic.

### IO-list tag → PLC tag translation

A client-provided IO list (e.g. a panel designer's Excel list) often uses
a dot before a signal-type suffix — e.g. `FIT_3001.F_RS` — because Excel
is meant for humans and the dot reads naturally. In Studio 5000, a dot
means "sub-element," which is wrong here (the suffix isn't a real
member), so it gets flattened to an underscore for the real PLC tag. When
a project has more than one PLC, a project-specific PLC-identifying
prefix is also prepended, separated by an underscore, to keep tags from
different PLCs distinguishable: `FIT_3001.F_RS` → `BOP_FIT_3001_F_RS`.
The prefix itself (e.g. `BOP_`/`O2_`) is **not** a universal convention —
it's chosen per project when multiple PLCs are involved; see that
project's own `CLAUDE.md` for its actual prefix values.

**Dashes (Doug, 2026-09-22):** Studio 5000 tag names cannot contain "-".
A dash used for human readability in an IO list or Device Index becomes
"_" in the PLC tag; a "." in a tag means a sub-element.

**Device Index column conventions** (first column `PLC`, blank Notes,
dash-form Tagname, Rack 0 for the local rack, literal IO-list Type labels
such as `HART - P`): see `PLCHelper_Tasks.md` TASK_013 — not duplicated
here (Lesson 9).

**`_RS` / "RAW" on module-scaled analog inputs:** see `PLCHelper_Tasks.md` TASK_013, "Analog scaling, "RAW" and `_RS`".

### Analog input diagnostic bits (best-effort, not guaranteed)

For analog inputs specifically — never analog outputs, never digital IO —
Casne tries to also bring in the module's own channel diagnostic bits
alongside the scaled value: Overrange, Underrange, and (channel) Fault,
one Boolean tag each, suffixed onto the base tag name: `<base
tag>_Overrange`, `<base tag>_Underrange`, `<base tag>_Fault`. **This is
aspirational, not guaranteed** — different Rockwell analog input module
families expose different diagnostic bit sets (some may lack one or more
of these, or expose additional/different ones). Map what the specific
module actually provides; never assume all three exist for every AI.

### Two I/O-wiring methods — Casne's preferred method vs. the "blanket" method

Two different ways exist to get physical IO (analog or digital) into use
by the rest of the program logic:

- **The "blanket" method** — one dedicated routine reads all IO of a
  given type (one routine for all AI, one for all AO, one for all DI, one
  for all DO), staging each point into a base application tag via a MOVE
  instruction (analog) or an XIC→OTE rung (each diagnostic bit), before
  it's used anywhere else. Rationale: PLC IO updates asynchronously
  relative to the program scan, so in theory a point read more than once
  in a single scan could see different values mid-scan; reading once into
  a base tag avoids that risk entirely. In practice, Casne engineers
  don't worry about this much — program scans run on the order of 1ms,
  far faster than real-world IO update rates, so the actual risk is low.
- **The Casne method (preferred)** — no staging routine at all. Every
  analog input gets up to 4 direct Rockwell Alias tags — the scaled value
  (`_hwai` suffix, per the Naming conventions table above) plus up to 3
  diagnostic-bit aliases (`_hwdi` suffix each, e.g. `..._Overrange`,
  `..._Underrange`, `..._Fault`) — each aliased directly to the module's
  own hardware tag
  (`Local:<slot>:I.Ch<NN>.Data`/`.Overrange`/`.Underrange`/`.Fault`).
  Each alias is referenced exactly once, typically typed directly as a
  parameter into the AOI instruction call that uses it (e.g.
  `FLOWIN3_AOI`'s `Analog_hwai`, `OverRange_hwdi`, `UnderRange_hwdi`,
  `ChFault_hwdi` parameters) — so it's still effectively read once per
  scan, just without a separate staging step or routine.

Both methods are real, both appear in real Casne code — check which one a
given project/instrument actually uses rather than assuming. Example:
Blue Sky's BOP PLC currently uses the blanket method for `FIT-3001`
(existing code, left as-is 2026-09-22 — not necessarily the pattern for
new instruments); Blue Sky's O2/Lagoon PLC's `O2_FM100` (`FLOWIN3_AOI`)
uses the Casne alias method.

## Firmware as a network-communication troubleshooting step

Rockwell network/IO modules can ship from the factory without the latest
firmware revision. When a 5069 (or similar) backplane module or controller
is intermittently losing network communication and a power/controller
reset only fixes it temporarily, checking and updating firmware is a
known, real troubleshooting step — not a shot in the dark. Doug has seen
an outdated firmware revision be the actual root cause of a
comms-loss/network issue before.

**Tooling:** ControlFLASH Plus, launched via FactoryTalk Linx (the Network
Browser). Order that works on Compact 5000 I/O (Doug-confirmed
2026-09-22):

1. In Logix Designer, inhibit each I/O module (Module Properties >
   Connection > Inhibit).
2. Go offline.
3. Flash the modules first.
4. Flash the controller **last**.
5. Uninhibit the modules.

Why: a Compact 5000 I/O module rejects a firmware update while its owner
controller holds an open connection to it, and Program mode keeps that
connection open — ControlFLASH Plus then reports "target device is not in
the proper mode". **Warning:** inhibiting an OUTPUT module drives its
outputs to their configured Program-mode state — check the physical
effect first.

*Corrected 2026-09-30 (Doug-approved): this section originally said
"Update the controller first, then the backplane modules." That order is
what produced the "not in the proper mode" refusal on 2026-09-22.*

Noted 2026-09-22 during a live Blue Sky BOP PLC comms-loss incident — see
`BlueSky/BLUE_SKY_STATUS.md` for that specific event.

## UDT type naming convention (source: `Casne Programming Standards for PLC.md`, converted from the original `.docx` on 2026-10-03; 2026-09-04)

This is about the **UDT type's own name** — a different thing from the
member-suffix table above.

- **Primary UDTs** (the main, general-purpose types): name them in
  **ALL CAPS** — e.g. `FLOWIN3_AOI`, `CONSPD2_AOI`.
- **Secondary UDTs** (supporting/dependent types used inside a primary
  UDT): start the name with an underscore `_`, and give the whole name
  **lowercase** letters. The leading underscore is what sorts them to the
  bottom of the UDT list in the Tag Browser, keeping primary types easy
  to find at the top.

Relevant to `generate_ignition_udt.py` (TASK_004)'s `--udt-name` option:
when generating a **primary** UDT, the name should be ALL CAPS per this
convention; the script does not enforce this itself (it takes whatever
name it's given), so follow the convention when choosing the value to
pass.

## Ignition Designer reference (tag history, UDT/instance import)

Tag-history digital/analog configuration, importing generated UDT
definitions, replacing a UDT definition that already has instances, and
the tag-instance "does not have item 'X' for overrides" error all moved
to the `ignition-designer-import` skill (2026-09-11, `/doctor` context
cleanup) — loaded on demand instead of every session. See that skill for
these topics, the Ignition version in use, the Perspective topics, and
updating existing tag instances (engineering limits and blank units,
TASK_019); not duplicated here (Lesson 9).

## Editing L5X files

- Ladder logic rungs are in `<Text><![CDATA[...]]></Text>` blocks
- Timer instructions: `TON(_DBTmr,?,?)` — `?,?` filled by Studio 5000
- `MOV(src,_Tmr.PRE)` exposes a timer preset as a visible parameter
- Branching in RLL text: `[branch1 ,branch2 ]`

### Rung structure — follow Rockwell's rules (lesson, 2026-10-28)

Where any other wording differs from Rockwell, Rockwell is right.

**What Rockwell says:**
- The last instruction on a rung must be an output instruction (Logix 5000
  Controllers Ladder Diagram Programming Manual, 1756-PM008J-EN-P, p. 15).
- Input instructions check, compare or examine a condition. Output
  instructions take an action (turn a device on or off, copy data,
  calculate a value) and pass the rung condition through (1756-PM008J).
- Compare instructions (EQU, GRT, LES, LIM, CMP) are inputs. Math (ADD,
  SUB, MUL, DIV, CPT) and move (MOV) are outputs.
- NOP passes the rung condition through, so it behaves like an output
  (Logix 5000 Controllers General Instructions Reference Manual,
  1756-RM003; edition read: 1756-RM003I).

**Working steps:**
- When a rung has input instructions but nothing to act on yet, finish it
  with NOP as the last instruction, because the rung must end in an output
  instruction. Never put NOP first, ahead of the input instructions.
- Before finishing any rung-text edit or generated rung export, check that
  the last instruction of every rung is an output instruction.
- Before building a rung export, check every tag it references against a
  fresh export of the live project, not an older copy on disk. If a tag is
  not in the file you have, stop and ask the user for a current export;
  never guess a substitute tag name.

### Rung comments and descriptions (Doug, 2026-11-08)

PLC programmers already know the items below; writing them wastes their
time and Doug has to delete them by hand.

- A rung comment says what the rung does and why, briefly. Never put in
  anything an experienced PLC programmer already knows or that is handled
  elsewhere.
- Never write in a rung comment:
  - a reminder that a JSR must call the routine, or where the JSR goes;
  - remarks about scan order or a one-scan (100 ms) delay;
  - that a polarity or other assumption was made or must be checked at
    checkout (Doug does the checkout);
  - that a remote I/O rack's or module's data may freeze when it loses
    power (handled elsewhere by a GSV test and an operator alarm on every
    rack and module).
- Do not put the name of a tag, timer, preset, counter or other element in
  a rung comment when the reader can see it in the rung; state the meaning
  or value only. Write "We allow 60 seconds for equipment to operate", not
  "We allow 60 seconds for equipment to operate (Some_Timer[1].PRE)". Name
  a tag in a comment only when it is not in the rung and the reader needs
  it to follow the logic. (Doug, 2026-11-10)
- Leave routine descriptions blank. Do not fill in a description for a new
  routine.
- Judgment calls and assumptions go in the report to Doug, never in
  comments or descriptions.

### Translating an existing routine for another device (lesson, 2026-10-28)

When a working routine is copied for a similar device:
- Build a whole sister routine as a routine-import file, following
  `.claude/skills/plc-equipment-copy/SKILL.md`.
- In the report, give a table of every source tag: mapped, guessed, newly
  created, or removed.
- For each guess, name the rung it affects in that table. Never put a CHECK
  comment or any guess or assumption wording in a rung comment or
  description (see "Rung comments and descriptions" above).
- Keep shared plant-wide tags unchanged.
- Create new tags only where there is no counterpart, and flag them.
- Where a source tag has no counterpart and the user confirms it, remove it
  from the logic rather than creating a placeholder tag, and drop any
  branch leg that becomes empty.
- Report configuration values copied from the source (limits, setpoints,
  ranges) that may not fit the new device.

### Logix Designer v38.01 freeze on online multi-rung edits (lesson, 2026-10-28)

- In Studio 5000 Logix Designer 38.01, finalizing online edits of multiple
  ladder rungs while the controller is in Remote Run can leave Logix
  Designer unresponsive. Recovery: end the process in Task Manager and
  reopen.
- Rockwell lists it as corrected in 36.06, 37.05 and 38.02 (technote
  BF33049; see the Logix Designer 38.02 corrected-anomalies release notes
  on rockwellautomation.com).
- Rockwell's workarounds: make multi-rung imports and edits offline, then
  download; or finalize in Remote Program; or edit and finalize one or two
  rungs at a time; or run Accept, Test and Assemble as separate steps
  instead of Finalize.
- When handing the user a rung import, say it is best imported offline.

### Tag-description CSV from a communications list (lesson, 2026-10-28)

To fill tag/element descriptions from a data-communication list, build a
Studio 5000 tag-export CSV (data rows:
`TYPE,SCOPE,NAME,DESCRIPTION,DATATYPE,SPECIFIER,ATTRIBUTES`).
- Leave the Rockwell header rows untouched.
- COMMENT rows: the array tag in NAME, the element or bit path in
  SPECIFIER.
- Keep arrays in export order and elements in numerical order. Skip
  elements the source document skips (no blank filler rows). Do not invent
  arrays that are not in the export.
- For unclear items, write a best guess marked `[CHECK: ...]`.
- End every on/off bit description with "(1 = ...)" so the meaning of the
  1 state is stated.
- The user may keep an extra blank row after the header rows, or use the
  data-type column to mark rows he has checked. Leave both alone, and tell
  him to clear them before import.

**Tag-only imports are CSV, never L5X (Doug, 2026-12-16).** A stand-alone
Studio 5000 tag import is a CSV (Tools > Import Tags), never an L5X. An L5X
is for routine, rung, AOI, UDT or program imports and carries its own tags.
Never hand Doug a stand-alone tags L5X. Rule and CSV layout:
`.claude/skills/plc-aoi-upgrade-carry-forward/references/studio5000-tag-import-csv.md`.

## Key design patterns

**Alarm debounce**: All alarms use a `TON` timer before setting the
alarm output. The timer preset is driven by a visible DINT parameter.

**Alarm hysteresis**: Hi/Lo alarms use a reset-level calculation
(`_Hi_Rst_Lvl = Hi_scao - Hi_Rst_Diff_scao`) to prevent chattering.

**Rollover totalizer**: `FLOWIN3_AOI` uses paired `_intm` + rollover
count (`RC`) tags because REAL precision degrades above ~16.7 million.

**REAL floating-point quirk**: Use `0.199999` instead of `0.2` to
compensate for Logix5000 REAL precision issues.

**AOI reuse across projects — a source-of-truth risk (2026-09-02)**:
Casne engineers commonly copy Add-On Instructions from a prior project
into a new one rather than write them from scratch, since many AOIs are
built to be transportable. There is a master reference program
(something like "AOI Development") intended as the canonical source,
but in practice engineers just as often grab a copy from an old project
instead of checking the master. Implication: a bug fixed inside one
project's copy of an AOI (e.g. a stray comment, a scaling error) will
NOT automatically propagate anywhere else — the same bug can resurface
in a future project that copied the old version, and the master
reference may itself be stale if nobody updated it. When auditing or
fixing AOI-level issues, keep in mind the fix is local to this project's
copy unless someone deliberately updates the master AOI Development
program too.

## Reference document conventions

- All AOIs and UDTs are documented in a single unified markdown file —
  the "Casne AOI Reference," a general, company-wide library of AOIs
  Casne has built and reused across jobs, not scoped to any one job
- Sections are sorted alphabetically — AOIs and UDTs combined
- Member/parameter names copied exactly as they appear in the XML —
  no capitalization changes of any kind
- Every section is tagged with its source — **Casne** (no `Vendor`
  attribute on the source element) or the vendor named in that
  attribute (e.g. **Rockwell Automation**)
- Casne-sourced entries append the job/file this documentation was
  drawn from to the Source line (e.g. `Casne — Blue Sky O2 program
  (job 261183-001), BOP_O2_CombinedTest_v35_Emulate.L5X`); vendor
  entries need no job appended. Every entry also carries a
  `**Last updated:**` line immediately after Source. Standing
  convention: whenever an entry is substantively touched again (new
  job's program, rewritten description, changed parameters), update
  both its Source and Last-updated lines to the newest event — see the
  skill file for the full rule
- Every section has a top-level summary paragraph sourced only from
  that entry's own `<Description>`/`<RevisionNote>`/`<AdditionalHelpText>`;
  if none exist or none are usable, the exact placeholder
  `[No description in source — needs to be written]` is used instead —
  never an inferred guess at what the AOI does
- Current reference file: `PLCHelper_Reference.md`, updated in place —
  see git history for prior versions

### Reference file format

```
## SECTION_NAME

.MemberName - Description
.MemberName - Description
```

### Exclude marker

The engineer marks parameters or members to be excluded from Ignition
with `[exclude]` at the end of the description line. Entries without
this tag are included in Ignition by default. Claude Code must never
add or remove `[exclude]` tags unless explicitly instructed.

Example:
```
.Alarm - Alarm output bit
.EnableIn - Enable Input - System Defined Parameter [exclude]
```

## Script + help-file naming convention (established 2026-09-10)

Every Python tool gets a companion help/reference markdown file, named
with the script's own base name as a prefix plus a short descriptive
suffix (e.g. `generate_ignition_tags.py`'s AOI-parameter mapping →
`generate_ignition_tags - AOI parameter help.md`). This makes the pair
sort together alphabetically in a folder listing. If a tool ever needs
more than one companion doc, each additional file keeps the same
script-name prefix so they all cluster together.

This is a lighter, script-adjacent layer distinct from
`PLCHelper_Tasks.md`'s full task write-ups — that file stays the
authoritative spec/history for each `TASK_00X`; a script's own help file
is the quick "how do I actually run this" reference sitting right next
to the tool itself, without needing to go find and search the big
catalog file.

## Tasks

Full task write-ups (purpose, inputs, process, outputs) live in
`PLCHelper_Tasks.md`, not here — that file is the catalog of what each
TASK_00X actually does. Building/updating the SCADA reference document
(TASK_001) is invoked as a Skill —
`.claude/skills/plc-aoi-reference-creation-and-update/SKILL.md`
— it is the authoritative copy; the "Reference document conventions"
section above is a condensed summary.
Reviewing data arrays passed between PLCs (Doug's conventions): see `.claude/skills/plc-comms-array-review/SKILL.md`.
Building PLC-to-PLC MSG communications: see `.claude/skills/plc-comms-build/SKILL.md`.
Copying a routine for a sister piece of equipment (B from A): see `.claude/skills/plc-equipment-copy/SKILL.md`.
Final checks on a program before commissioning (analog channel setup, scaling, zero setpoints, test leftovers): see `.claude/skills/plc-final-checks/SKILL.md`.

## Equipment abbreviation lookup table

Used by the Audit PLC task to recognize non-numeric loop identifiers.
When the audit finds a tag identifier that is not a numeric loop number,
it checks this table. If found, it is a known equipment abbreviation and
is not flagged. If not found, it is flagged for engineer review.

To add a new abbreviation, add a row to the table below. If an
abbreviation is ambiguous (can mean more than one thing), note all
meanings — the engineer must resolve which applies in context.

| Abbreviation | Meaning | Notes |
|--------------|---------|-------|
| CV | Control Valve | |
| FLR | Flare | |
| GEN | Generator | |
| LS | Lift Station or Limit Switch | Ambiguous — engineer must resolve |
| TK | Tank | |
| UPS | Uninterruptible Power Supply | |

Note: the Equipment abbreviation lookup table above is used by TASK_002
(Audit PLC) — see `PLCHelper_Tasks.md` for that task's full write-up.
