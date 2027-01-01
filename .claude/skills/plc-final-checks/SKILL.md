---
name: plc-final-checks
description: Doug's final checks on a Studio 5000 (L5X) program before commissioning - analog channels set to 4 to 20 mA, engineering scaling with alarm limits inside it, setpoints and limits left at 0, alarms latched off, test bits, AFI rungs or placeholder routines left in, and the I/O list compared both ways with the program's alias tags and with the PLC I/O drawings. Read-only; gives a pass/fail list per check with the exact card, channel or tag. Use this whenever Doug says "final checks", "pre-commissioning check", "check my I/O configuration", "are these all 4 to 20", "compare the IO list to the program", "check the IO list against the drawings", "do the IO drawings match the IO list", "does every I/O point have an alias", "is every I/O tag used", or asks whether a program is ready to download, start up or commission, even if he does not name this skill. For alarm coverage and trip acknowledgment design, use plc-code-quality-audit instead.
---

# PLC Final Checks

*PLCHelper skill. Change history: `CHANGELOG.md` in this skill's folder.*

These are the settings people forget, and most of them give no error: the
program verifies, downloads and runs, but a reading is wrong or a trip can never
happen. Finding them here is much cheaper than finding them on site.

The list is expected to grow. Add a new check as the next letter, in the same
form: what to look for, what fails, what to recommend.

## How to run

1. Work from a fresh full-program L5X export, the current I/O list (checks E and
   F) and the latest revision of the PLC I/O drawings (check F). State the
   export's name and time. If a document was not given, ask for it; run the other
   checks meanwhile and report the ones that need it as "not checked".
2. Run every check below, unless Doug asks for only some of them. Use a script
   where possible, so every channel and tag is covered and not just a sample.
3. Change nothing. This skill only reports; Doug decides each fix. Card channel
   settings are changed by hand in the module properties, offline.
4. Do not guess a transmitter range, setpoint or limit. If the right value is not
   in the program, IO list or data sheet, say which document is needed.

## Reading the export

- Card settings are in each `Module` element's `ConfigTag`. Use the
  `Data Format="Decorated"` block, where each channel (`Ch00`, `Ch01`...) has
  named members: `Range`, `LowSignal`, `HighSignal`, `LowEngineering`,
  `HighEngineering`, and on outputs `LowLimit` and `HighLimit`.
- To find the tag on a channel, look for the alias to
  `Local:<slot>:I.Ch<NN>.Data` or `Local:<slot>:O.Ch<NN>.Data`. A remote rack
  uses its adapter's name instead of `Local`. Some programs have no alias and
  copy the channel to a tag in a mapping routine, so search the rungs too before
  calling a channel spare.
- `Range` is a code, and the codes depend on the card:

| Card | 0 to 20 mA | 4 to 20 mA | Basis |
|---|---|---|---|
| 5069-OF8 | 4 | 5 | Seen in an export |
| 5069-IF8 | 4 | 5 | Excerpt of Rockwell's tag table; confirm on screen |
| Any other card | unknown | unknown | Confirm on screen or in Rockwell documentation |

  For a card not confirmed, ask Doug to open one channel and read its range,
  then compare it with the code in the export. Some HART input cards export no
  `Range` member; judge those on the signal values and the module screen.
- If a card's settings cannot be read, report it as "not checked", never as a
  pass.

## Checks

### A. Current channels are 4 to 20 mA

About 98% of the current I/O here is 4 to 20 mA, but new channels default to 0
to 20. For every current input and output channel in use, check both:

- the range setting is 4 to 20 mA
- the low signal is 4 and the high signal is 20

They are separate settings, so one can be corrected and the other missed. Fail
the channel if either is wrong or they disagree. Recommend 4 to 20 mA unless the
IO list or data sheet says the device is something else.

List spare channels still at the default in one note, not as failures. Voltage,
RTD and thermocouple channels are outside this check.

### B. Engineering scaling is real, and the alarm limits fit inside it

- **Default scaling.** Flag a channel still at 0 to 100, unless the signal
  really is a percentage (a valve position, for example).
- **Rescaling.** Before judging, follow the signal. A scaled card value may feed
  an alarm instruction directly, or logic or an AOI may scale it again. With a
  second scaling, judge the final range and check that the two agree.
- **Alarm limits.** Every alarm and trip limit on the signal must lie inside the
  engineering range. A high trip at 250 on a 0 to 100 signal can never happen.
- **Like channels.** Compare channels that do the same job, such as the A and B
  devices. A different range or limit on one is worth a question.
- **True range.** Transmitter ranges come from the instrument data sheets. If
  the sheet is not available, report the range as "not confirmed".

### C. No setpoints or limits left at 0

Look for setpoints, output limits, alarm limits and timer presets that are still
0, and for output maximums below what the device has to run to. Check the value
in the tag data, and whether logic writes it before use: a tag written every
scan is not a fault. A 0 can be correct (a low limit, for example), so say why
each one looks wrong.

