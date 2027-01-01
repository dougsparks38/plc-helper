---
name: plc-comms-build
description: Builds PLC-to-PLC communication with MSG instructions in Logix 5000 / Studio 5000 - the message state machine that runs one MSG at a time, the Comms_<Source>_to_<Destination> DINT and REAL arrays, one "communication lost" alarm per partner PLC, and a setup sheet for each MSG (path, source element, destination tag, length). Use this whenever Doug asks to read data from another PLC, set up messages or comms between PLCs, add a message, add another PLC to the comms, build a message routine or state machine, name a comms array, add a comms-loss alarm, or fill in a MSG configuration, even if he never says "MSG" ("get the tank level from the other PLC", "the two PLCs need to talk"). Not for reviewing or decoding existing arrays or a vendor's tag list (plc-comms-array-review), and not for Modbus or Ignition.
---

# PLC Comms Build: reading data from another PLC

*PLCHelper skill. Change history: `CHANGELOG.md` in this skill's folder.*

People maintain this code for years, and configuring the MSG instructions is the
part that hurts. So every message looks the same, every name follows one
pattern, and every MSG comes with a filled-in setup sheet.

Examples use AREA1 (the PLC being programmed) and two partners, AREA2 and AREA3.

## Kept elsewhere (follow, not repeated here)

- PLCHelper `CLAUDE.md`: "Rung structure" and "Rung comments and descriptions".
- `..\plc-comms-array-review\SKILL.md`: array conventions (control bits in
  word 0, one type per array, mode bits as feedback or request), and decoding
  values that look wrong after a message works.
- `PLCHelper_Lessons.md` (local file): search it for "comms", "import" and
  "state machine".
- `references\rung-template.md` in this skill: the rungs. Read it before
  building.

## Design rules

1. **The PLC that needs the data reads it.** Use CIP Data Table Read only, never
   a write into another PLC. The reader knows whether its own read worked, and
   nobody has to hunt in another program for what is changing a tag. Two-way
   data is two reads, one in each PLC. If a partner insists on writing into our
   PLC, stop and ask Doug.
2. **One MSG at a time.** All MSGs in the PLC go through one state machine in
   one routine, `Comms_Messages`. First search the export for other MSG instructions. If a message
   routine exists, extend it; do not build a second one beside it.
3. **Every message can fail without stopping the others.** Done, error and
   timeout all move to the next state. Only the problem bit differs.
4. **Data crosses in arrays, even a single value.** Usually DINT or REAL.
5. **One "communication lost with <PLC>" alarm per partner.** A new partner gets
   a new alarm. A shared fault bit tells the operator something is wrong but not
   which PLC.

## Names

| Item | Pattern | Example |
|---|---|---|
| Array | `Comms_<Source>_to_<Destination>_DINTs` or `_REALs` | `Comms_AREA2_to_AREA1_DINTs` |
| MSG tag | `MSG<nn>_<Source>_DINTs` or `_REALs` | `MSG01_AREA2_DINTs` |
| Message timeout | `MSG<nn>_Tmr` | `MSG01_Tmr` |
| Message problem bit | `MSG<nn>_Problem` | `MSG01_Problem` |
| Comms-lost timer and alarm | `Comms_<Partner>_Lost_Tmr`, `Comms_<Partner>_Lost_alm` | `Comms_AREA2_Lost_alm` |
| State machine | `MSG_State`, `MSG_StateChanged`, `MSG_StateLog`, `MSG_Wait` | |
| Message routine | `Comms_Messages`, always | `Comms_Messages` |
| Data routine, one per partner | `Comms_<Source>_to_<Destination>` | `Comms_AREA1_to_AREA2` |

- `Comms_Messages` holds the state machine, every MSG and the comms-lost alarms
  for all partners, so it never carries a partner's name. The data routine holds
  the logic that fills the array a partner reads from us. Keep the two apart: a
  partner's name on the message routine makes it look like that partner's data
  routine, which sits right next to it in the list.

- "Comms" groups the arrays alphabetically, the middle shows the direction, the
  suffix shows the type. Leave the array size out of the name; sizes change.
- Use the same array name in both PLCs. If the partner's PLC already has its own
  name, keep ours on our side and put theirs, exactly as spelled, on the setup
  sheet.
- The message number equals its state number, two digits everywhere.
- When extending an existing routine, keep the names it already has and report
  the mismatch. Do not rename without Doug's OK.

## Ask before building

Ask only what the export, the project notes and Doug's request do not already
answer. Give a recommendation with each question.

1. **Partners and data.** Which PLCs, and what does each one need from the
   others? Get the values, their type, and roughly how many.
2. **Path.** Is the partner in the I/O tree, and under what name? If not: its
   controller model, slot, and the Ethernet module or port we go out through.
3. **The partner's side.** Who programs it, and can they create the array we
   read, or does one exist already?
4. **Is the partner online yet?** If not, its alarm will stay on until it is.
   Recommend adding its messages when it can be reached.
5. **Alarm delay.** Default 1 minute. Tell Doug the client often wants a
   different time, so it is worth asking them.
6. **Heartbeat?** A good read proves the partner's controller answers, not that
   its program is running. Recommend one where its data drives control. Prefer a
   counter that keeps increasing: a bit that toggles can be read at the same
   value every time and look dead. Whoever receives a heartbeat must watch it;
   one that nobody checks protects nothing.
7. **What happens on link loss?** The array keeps its last values, so the
   program goes on using old data. Decide for each value used in control: hold,
   go to a safe value, or stop the equipment. Recommend that a permissive goes
   to 0. Ask how fast, too: the 1 minute alarm delay is for the operator and may
   be far too slow for control.

