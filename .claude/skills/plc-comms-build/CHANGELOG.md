# plc-comms-build: change history

Change history for `PLCHelper\.claude\skills\plc-comms-build\SKILL.md`. Not loaded with the skill.

## 2027-01-01, later: message routine always named `Comms_Messages`

- Doug's decision: one message routine for all partner PLCs, always named
  `Comms_Messages`, never with a partner's name. The per-partner data routines
  (`Comms_<Source>_to_<Destination>`) are separate, and the skill now says so.
- Changed: SKILL.md design rule 2 and "Names"; the top of the rung template.

## 2027-01-01: created

- Written at Doug's direction, from his requirements and the message state
  machine in a working program. No test runs; not yet used on a job.
- Two additions to that state machine: the failed branch is gated by
  `XIO(MSG_StateChanged)`, and a catch-all rung returns an unused state number
  to 0. Both follow earlier state machine lessons.
- The shared comms fault bit is replaced by one delayed alarm per partner PLC.
- The message timer defaults to 35 s so that it is longer than the MSG's own
  30 s timeout.
