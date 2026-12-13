# Worked example: O2_MV110 onto MODVLV_AOI (2026-12-13)

First UDT-to-AOI comparison, done read-only from the BOP (source) and O2
(target) L5X exports. Use it as the pattern for the next device.

## Step 1 result

Only one tag in O2 uses the old `MODVLV` UDT: `O2_MV110`.

## The two AOIs in the source program

- **MODVLV_AOI (BOP rev 1.2)**, "simple modulating valve control":
  Position_CMD from Position_SP; `config_binary`; `config_type` (0 = analog,
  1 = limit switch); fail-open and fail-close alarms with timers; State;
  ValveClosed and ValveOpened outputs; AUTO/MAN mode parameters. It has no
  `Offline_scdo` and no `AUTO_STATUS` output.
- **MODVLV_PIDE_AOI (BOP rev 1.1, exists only in BOP)** adds PIDE control of
  that valve: CV limits, SP/CV transfer, held in Program control (ProgProgReq
  on, ProgOperReq off), bumpless auto/manual tracking. It expects the PIDE PV
  to be wired in the FBD. It must be called before the valve's MODVLV_AOI
  call.

## Step 2 result: routine A2_O2_Flow_MV110 (20 rungs, 0 to 19)

| Routine rung(s) | What they do | Covered by the AOI |
|---|---|---|
| 0, 1, 3 | Comment/NOP rungs and the dosing-or-staged bit | No, application logic |
| 2 | CV limits moved to the PIDE; flow transmitter value moved to the PIDE PV | Partly: limits handled, but the AOI expects the PV wired in the FBD |
| 4 | Valve command picked by which controller is selected: 100 when FM-100 controls, PID position when MV-110 controls, 0 when not dosing | No, process logic |
| 5, 6 | SCADA auto/manual latching | Yes, except O2 uses `Offline_scdo`, which the AOI lacks |
| 7, 8, 12, 15 | PIDE auto/manual, bumpless transfer, tracking | Yes, via MODVLV_PIDE_AOI |
| 9 | Gradual close when the train stops | No: the AOI sends 0 immediately |
| 10, 11 | Operator/autotune mode with an off-delay that returns control to the program | No: the PIDE AOI keeps program control only |
| 13, 14 | Fail-closed and fail-open alarms | Partly: the AOI compares position with the command; O2 compares position with min/max and the limit switches |
| 16 to 19 | Write `AUTO_STATUS_scai` values 1 to 4 | No: the AOI has no such output |

## Behavior differences Doug must decide

1. **Gradual close vs. immediate 0.** MV-110 is the fail-closed O2 shutoff
   valve (per its rung comment). This is a process question, probably for
   the client's engineer.
2. **Loss of operator/autotune mode.** The PIDE AOI keeps program control
   only.
3. **AUTO_STATUS_scai.** Find out whether Ignition reads it; the AOI does
   not write it.
4. **Offline_scdo** has no AOI equivalent.

## Conclusion

The two AOIs replace roughly half the routine. A smaller routine stays for
rungs 0 to 4 and the status writes.

**Caveat:** this comparison used the AOI parameters and help text, not a
rung-by-rung read of the AOI logic. Doug said not yet to the rung-by-rung
read.

## Open decision

Whether O2_MV110 moves to MODVLV_AOI alone, or to MODVLV_AOI plus
MODVLV_PIDE_AOI (O2_MV110 has a PID auto bit). Doug said to work it out
carefully; do not decide it for him.