The heartbeat and the link-loss response are project decisions. Do not build
either one on assumption.

## Build

1. **Get a fresh full-program export** and take tag names, scopes and
   instruction spelling from it (newer versions write EQ, NE and MOVE; older
   ones EQU, NEQ and MOV).
2. **Show Doug the plan first:** the message list (number, partner, source
   array, destination array, length), new tags, alarms and timer values.
   Creating tags needs his yes.
3. **Write the rungs** from `references\rung-template.md`.
4. **Set the times.**

   | Timer | Default | Note |
   |---|---|---|
   | `MSG_Wait` | 2 s | Runs at startup and between passes, to keep traffic down |
   | `MSG<nn>_Tmr` | 35 s | Must be longer than the MSG's own timeout, 30 s by default |
   | `Comms_<Partner>_Lost_Tmr` | 60 s | The client's choice |

   The message timer is only a backstop; the MSG normally reports its own error
   first. If the timer is the shorter one, the state machine moves on while the
   old message is still open, and two messages run at once.

   If 30 s is too slow, shorten the MSG's `.UnconnectedTimeout` and
   `.ConnectionRate` and keep the timer longer. Do not set `.TO` from logic;
   Rockwell release notes warn it can cause a major fault. Leave DN, EN, ER, EW
   and ST alone as well.
5. **Work out the slowest pass.** A dead partner can use the full timeout for
   each of its messages on every pass, and the healthy partners update that much
   slower. Add it up and tell Doug. Any heartbeat or stale-data timer must be
   longer than this, or one dead PLC raises false alarms on the others.
6. **List the partner's side:** the arrays its programmer must create, and the
   messages that PLC needs to read ours.

## MSG setup sheet (one per message, always delivered)

Fill in every value. Put each value Doug has to type in its own code box.

**MSG01_AREA2_DINTs: reads 32 DINTs from AREA2**

| Field | Value |
|---|---|
| Message Type | CIP Data Table Read |
| Source Element (tag in AREA2) | `Comms_AREA2_to_AREA1_DINTs[0]` |
| Number of Elements | `32` |
| Destination Element (tag in this PLC) | `Comms_AREA2_to_AREA1_DINTs[0]` |
| Path | AREA2's name in the I/O tree, with Browse |
| Connected / Cache Connections | both checked |

Steps:

1. Before starting, check that the source array exists in AREA2 as a controller
   tag, with External Access not set to None.
2. Open the MSG with the `...` button. On the Configuration tab set Message Type
   first, because the other fields depend on it.
3. Type the Source Element. It lives in the other PLC, so Studio cannot browse
   to it or warn about a typo. Include the `[0]`.
4. Enter the Number of Elements. It counts array elements, not bytes, and must
   fit inside both arrays.
5. Pick the Destination Element. Its type must match the source: DINT to DINT,
   REAL to REAL.
6. On the Communication tab, Browse to the partner and select it. If it is not
   in the I/O tree, the path has to be typed, and its form depends on the
   hardware. Look it up for that hardware; do not guess.
7. Check Connected and Cache Connections. Rockwell recommends both for messages
   that repeat often to the same device.
8. Once online: the problem bit is 0, and a value known in the partner shows in
   the right element here. If the MSG shows an error, write down the error code
   and the extended error code.

## Adding to an existing routine

**A message:**

1. Create its MSG tag, timer and problem bit, and its array if needed.
2. Copy the last message rung and renumber everything in it.
3. Point the previous message at the new state. That is two MOVEs, one for done
   and one for failed.
4. The new last message goes to state 0, also in two places.
5. Raise the limit in the catch-all rung. If this is missed, the new state is
   thrown back to 0 as soon as it starts.
6. Add the problem bit to its partner's alarm rung.

**A partner:** the same, plus its own timer and alarm rungs.

**Removing a message:** undo all six. A problem bit left on would otherwise hold
the alarm on for good.

## Deliver

- Routine-only L5X imports, never the whole program. In an existing routine, up
  to 4 changed rungs can go as a rung import; more than that, send the routine.
- A routine import does not bring its JSR. Say which routine needs it.
- New tags travel with the routine. Existing tags are set to Use Existing in the
  import dialog. A rung import does not bring timer presets, so list them to be
  set by hand; a timer with preset 0 is done at once.
- If the file carries MSG configuration, copy the attribute layout from a MSG in
  the same project's export. Doug still checks each MSG against its sheet.

Before handing over, check with a script:

- the XML parses, and every rung and branch ends in an output instruction
- every tag is in the export or on the new-tag list
- every state has a rung, and its done and failed moves go to the same next state
- every problem bit is in exactly one partner's alarm
- every message is a read, and each MSG matches its setup sheet
- lengths fit both arrays and types match

## Report to Doug

In chat, as one numbered list, no report file. Include what applies:

1. Questions that block the build, each with a recommendation
2. Import files in order, with the dialog choices and the JSR location
3. The setup sheet for each MSG
4. What the partner's programmer has to do
5. Timer values, the slowest pass, and the alarm delay to confirm with the client
6. Test steps: for each partner, a good read, then link lost (alarm after the
   delay, other partners still updating), then link restored

## Sources

Rockwell Automation: Logix 5000 Controller Messages (1756-PM012), Logix 5000
Controllers General Instructions (1756-RM018 and 1756-RM003), and the Studio
5000 help page "Message (MSG)". Read through search excerpts on 2027-01-01, not
in full. Check the installed version's help where an exact limit matters.
