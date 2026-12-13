---
name: plc-comms-array-review
description: Doug's working conventions for reviewing data passed between PLCs - DINT and REAL arrays, control bits in word 0, telling raw float bits from scaled values, vendor point-of-view lists, his instrument tag and AOI instance naming, client value files, and confirming whether exchanged mode bits are feedback or a request. Use it whenever Doug asks to review a comms or message array, compare a vendor's tag or register list, check PLC-to-PLC handshake data, decode odd giant integer values, or pull "GC tags" or other values for a client, even if he does not name this skill.
---

# PLC Comms Array Review: working conventions

*How Doug reviews data passed between PLCs, and what he assumes without saying it. PLCHelper skill. Change history: `CHANGELOG.md` in this skill's folder.*

Apply these conventions as given. Doug assumes them, so do not ask him to restate them or flag them as surprises.

## Data arrays between PLCs
1. Data passed between PLCs normally goes in an array of DINTs or an array of REALs. One array holds one type, so REALs and DINTs cannot be mixed in an array.
2. In an array of DINTs, word 0 is often used for control bits. A bit address like [0].1 only works on an integer word. An array of BOOLs sent in a message is unusual (and possibly not possible).
3. A common slip: the new-tag dialog defaults to DINT, so a programmer who meant an array of REALs ends up with DINTs.
4. A vendor list that says "REAL" for entries in a DINT array means one of two things: raw float bits, or a value scaled by a factor such as x10.
5. Array length is not a communications issue; the programmer makes it bigger if needed. Gaps with no entries are fine. An element used by two tags is not fine.
6. A vendor's list is written from the vendor PLC's point of view: their output is our input, and the reverse.

## Telling raw float bits from a scaled value
7. Raw float bits show up as giant integers, about 1.0 to 1.2 billion for normal positive values, and negative giants for negative values. Reinterpret the 32-bit integer as an IEEE 754 float; if it decodes to a sensible reading (for example 1,106,468,864 becomes 30.42), they are float bits.
8. A scaled value shows up as an ordinary number that is off by a factor.
9. Both can appear in the same project, in different arrays.

## Tag naming convention (Doug's)
10. For an instrument such as LIT-123, the input tag is LIT_123 (the dash becomes an underscore) and the AOI instance, such as a LEVELIN3_AOI, is named LIT123. Filtering the tag database for 123 shows both. A difference of only an underscore between instance and input is the convention, not a rename leftover.
11. A list of tags built from an L5X is also a self-check for tags that were renamed and the old one forgotten.

## Reading values for others
12. "GC tags", and similar, means the ANALOG_hwai input of each LEVELIN3_AOI, because that is where Doug looks at the PLC. The scaled value is the AOI's Percent_scai.
13. A file for a client is by default two fields: the tag name and the value, with no descriptions or analysis. This changes if the client's needs change (Standing Rule 47 in LESSONS_AND_RULES.md).
14. An L5X saved just before it is exported, while online, carries the live values in the file.

## Wording
15. Write DINT and DINTs, REAL and REALs, BOOL and BOOLs. Voice-to-text gives "dents", "reels" and "bulls".

## Mode bits exchanged between parties
16. When two parties exchange a pair of mode bits (for example Auto Mode and Manual Mode), confirm with the other party whether each bit is feedback (the status of their own selector) or a request (a command from our side) before coding it. A pair that looks like feedback can be a request; coded as feedback, the mode can never be requested from our side.