### D. Nothing left over from testing

- alarm-disable bits latched or held on by logic, or left at 1 in the tag data
- test bits that are on, and test routines (for example `ZZ_` tags) still called
- `AFI()` rungs, and branches bypassed around an interlock
- placeholder routines that are empty or only a `NOP()`, especially ones that
  are called as if they worked

Some may be deliberate. Report them with what they turn off, and let Doug say
which stay.

### E. I/O list against the program

Each part catches a different mistake, so report E1 to E5 separately:

- **E1. Every point on the list has an alias tag** in the program. Points the list
  marks as spare need none.
- **E2. Every one of those aliases is used by logic.** An input must be read and
  an output must be written. An output that is only read is a fail.
- **E3. Every I/O alias in the program is on the list.** Aliases to a channel's
  diagnostics (fault, overrange, underrange) belong to that channel's entry.
- **E4. No I/O point has more than one alias.** Compare the full address, so a
  channel's data and its diagnostics are not counted as duplicates.
- **E5. Each alias points to the rack, slot and point the list shows.**

Also flag logic, including AOI bodies, that uses a card address directly without
an alias.

Reading the list:

- Layouts differ between jobs. Find the columns from the headers, and skip rows
  for other PLCs. Open workbooks read-only and run no macros.
- Match on rack, slot and point first, then compare the names. Names often differ
  in small ways (a dropped suffix, `RUN` for `RUN_CMD`); that is not a fail. A
  different device or signal at the same address is an E5 fail.
- Check that the list's own slot order and point numbering (from 0 or 1) agree
  with the program's cards before calling a mass of mismatches real.

Deciding whether a tag is used:

- A tag passed to an AOI or a JSR counts as use. Judge read or written by the
  role of that operand: for an AOI, the parameter's `Usage` in its definition
  (Input is read, Output is written, InOut can be either, so look inside).
- Match operands to parameters by position. A ladder call lists the instance
  first, then only the parameters marked `Required`, in definition order.
- Include function block references and structured text, not only rungs.
- A tag on a rung that only ends in `NOP()` is displayed, not used.
- A tag used only in a routine that is never called is not used either.

### F. I/O list against the I/O drawings

The panel is wired from the drawings and the program is written from the list.
Where the two disagree, a device lands on a point the program reads as something
else. Treat every mismatch as serious, and report both directions separately:

- **F1. Every point on the list is on the drawings.**
- **F2. Every point on the drawings is on the list.**

For each point compare the rack and slot, the channel or point, the tag or
device, and the signal direction (input or output). Also compare the card model
in each slot, and the signal type where both documents show it.

Versions:

- Ask for the latest drawing revision, and do not assume the set in the folder is
  the latest. Take the revision from the title block of each I/O sheet, because
  sheets in one set can differ.
- State the drawing number, revision and date, and the I/O list's file name and
  version. If more than one I/O list is on hand, ask which one governs.

Reading the drawings:

- List the I/O sheets first, and account for every card and every point on them,
  spares included. A point that is a spare in one document and used in the other
  is a mismatch.
- Look at the sheet image as well as the extracted text. Text pulled from a
  drawing often loses which label belongs to which terminal.
- Report a point that cannot be read as "not checked", with its sheet number. Do
  not fill it in from the I/O list; that hides the very mismatch being looked for.
- Settle the numbering (slots and points from 0 or 1) before calling a mass of
  mismatches real. Small spelling differences in a tag are a note, not a fail.

For each mismatch, give what the list says, what the drawing says with its sheet
number, and **which side the program follows**: the list, the drawing or neither.
That tells Doug whether the program has to change or only a document. Do not
decide which document is right; that is a question for whoever owns them, and on
a built panel the wiring itself has to be checked.

## Report

In chat, no report file, as a numbered checklist (format in claude-workflow's
`.claude/skills/checklist/SKILL.md`):

1. One line per check: letter, pass or fail, how many items were checked, and
   how many failed or were not checked. Passes are shown because Doug needs to
   know the check was done. Check E gets five lines, E1 to E5, and check F two,
   F1 and F2, with the drawing revision and I/O list version compared. Put any F
   mismatch first in the findings and call it serious.
2. Under a failed check, one item per finding: card and channel (or tag),
   current setting, recommended setting, and what goes wrong if it stays. Sort
   by rack, slot and channel, or by tag name.
3. Anything that needs a data sheet, a look at the module screen, or Doug's
   decision.

Example finding (slot 5, channel 02, tag P101A_Speed_Ref):

> Slot 5 Ch02, P101A_Speed_Ref: range 0 to 20 mA, signal 0 to 20. Set both to 4
> to 20. Now a 0% command sends 0 mA instead of 4 mA, so the drive reads every
> speed below 100% as too low.
