# Studio 5000: tag-only imports are CSV, never L5X

*Added 2026-12-16 on Doug's instruction. Applies to every Studio 5000
delivery, not only AOI carry-forward work.*

## The rule

- **Tags on their own = CSV.** When Doug needs tags created and no routine,
  rung, AOI or program import is carrying them, deliver a CSV in Studio
  5000's tag import format. Doug imports it with Tools > Import Tags.
- **L5X = routine, rungs, AOI, UDT or program.** An L5X is for Import
  Routine, Import Rungs, an AOI, a UDT or a whole program. The tags those need
  travel inside that L5X and are created by its import.
- **Never call an L5X a "tag import"** and never hand Doug a stand-alone
  L5X that holds only tags. Doug has no use for one: his stand-alone tag
  import is the CSV.
- **When a routine or rung import carries the tags, say so in the import
  steps:** "the tags come in with the routine import". Do not add a separate
  tag step for them.

**Why.** On 2026-12-14 and 2026-12-15 agents delivered L5X files holding only
tag definitions and named them as tag imports. Doug (2026-12-16): a tag
import is a CSV file, not an L5X. Meanwhile routine L5X imports created
their own tags with no extra step (lesson 2026-11-13, "Partial L5X imports:
tags travel with the routine, JSRs do not").

## CSV layout (from PLCHelper_Lessons.md, 2026-11-30, imported successfully)

Copied from the lesson "Logix tag-import CSV format (controller-scope
tags)". Do not add or rename columns.

- Header lines `remark,"CSV-Import-Export"` and the rest of the Rockwell
  header block, version `0.3`.
- Then the column row `TYPE,SCOPE,NAME,DESCRIPTION,DATATYPE,SPECIFIER,ATTRIBUTES`.
- TAG rows with an empty SCOPE (controller scope) and ATTRIBUTES
  `(RADIX := Decimal, Constant := false, ExternalAccess := Read/Write)`.
- ASCII, CRLF line ends.
- Tag names are 40 characters at most; check every name length yourself
  (lesson 2026-11-30).
- Build the header block from a working tag CSV or a Studio 5000 tag export
  Doug provides; do not write it from memory.

## Not confirmed (do not guess; ask Doug or test on his side)

- **Program-scope tags:** only controller scope (empty SCOPE) is confirmed.
- **Radix for non-integer types:** the confirmed rows used
  `RADIX := Decimal`. What a REAL row's ATTRIBUTES should hold is not
  confirmed.
- **Array elements and bit comments:** PLCHelper CLAUDE.md (2026-10-28,
  "Tag-description CSV from a communications list") describes COMMENT rows
  with the array tag in NAME and the element or bit path in SPECIFIER, built
  from a tag-export CSV. A successful import of such rows is not recorded
  in the lessons file.
- **Array dimensions on a TAG row:** not confirmed.
