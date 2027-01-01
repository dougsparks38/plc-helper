# plc-final-checks: change history

Change history for `PLCHelper\.claude\skills\plc-final-checks\SKILL.md`. Not loaded with the skill.

## 2027-01-01: check F added

- Check F, I/O list against the PLC I/O drawings, both directions (F1 and F2), at Doug's direction. Every mismatch is serious and shows which side the program follows. The latest drawing revision is now an input, and the report names the revision and I/O list version compared.
- Description extended to match. "How to run" now allows running only the checks Doug asks for.
- No test runs; not yet used on a job.

## 2026-12-31: check E added

- Check E, I/O list against the program, in five parts reported separately (E1 to E5), at Doug's direction. The I/O list is now an input.
- Description extended so a request to compare the I/O list with the program loads this skill.

## 2026-12-31: created

- Written at Doug's direction with checks A to D; more checks are expected.
- Range codes: 5069-OF8 from an export; 5069-IF8 from a search excerpt of Rockwell's "Device-defined data types (5069-IF8)" page (the page itself could not be opened). Other cards not confirmed.
- No formal skill test runs.
