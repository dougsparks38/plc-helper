# PLCHelper — Work Log
*Dated history of work done, failed attempts and fixes, decisions and lessons for PLCHelper itself (the tool, not any one job's use of it — job-specific detail goes in that job's own work log). Entries follow `claude-workflow/PROJECT_WORK_LOG_FORMAT.md` (Rule 41): newest first, add-only, no IP addresses, email addresses, or contact details. Git-tracked and pushed to GitHub — no client-confidential detail; PII scan (Rule 36) before every push.*

---

### 2027-01-01 — no job number — plc-final-checks: I/O list against I/O drawings added
- **Work done:** Added check F to `.claude/skills/plc-final-checks/` (`SKILL.md`, `CHANGELOG.md`): a two-way comparison of the I/O list and the PLC I/O drawings by slot, point, tag or device, and signal direction. Every mismatch is reported as serious, with the side the program follows. Description updated. Written, not yet used on a job.
- **What failed / what fixed it:** nothing failed.
- **Decisions:** Approved by Doug, relayed by the Assistant session: extend this skill instead of making a new one.
- **Learned:** nothing beyond what the skill records.
- **Open / follow-up:** first use on a real drawing set.
- **Billing note:** tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2027-01-01.

### 2027-01-01 — no job number — new skill: plc-comms-build
- **Work done:** Wrote `.claude/skills/plc-comms-build/` (`SKILL.md`, `references/rung-template.md`, `CHANGELOG.md`): building PLC-to-PLC MSG communications, with a message state machine, `Comms_<Source>_to_<Destination>` arrays, one comms-lost alarm per partner PLC and a setup sheet for each MSG. A script confirmed that every template rung and branch ends in an output instruction. Written, not yet used on a job.
  - Later the same day, after the first use on a job: the skill now always names the message routine `Comms_Messages` (one for all partner PLCs) and keeps it separate from the per-partner data routines. Doug's decision.
- **What failed / what fixed it:** Rockwell's manual and help pages refused direct reads (403); the MSG facts come from search excerpts, and the skill says so.
- **Decisions:** Approved by Doug, relayed by the Assistant session: keep the two additions to the existing state machine (one contact so that done wins over timeout in the same scan, and a catch-all rung for an unused state number), and keep the 35 s message timeout.
- **Learned:** a message timer equal to the MSG's own default timeout (30 s) can move the state machine on while the old message is still open, so the timer must be the longer of the two.
- **Open / follow-up:** first use on a real comms build.
- **Billing note:** tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2027-01-01.

### 2026-12-31 — no job number — new skill: plc-equipment-copy
- **Work done:** Wrote `.claude/skills/plc-equipment-copy/` (`SKILL.md`, `CHANGELOG.md`): building the routines for a sister piece of equipment (B) as a functional copy of an existing one (A). One pointer line added to the Tasks section of `CLAUDE.md`. Written, not yet used on a job.
- **What failed / what fixed it:** nothing failed.
- **Decisions:** Doug's: no formal skill test runs; he will test it on the next routine copy.
- **Learned:** nothing beyond what the skill records.
- **Open / follow-up:** first use on a real routine copy.
- **Billing note:** tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2026-12-31.

### 2026-12-26 — no job number — TASK_012: last three alarm definitions recorded as imported
- **Work done:** `LEVELIN3_AOI`, `VARSPD_AOI` and `MODVLV` alarm definition files confirmed imported by Doug, stated 2026-12-26. Nothing left to import. `PLCHelper_Tasks.md` and `PLCHelper_Status.md` updated. Finished.
- **What failed / what fixed it:** nothing failed; both files still showed the three as waiting.
- **Decisions:** none.
- **Learned:** nothing new.
- **Open / follow-up:** none.
- **Billing note:** tool work.
- **Source:** Doug, 2026-12-26, through the Assistant session.

### 2026-12-26 — no job number — remaining MergeOverwrite mentions corrected to Overwrite
- **Work done:** Import instructions now say `Overwrite` in `generate_ignition_udt.py` (printed text), `csv_to_ignition_opc_tags - help.md`, `PLCHelper_Tasks.md` (TASK_005, TASK_010, TASK_012, TASK_019), and in comments in `generate_ignition_eng_limits.py` and `fix_alarm_tags.py`. Records in `PLCHelper_Tasks.md` and `PLCHelper_Status.md` of Doug importing with `MergeOverwrite` corrected with dated notes. One line added to the `ignition-designer-import` skill so its UDT definition section matches. No script behavior changed; `py_compile` passes. Finished.
- **What failed / what fixed it:** nothing failed. Older entries in this log that say `MergeOverwrite` was used or proposed are superseded by this one and left as written.
- **Decisions:** Doug's: correct the records to `Overwrite`, the only policy he has used.
- **Learned:** where an instruction relied on `MergeOverwrite` to keep something the file leaves out, the file must carry it under `Overwrite`.
- **Open / follow-up:** none.
- **Billing note:** tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2026-12-26.

### 2026-12-26 — no job number — ignition-designer-import skill: collision policy corrected to Overwrite
- **Work done:** Updated the skill (`SKILL.md`, `references/engineering-limits-and-units.md`, `references/udt-import-replace-and-overrides.md`, `CHANGELOG.md`) and `generate_ignition_eng_limits - help.md`: tag instances are imported with `Overwrite`, written complete from a fresh export. The `MergeOverwrite` advice for replacing a UDT definition is kept but marked documentation only, to be raised with Doug first. Finished.
- **What failed / what fixed it:** the 2026-12-25 entry below is wrong about the policy. Both the failed partial import and the good complete imports used `Overwrite`; the blanked parameters are consistent with `Overwrite` replacing a tag with only what the file holds.
- **Decisions:** Doug's: he only uses `Overwrite` and has never used `MergeOverwrite`.
- **Learned:** complete instances under `Overwrite` are the proven combination.
- **Open / follow-up:** `PLCHelper_Tasks.md`, `PLCHelper_Status.md` and some script text still name `MergeOverwrite`; not changed here, reported to the Assistant session.
- **Billing note:** tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2026-12-26.

### 2026-12-25 — no job number — TASK_019 built: engineering limits and blank units on existing Ignition tag instances
- **Work done:** Built `generate_ignition_eng_limits.py` and its quick-help file. It reads a tag export and a program L5X and writes an import file that sets `engLow` / `engHigh` on the set point members of each `LEVELIN3_AOI` and `FLOWIN3_AOI` instance, and with `--fill-units` fills a blank `EngUnit` from the rung comment. Used on a real job: 44 instances, 160 members, 11 units filled; checked by a separate script, then imported by Doug with no errors. Added TASK_019 to `PLCHelper_Tasks.md` with a pointer from TASK_005. Updated the `ignition-designer-import` skill (new reference `engineering-limits-and-units.md`, two new sections, corrected partial-instance advice, wider description). Finished.
- **What failed / what fixed it:** the first import file held only the targeted members, relying on the documented `MergeOverwrite` wording that missing properties are kept. On import, the instances' Description, DeviceName and EngUnit came in blank and the members went to Error; Doug restored the tags from the original export. Fixed by writing every instance complete, exactly as exported, with only the intended values changed. A one-tag file passed first, then the full file. The collision policy used on the failed import is not known; the passing full import used `MergeOverwrite`.
- **Decisions:** Doug's: limits go on each tag instance, never in the UDT; copy the `LEVELIN3_AOI` values as they are, even when not configured yet; skip `CONSPD4_AOI`, `MODVLV_AOI` and `VARSPD_AOI`; fill units only where blank; update the skill only after the import passed, without formal skill test runs.
- **Learned:** a partial tag instance is not safe to import over a live one. Units can be read from the program when the rung comment follows the `4 to 20 mA = X to Y <units>` form, which TASK_005 had recorded as not possible.
- **Open / follow-up:** nothing for the tool; rerun it on a fresh program export after the PLC ranges are corrected (job detail belongs in the job's own log).
- **Billing note:** tool work; the job use belongs to the job's own log. Extra time went to the failed first import and rebuild.
- **Source:** PLCHelper dispatch from the Assistant session, 2026-12-25.

### 2026-12-14 — no job number — plc-aoi-upgrade-carry-forward: UDT-to-AOI steps 3 to 6 and Part 2 added
- **Work done:** two documentation updates to `.claude/skills/plc-aoi-upgrade-carry-forward/` (`SKILL.md` and `CHANGELOG.md` only; script and exports untouched), each dispatched, committed and pushed.
  - Commit `f7d54fb`: replaced the "more steps to come" paragraph of the UDT-to-AOI section with steps 3 to 6: swap one rung, never a replacement routine; rung import files use `Use="Context"` for the AOI definition (a `Use="Reference"` file fails with Error 12740-0 when the program lacks the AOI), controller-scope tags, `PID_Auto` = 1; MODVLV_AOI with MODVLV_PIDE_AOI wiring; clean-up is report-only. "Later parts" updated.
  - Commit `0d59481`: new section "Comparing the wrapper routines for one AOI (Part 2)", seven steps: list every routine that calls the AOI, compare one newer-program routine with one older-program routine rung by rung (read-only, one numbered list in groups), Doug decides each difference, compare the remaining routines against the one just finished, flag real gaps, Doug makes every edit and Claude checks a fresh export, record the AOI done only on Doug's word. The section intro sentence "Every step here is read-only" corrected to "Parts 1 and 2 are read-only...". "Later parts" updated (swap-sheet bullet folded into Part 2); description updated. Worked first on CONSPD4_AOI, FLOWVLV_AOI and the start of VARSPD2_AOI for Blue Sky O2 (detail in the Blue Sky work log).
- **What failed / what fixed it:** nothing failed.
- **Decisions:** Doug's: add the steps we just completed to the skill as a new part; the other AOIs follow one at a time.
- **Learned:** nothing new beyond the skill text itself.
- **Open / follow-up:** MODVLV_AOI full routine comparison (optional), VARSPD2_AOI remaining routines, VARSPD_PIDE_AOI; Ignition part still to come. `PLCHelper_Lessons.md`: not decided (Rule 48 question asked at save-everything).
- **Billing note:** not job-specific (tool work).
- **Source:** Assistant session 2026-12-14, dispatched subagent reports.

### 2026-12-13 — no job number — three PLC skills moved here from claude-workflow
- **Work done:** Moved `plc-aoi-reference-creation-and-update`, `plc-code-quality-audit` and `plc-comms-array-review` from `claude-workflow/Skills/` into `.claude/skills/<name>/SKILL.md`, the folder format the Ignition skills already use. Each got a `name` + `description` YAML header; content otherwise unchanged (only edit: the AOI reference skill's first heading line, its old file name, became `# plc-aoi-reference-creation-and-update`). Copies checked with `diff` against the originals before the originals were deleted from claude-workflow. The three paths in `CLAUDE.md` now point to the new location. Finished.
  - Later the same day: corrected the stale "not a local file in this folder" wording in `CLAUDE.md`'s Tasks section after the move; it now says the skill file is the authoritative copy and the section above is a condensed summary. Finished.
  - Later the same day: restructured the AOI reference skill (`plc-aoi-reference-creation-and-update/SKILL.md`) to follow skill-creator rules, using Doug's approved text: the four comment lines and the duplicate "TASK_001 — Casne AOI Reference" heading removed from the top (one title and a pointer line to `CHANGELOG.md` replace them); Step 3 sub-steps reordered 3a/3b/3c; the piped `find | sort` in Step 2 replaced by the Glob tool, pattern `**/*.L5X`; line wrapping joined; all other rules unchanged. 244 lines before, 148 after. The skill's new `CHANGELOG.md` holds the removed text verbatim. Finished.
  - Later the same day: restructured the code quality audit skill (`plc-code-quality-audit/SKILL.md`) to follow skill-creator rules, using Doug's approved text: the Copilot-era header line replaced by a pointer line to `CHANGELOG.md`, title shortened, "Last updated" and separator lines removed, a short why added to the "report only findings" rule. One behavior addition, approved by Doug: findings are now numbered as a ⬜ checklist per claude-workflow's `Skills/checklist.skill.md`. 56 lines before, 44 after. The skill's new `CHANGELOG.md` holds the removed text verbatim. Finished.
  - Later the same day: restructured the comms array review skill (`plc-comms-array-review/SKILL.md`) to follow skill-creator rules, using Doug's approved text: the intro line now points to `CHANGELOG.md`, one "apply these conventions as given" instruction added, item 13's Rule 47 pointer now names `LESSONS_AND_RULES.md`, the closing separator and "Last updated" line removed; all 16 numbered items unchanged and keep their numbers; no behavior change. 38 lines before, 38 after. The skill's new `CHANGELOG.md` holds the removed text verbatim. Finished.
  - Later the same day: restructured the screen orphans skill (`ignition-screen-orphans/SKILL.md`) to follow skill-creator rules, using Doug's approved text: `description` rewritten with more triggers, a pointer line to `CHANGELOG.md` added to the intro, "Never" and "Must" wording softened with the reason kept, one intro sentence added to the Refusals section, spaced em dashes in the verdict bullets changed to " - "; steps, commands and behavior unchanged. 91 lines before, 94 after. The skill's new `CHANGELOG.md` holds the removed text verbatim. Finished.
  - Later the same day: restructured the unused-views skill (`ignition-unused-views-main/SKILL.md`) to follow skill-creator rules, using Doug's approved text: `description` rewritten with more triggers, a pointer line to `CHANGELOG.md` added to the intro, "Never" wording softened, a short reason added to Step 5, spaced em dashes in the verdict bullets changed to " - "; steps, commands and behavior otherwise unchanged. Path correction approved by Doug: Step 2's working folder changed from `BlueSky\AOI_Upgrades\working` to `BlueSky\working` (folder moved 2026-12-10). 58 lines before, 59 after. The skill's new `CHANGELOG.md` holds the removed text verbatim. Finished.
  - Later the same day: restructured the Ignition Designer skill (`ignition-designer-import/SKILL.md`) to follow skill-creator rules, using Doug's approved text: 1,123 lines to a 161-line main file of short rules plus four reference files in `references/` (`tag-history.md`, `perspective-templates-and-dropconfig.md`, `perspective-binding-scope-and-errors.md`, `udt-import-replace-and-overrides.md`) holding the original text verbatim; `description` rewritten; no knowledge change. Stale pointers fixed: `PLCHelper_Tasks.md` TASK_004 Outputs and the TASK_005 instance-import note now point at the skill and its `references/udt-import-replace-and-overrides.md` instead of old `CLAUDE.md` sections; `CLAUDE.md`'s "all four topics" count updated to nine. Details and the old `description` are in the skill's `CHANGELOG.md`. Finished.
  - Later the same day: three more stale pointers to `CLAUDE.md`'s "Ignition tag History — digital vs. analog configuration" section fixed, left over from the Ignition skill restructure (commit 91641f2): `PLCHelper_Tasks.md` TASK_004 "Settings applied by signal type" and TASK_004 "Related but distinct" note, and the History-settings comment in `generate_ignition_udt.py`, now point at the `ignition-designer-import` skill's "Tag history" rules (full text: `references/tag-history.md`). Pointer text only; `py_compile` passes. Finished.
  - Later the same day: two more stale tag-history pointers to `CLAUDE.md` fixed, left over from the Ignition skill restructure (commits 91641f2 and 30b1cc0): the module docstring of `generate_ignition_udt.py` (Historization rule paragraph) and the "Related but distinct" sentence in `PLCHelper_Tasks.md` TASK_004 now name the `ignition-designer-import` skill instead. Pointer text only; `py_compile` passes. Finished.
  - Later the same day: old claude-workflow skill-path pointers updated after claude-workflow's skills moved to `.claude/skills/<name>/SKILL.md`: `.claude/skills/plc-code-quality-audit/SKILL.md` now points at `claude-workflow/.claude/skills/checklist/SKILL.md` instead of `Skills/checklist.skill.md`. Path text only. Dated history (this log, `PLCHelper_Tasks.md` TASK_001 notes, the audit skill's `CHANGELOG.md`) left as written. Finished.
  - Later the same day: TASK_001 pointer to the AOI reference skill updated to its PLCHelper path: the `PLCHelper_Tasks.md` catalog row now names `.claude/skills/plc-aoi-reference-creation-and-update/SKILL.md`. The TASK_001 narrative sentence describing what happened on 2026-08-27 keeps the old path as dated history. Path text only. Finished.
  - Later the same day: TASK_001 catalog row in `PLCHelper_Tasks.md` reworded from "Moved out of PLCHelper into" to "Now a PLCHelper skill at"; one live-location sentence added to the TASK_001 narrative ("Since 2026-12-13 the skill lives at `.claude/skills/plc-aoi-reference-creation-and-update/SKILL.md`."), after the dated-history sentence, which is unchanged. Wording only. Finished.
  - Later the same day: new skill `.claude/skills/plc-aoi-upgrade-carry-forward/` created from the draft Doug approved, Part 1 only (read-only AOI comparison between two full-program L5X exports, source = upgraded, target = old): `SKILL.md`, `CHANGELOG.md`, and `scripts/compare_aois.py` (standard library only, prints markdown to stdout, writes no file). The script fingerprints each AOI definition with volatile values dropped, counts AOI instance tags, groups Identical / Different / One program only, lists possible renames by parameter-name overlap, and ends with a ⬜ upgrade list. Tested on two v38 exports: 22 and 24 AOIs, 17 identical, 4 different, 1 source-only, 3 target-only, matching a Grep check; two runs gave identical output; a non-XML input exits 2 with a clear error. Later parts (wrapper routines, Ignition objects) not built. Finished.
  - Later the same day: `plc-aoi-upgrade-carry-forward` skill extended with what the carry-forward work taught us, documentation only (script and exports untouched): new SKILL.md section "Replacing the AOI definitions in the older program (Part 1b, done by hand by Doug)", the in-place import method proven on CONSPD4_AOI, FLOWVLV_AOI, MODVLV_AOI and VARSPD2_AOI (all imported with no errors); new section "Moving an old UDT-based device onto an AOI (UDT-to-AOI move)", Doug's steps 1 and 2 with a "more steps to come" line; worked example in new file `references/worked-example-o2-mv110.md` (O2_MV110 routine vs MODVLV_AOI / MODVLV_PIDE_AOI, roughly half the routine covered, four behavior differences and one open decision for Doug); "Later parts" updated to match the planner; `CHANGELOG.md` entry added; name and description unchanged. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: move the skills, header only, no other content change; history entries keep the old paths.
- **Learned:** nothing.
- **Open / follow-up:** a full skill-creator upgrade of the three skills' content is a later, separate step.
- **Billing note:** not job-specific; tool work.
- **Source:** PLCHelper and claude-workflow dispatch from the Assistant session, 2026-12-13.

### 2026-11-29 — no job number — TASK_018 built: report unused Perspective views on the main Ignition gateway
- **Work done:** Added a report-only `unused` subcommand to `ignition_view_orphans.py` (one main export in, CSV out; verdicts UNUSED, UNUSED-CHAIN, DYNAMIC-REVIEW, PAGE-ENTRY, IN-USE), reusing TASK_017's reference detection. Updated the quick-help file, added 4 synthetic tests (16 total, all pass), added the skill `.claude/skills/ignition-unused-views-main/SKILL.md` ("Ignition Unused View Identification (Main Gateway)") with cross-references to and from the Edge skill, and added TASK_018 to `PLCHelper_Tasks.md`. Real run on a job's main export (scratchpad only): 149 views, 27 UNUSED, 3 UNUSED-CHAIN, 0 DYNAMIC-REVIEW, 23 PAGE-ENTRY, 96 IN-USE, no broken references; input hash unchanged. Built; awaiting Doug's review.
- **What failed / what fixed it:** one new test first failed because its fixture omitted a view it embedded; the tool correctly reported it as a broken reference. Fixture fixed. One early run of the existing test file reported a transient error that did not repeat (likely OneDrive holding the temp test folder).
- **Decisions:** Agent's: PAGE-ENTRY rows are listed in the CSV (IN-USE rows are not); a page view also embedded by a used view is IN-USE; `view.params`-fed path bindings are resolved through the values passed in, a parent binding that param is treated as unresolved; an unresolved binding reaches a view if it names it or holds a path prefix of it; DYNAMIC-REVIEW counts as used.
- **Learned:** every dynamic view-path binding on the first main export is the Pan Zoom View pattern, so none are unresolved.
- **Open / follow-up:** Doug reviews the list and decides changes on main by hand in Designer; views he deletes on main are removed from Edge with TASK_017 after the next sync.
- **Billing note:** not job-specific; tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2026-11-29.

### 2026-11-29 — no job number — TASK_017 built: find and clean up orphaned Perspective views on an Ignition Edge gateway
- **Work done:** Built `ignition_view_orphans.py` (stdlib Python 3; `propose`, `check`, `rename`, `delete`), its quick-help file, `test_ignition_view_orphans.py` (12 synthetic tests, all pass) and the skill `.claude/skills/ignition-screen-orphans/SKILL.md` ("Ignition Screen Orphan Identification and Deletion"). Added TASK_017 to `PLCHelper_Tasks.md` (catalog row and write-up). Tested on a real job's Edge and main exports in the scratchpad: 170 / 149 views, 21 Edge-only (14 already `zz delete`, 7 not), all 21 PROPOSE, matching the numbers established beforehand; rename and delete output zips differ from the input only by the intended folders; input hashes unchanged. Built; awaiting Doug's review.
- **What failed / what fixed it:** first `rename` run also prefixed views inside an already-`zz delete` folder; fixed to skip any view with a `zz delete` segment. The expected broken reference (a missing view embedded 4 times) was at first not printed because its source is itself a `zz delete` view; broken references are now printed separately for kept and proposed sources.
- **Decisions:** Agent's: `check`/`rename` treat views already marked `zz delete` as not kept; DYNAMIC-REVIEW counts as kept in the fixed point; `rename` checks everything first and writes nothing on any refusal; an existing rename target is refused even with `--force`; `zz delete` matched without regard to case.
- **Learned:** one `zz delete` view exists on main as well as Edge, so it is not an Edge orphan; `delete --main` refuses it until it is removed on main.
- **Open / follow-up:** Doug reviews the list and does the renames/deletes in the Edge Designer; the main-side `zz delete` view is Doug's call.
- **Billing note:** not job-specific; tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2026-11-29.

### 2026-11-24 — no job number — TASK_016 built: delete null-value memory tags from one Ignition folder
- **Work done:** Built `delete_null_memory_tags.py`, an Ignition 8.3 Designer Script Console script (Jython 2.7). It walks one named tag folder and its sub-folders and lists every atomic memory tag whose value is null; `MODE = "DELETE"` deletes exactly that list and prints each failure. Default `DRY_RUN`. Added TASK_016 to `PLCHelper_Tasks.md` (catalog row and write-up). Logic checked outside Ignition with a mock `system` object (selection, skips, refusals, delete-result handling). Built; awaiting Doug's first dry run.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's requirements: DRY_RUN default, single MODE switch, empty FOLDER refused, folders and UDT instances/definitions never touched, 0/False/empty string kept. Agent's: browse one level at a time and enter folders only (a recursive browse would reach UDT members); `getConfiguration` not used because it omits default properties and memory is the default value source.
- **Learned:** see TASK_016, "API behaviour relied on" and "Open Questions / Notes".
- **Open / follow-up:** TASK_016 Open Questions (null-value quality, delete permission) settled by Doug's first runs.
- **Billing note:** not job-specific; tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2026-11-24.

### 2026-11-16 — no job number — TASK_015 recorded (scheduled daily CSV export of Edge tag history); new local-only area
- **Work done:** Added TASK_015 to `PLCHelper_Tasks.md` (status Idea, catalog row added): purpose, CSV and `last_run.txt` formats, design decisions, the build method and lessons from a temporary Ignition Edge history export that Doug built, ran and removed, so it can be rebuilt on another job. Created a git-ignored `Local_Only\` folder (new `.gitignore` line) and put full copies of the job-specific files in `Local_Only\Edge_History_Export\`. No pushed reference script: the live script holds tag names. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: job-specific files stay local-only in PLCHelper; only the generic method is pushed.
- **Learned:** see TASK_015, Lessons.
- **Open / follow-up:** a generic, tag-free reference copy of the script could be made if Doug wants one.
- **Billing note:** not job-specific; tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2026-11-16.

### 2026-11-16 — no job number — TASK_006 orphan audit built; MODVLV_AOI / MODVLV_PIDE_AOI added to the tag generator
- **Work done:** Built `audit_ignition_orphan_tags.py` (TASK_006) with its quick-help file. It reads an Ignition tag export and a fresh L5X and writes a CSV of every Ignition tag with no matching PLC tag (ORPHAN) or needing a decision (REVIEW). Tag level only; read only. Tested on a real job export and on a synthetic export covering every branch. Added `MODVLV_AOI` and `MODVLV_PIDE_AOI` to `generate_ignition_tags.py`'s `AOI_PARAMETERS` (DeviceName + Description, unverified); every existing entry unchanged. `PLCHelper_Tasks.md` TASK_005 and TASK_006 updated. Built; awaiting Doug's review.
- **What failed / what fixed it:** nothing.
- **Decisions:** Dispatch plan approved by Doug. "Match" defined at tag level; UDT-name to PLC-type pairs are explicit `--map` input, never inferred; members are not compared (Hard scope boundary).
- **Learned:** `MODVLV_AOI` shares only 5 names with the old native `MODVLV` Ignition UDT, so it needs its own UDT. `InOut` AOI parameters have `ExternalAccess="None"` and hold no instance data, so a TASK_004 member for one cannot read anything.
- **Open / follow-up:** TASK_004 UDT definitions for `MODVLV_AOI` / `MODVLV_PIDE_AOI` wait on a reference UDT definition export from Doug; their top-level parameters and UDT names are pending his answer.
- **Billing note:** not job-specific; tool work.
- **Source:** PLCHelper dispatch from the Assistant session, 2026-11-16.
- **Added later the same day (2026-11-16):** Added `--exclude-instance TAG_NAME` (repeatable) to `generate_ignition_tags.py` so test instances can be left out; an exclusion that matches nothing is warned. Tested on the real export (three test instances excluded). Doug confirmed the new UDT names equal the PLC names. TASK_004 generation for the two new AOIs is still blocked: the reference supplied was a parameters-only UDT definition with no member, and TASK_004 needs at least one real member to learn the OPC server, item-path template and member shape (documented in TASK_004, "Reference JSON preparation convention").
- **Added later the same day (2026-11-16), MODVLV_AOI UDT built:** Generated the `MODVLV_AOI` UDT definition with `generate_ignition_udt.py --alarms` (37 members, one per parameter; 3 alarms; history on 15) using a fresh `LEVELIN3_AOI` definition export as the reference. Two hand adjustments were made to the output, not to the script, at Doug's direction to copy the reference: analog history `sampleMode` set to `TagGroup` (the script writes `OnChange`; the live reference's analog members all use `TagGroup`), and the `EngUnit` top-level parameter removed (DeviceName + Description only). **Open:** the script's `HISTORY_ANALOG` `sampleMode` (`OnChange`) no longer matches the live analog history convention (`TagGroup`); change it only on Doug's say-so.
- **Added later the same day (2026-11-16), MODVLV_PIDE_AOI UDT built:** Same method and same two output adjustments as MODVLV_AOI (10 members, one per parameter; no alarm members; history on 3 analog members). The two InOut parameters of UDT/AOI type (PID_ENHANCED, MODVLV_AOI) have no Ignition type mapping, so the script emitted them as `String` placeholders with a warning; kept, as Doug deletes them in Designer. No script change.

### 2026-11-10 — no job number — Testability item 5 (scan order) rewritten in CLAUDE.md
- **Work done:** Rewrote item 5 of "Designing for testability" in `CLAUDE.md`. It no longer gives a fixed position (test routine first, simulator last). PLCHelper now works out where in the scan the test routine must run for the test to succeed, and the test procedure includes placing the JSR to it at that spot. Added dated "superseded" pointers to item 5 at the three places in `Testability_Research_2026_1108.md` that state the old placement (the research text itself is left as written). Finished.
- **Work done (added later the same day):** Doug asked that test tags be named so the ones he needs to read sort to the top of the ZZ list when the tag monitor is filtered and sorted alphabetically. Rule added as new item 10 of "Designing for testability" in `CLAUDE.md` (two-digit number after the test prefix on result tags, none on working tags; new tests only, existing test routines are not renamed). One dated pointer to item 10 added in `Testability_Research_2026_1108.md` where it lists example test tag names. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's, 2026-11-10: resolve the conflict between the old item 5 and the 2026-11-09 placement lesson in `PLCHelper_Lessons.md` by having the agent work out the placement per test. The old item's closing sentence "Never let two routines write the same tag" was not carried into the new text, because an override test writes tags another routine also writes; reported to Doug.
- **Learned:** nothing.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-11-10, Doug's decision.
- **Added later the same day (2026-11-10):** Doug decided to keep the "same tag" rule. It is back as the last sentence of item 5 in `CLAUDE.md`, with one exception: "Never let two routines write the same tag, except an override test routine, which writes only the tags it overrides." Nothing else in item 5 changed. `Testability_Research_2026_1108.md` checked and left as is; its "do not let two routines write the same tag" line agrees with the rule, and its superseded notes cover placement only. Finished.
- **Added later the same day (2026-11-10), CHECK-comment bullet replaced:** Doug decided guesses go in the report, not in rung comments. In `CLAUDE.md`, "Translating an existing routine for another device", the bullet "Put a CHECK comment on every rung that contains a guess" is replaced by one saying to name the affected rung in the report table and never put a CHECK comment or guess or assumption wording in a rung comment or description, pointing to "Rung comments and descriptions". This closes the open follow-up in the 2026-11-08 entry. The `[CHECK: ...]` rule for tag-description CSVs is unchanged; Doug has not decided about it. Finished.
- **Added later the same day (2026-11-10), tag names in rung comments:** Doug asked that rung comments not name tags, timers, presets or other elements the reader can see in the rung; the comment states the meaning or value only. Rule added as a new bullet in "Rung comments and descriptions" in `CLAUDE.md`. No other tracked document restates the rule or has a comment template that names tags, so nothing else changed. Existing routines are not changed. Finished.

### 2026-11-08 — no job number — Four test-routine lessons added to PLCHelper_Lessons.md
- **Work done:** Added four lessons to the local-only `PLCHelper_Lessons.md` from the Blue Sky B5 state machine test: writes to tags another program rewrites every scan, simulation must include every program and task touching the tags, input points on modules that cannot be inhibited, and test setup that must be undone. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug approved adding the four lessons.
- **Learned:** see the lessons file.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-11-08, Doug's decision.

### 2026-11-08 — no job number — "Designing for testability" rules added to CLAUDE.md
- **Work done:** Added a "Designing for testability (Doug, 2026-11-08)" section to `CLAUDE.md` after the "Test-routine pass bits" paragraph: 8 short rules from the 8 proposed practices in `Testability_Research_2026_1108.md` (timer presets from one config array with a test scale, simulators with speed/instant/fail bits, one ZZ_TestMode bit, writes to mapped tags not forces, test routine first and simulator last, one state transition per scan with a plain state tag, test hooks planned before a state machine, TestActive alarm and pre-release search for ZZ_ and Tmr_Scale). The pass-bit array rule is referenced, not duplicated. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: the rules are things PLCHelper does when it builds new code, and never change existing tag definitions or add tags to a project without his say-so.
- **Learned:** nothing.
- **Open / follow-up:** the research file's question about which Rockwell sources to log in `TRUSTED_SOURCES.md` is still open with Doug.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-11-08, Doug's decision.

### 2026-11-08 — no job number — Test-routine pass-bit array practice added to CLAUDE.md
- **Work done:** Added a short "Test-routine pass bits" paragraph to `CLAUDE.md` after the AOI conventions pointer: every test routine keeps its pass bits in one ZZ-prefixed BOOL array of 100 (or the next size that fits), index = step number, and other repeated test values also go in ZZ arrays, so cleanup deletes one tag. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's, given while the Blue Sky `B5_StateMachineTest` was being built (first built with one tag per step, changed to the array). The matching line in the claude-workflow AOI skill is dispatched separately.
- **Learned:** nothing.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-11-08, Doug's decision.

### 2026-11-08 — no job number — Rung comment and routine description rule added to CLAUDE.md
- **Work done:** Added a "Rung comments and descriptions (Doug, 2026-11-08)" subsection to `CLAUDE.md` under "Editing L5X files", after "Rung structure — follow Rockwell's rules": rung comments say what and why, briefly; no JSR reminders, scan-order or one-scan delay remarks, checkout or assumption notes, or remote I/O power-loss freeze notes; routine descriptions left blank; judgment calls and assumptions go in the report to Doug. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: such comment text is "AI slop" that wastes the programmer's time and he has to delete it by hand.
- **Learned:** nothing.
- **Open / follow-up:** the existing "Translating an existing routine for another device" lesson in `CLAUDE.md` still says to put a CHECK comment on every rung that contains a guess, which conflicts with the new rule; left unchanged for Doug to decide.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-11-08, Doug's decision.

### 2026-11-08 — no job number — Pointer to AOI skill's build and upgrade practices added to CLAUDE.md
- **Work done:** Added one pointer paragraph at the end of `CLAUDE.md`'s "AOI conventions (Doug's standing rules, 2026-10-29)" section, pointing to the "AOI build and upgrade practices" section of `claude-workflow\Skills\plc-aoi-reference-creation-and-update.skill.md` (revision-note and test-routine rules). Pointer only; rules 1 to 6 unchanged. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: PLCHelper's AOI conventions point to the skill's new practices rather than restating them (Lesson 9).
- **Learned:** nothing.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-11-08, Doug's decision.

### 2026-11-01 — no job number — Two lessons added to PLCHelper_Lessons.md
- **Work done:** At Doug's request, added two entries to the local-only `PLCHelper_Lessons.md` per Rule 48: "Two-PLC blower comms map (BL2 between the BOP PLC and the O2 PLC)" and "Mixed-polarity DMT status bits". Add-only; nothing existing changed. Finished. This log entry left uncommitted.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: lessons copied as written, no scrubbing (file is git-ignored).
- **Learned:** nothing.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-11-01 (PLCHelper subagent).

### 2026-11-01 — no job number — Local-only PLCHelper_Lessons.md created and git-ignored
- **Work done:** Created `PLCHelper_Lessons.md` (header only, no entries) as the place for lessons copied from job work (Rule 48). Added an ignore entry for it to `.gitignore` and confirmed git treats it as ignored. Added a short section to `CLAUDE.md` saying lessons are appended there, the file is local only and never added or pushed, and no client-neutral scrubbing is needed for it. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: job-work lessons stay off GitHub (OneDrive backup only) and need no scrubbing.
- **Learned:** nothing.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-11-01 (PLCHelper subagent).

### 2026-10-30 — no job number — Modulating valve AOI and simulator copied into AOI_Library
- **Work done:** Copied the verified modulating valve AOI (`MODVLV_AOI.L5X`, revision 1.0) and its simulator (`MODVLV_SIM.L5X`, revision 1.0) into `AOI_Library`, taken from the `_v3` files (Doug imported the AOI into Studio 5000 and all 9 tests passed; v3 has the final shortened descriptions). Byte-for-byte identical to the sources (cmp, one per file); not edited. Added two rows to `AOI_Library/README.md`. No older copy existed to replace. Finished. Left uncommitted.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: customer and site information is public, so it is NOT stripped from these two files (unlike `VARSPD2_AOI.L5X`); the README intro still says library files are client-neutral, so these two are noted as exceptions in their rows.
- **Learned:** nothing.
- **Open / follow-up:** run the PII scan (Rule 36) before any push; commit/push not done.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-10-30 (PLCHelper subagent).
- **Correction (2026-10-30, later the same day):** the files were committed and pushed as d15343e. The PII scan was skipped for them by Doug's decision (public customer information). The "Left uncommitted" and "run the PII scan" lines above are superseded.

### 2026-10-30 — no job number — AOI convention 6 added (short descriptions); applied to the modulating valve AOI
- **Work done:** Added item 6 to the "AOI conventions" section in `CLAUDE.md`: descriptions on parameters, tags and sub-elements are a short label plus an "n = meaning" legend, about 60 characters and at most 80, no sentences or signal names; detail goes in the Help text. Applied it to the modulating valve AOI on top of the user's re-export (kept his shortened descriptions, shortened one other long description, no logic change) and saved as a new `_v3` file; the simulator copy is unchanged. Finished in the file; not yet retested.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: descriptions display above the instruction in the ladder and wrap, so keep them short. Length limit derived from his own edited descriptions.
- **Learned:** compare the user's re-export against the last version before editing; his edits are the source of truth.
- **Open / follow-up:** user to import and check.
- **Billing note:** job time is charged in the job's own log.
- **Source:** Assistant session 2026-10-30 (PLCHelper subagent).

### 2026-10-30 — no job number — AOI conventions 4 and 5 added (config Visible/not Required; Help file rule)
- **Work done:** Added two numbered items to the "AOI conventions" section in `CLAUDE.md`: (4) every `config_` parameter is Visible and not Required, set once by hand in the instance data rather than wired in the call; (5) any change to a config value or any new config value requires a matching update to the AOI's Help text in the same change, and the report must say which Help text was updated or why none was needed. Finished. Documentation only; no script changed.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's. Existing conventions 1-3 stay as they are (not applied retroactively to existing lists).
- **Learned:** nothing beyond the rules themselves.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-10-30 (PLCHelper subagent).

### 2026-10-30 — no job number — Modulating valve AOI: limit-fail alarms corrected for limit-switch type
- **Work done:** On top of the user's re-exported AOI, changed the limit-switch (type 1) fail-to-open / fail-to-close alarms so each arms only when that limit is the commanded end state (command at 100 for open, at 0 for closed); a command strictly between 0 and 100 arms neither and clears the timers. Analog type and ON/OFF behavior unchanged. Updated the AOI's Help text and revision note in the same change (convention 5). Saved as a new `_v2` file; AOI name unchanged so it imports over the existing one. Finished in the file; not yet tested in Studio 5000.
- **What failed / what fixed it:** the first limit-switch version armed the open alarm whenever AutoCall was on and the open limit was off, so a valve commanded to 50% falsely alarmed. Fix: base the arm condition on the command, not on AutoCall alone.
- **Decisions:** Used the clamped command (Position_CMD_hwao) rather than Position_SP directly, so SP above 100 or below 0 counts as fully open / closed.
- **Learned:** when a limit-switch alarm is added, ask which end state each limit represents; an intermediate command has no expected limit.
- **Open / follow-up:** user to retest in Studio 5000 (job detail is in that job's own log).
- **Billing note:** job time is charged in the job's own log.
- **Source:** Assistant session 2026-10-30 (PLCHelper subagent).

### 2026-10-29 — no job number — AOI lesson added: old-type tag on AOI type change
- **Work done:** Added a fourth bullet to the "AOI lessons (added 2026-10-29)" sub-list in `CLAUDE.md`: when an instance changes from one AOI type to another, check first for an existing tag of the same name with the old AOI type; Studio 5000 accepts the name, then reports a type mismatch on verify without saying the tag already exists. Fix: if the old tag is unused, delete it and create a new tag of the correct AOI type. Finished. Documentation only; no script changed.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: save the lesson to PLCHelper at the end-of-day save-everything.
- **Learned:** nothing beyond the lesson itself.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-10-29 (PLCHelper subagent).

### 2026-10-29 — no job number — AOI_Library created with VARSPD2_AOI 2.2
- **Work done:** Created the `AOI_Library` folder with its first AOI, `VARSPD2_AOI.L5X` (revision 2.2), a client-neutral copy of a working export: controller context name set to "Controller", CreatedBy/EditedBy set to "AOI Library", a vendor name in the RevisionNote and one parameter description replaced with "an external system", EditedDate/TargetLastEdited set to the copy time. Parameters, local tags and rungs unchanged. Added `AOI_Library/README.md`. Finished.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: keep a latest-version-only AOI library in PLCHelper (git keeps the history).
- **Learned:** nothing beyond this.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-10-29 (PLCHelper subagent).

### 2026-10-29 — no job number — Three AOI lessons added
- **Work done:** Added an "AOI lessons (added 2026-10-29)" sub-list at the end of the "AOI conventions" section of `CLAUDE.md`: making a parameter Required forces every existing call to be edited (only Required parameters appear in a call's ladder text); latch SCADA command bits inside the AOI, ahead of its unlatch rung, when the AOI unlatches them every scan; update EditedDate (and TargetLastEdited) on a hand-edited AOI L5X or an import will not overwrite the existing AOI. Finished. Documentation only; no script changed.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: copy the day's client-neutral lessons to PLCHelper.
- **Learned:** nothing beyond the lessons themselves.
- **Open / follow-up:** nothing.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-10-29 (PLCHelper subagent).

### 2026-10-29 — no job number — Three AOI conventions recorded as standing rules
- **Work done:** Added an "AOI conventions (Doug's standing rules, 2026-10-29)" section to `CLAUDE.md`, after "Naming conventions": parameters and local tags each kept in alphabetical order (with a caution to keep the Required parameters' existing order so existing call argument order is not broken); every local tag name starts with `_` and no parameter does; descriptions of `s`-suffix parameters begin with "PLC - to - SCADA" (scdi/scai) or "SCADA - to - PLC" (scdo/scao). A one-line pointer to this section was added in a client project's own CLAUDE.md (outside this repo). Finished. Documentation only; no script changed.
- **What failed / what fixed it:** nothing.
- **Decisions:** Doug's: write the rules once in PLCHelper and point to them from the project folder (Rule 9).
- **Learned:** nothing.
- **Open / follow-up:** nothing; applying the conventions to an existing AOI is a separate step.
- **Billing note:** not job-specific; tool work.
- **Source:** Assistant session 2026-10-29 (PLCHelper subagent).

### 2026-10-28 — no job number — Four rung-import and tag-description lessons added
- **Work done:** Added four client-neutral lessons from the day's PLC work to `CLAUDE.md` under "Editing L5X files": check every referenced tag against a fresh live-project export before building a rung export (added to the rung-structure working steps); translating an existing routine for another device; the Logix Designer 38.01 freeze on online multi-rung edits (Rockwell technote BF33049, corrected in 36.06/37.05/38.02); building a tag-description CSV from a communications list. Documentation only; no script changed.
- **What failed / what fixed it:** nothing failed in PLCHelper itself; the lessons come from the day's job work (detail stays in that job's own log).
- **Decisions:** Doug approved copying these four lessons into PLCHelper, written with no client, site, project or tag names.
- **Learned:** on Logix Designer 38.01, multi-rung imports are best done offline.
- **Open / follow-up:** nothing.
- **Billing note:** internal, no job number.
- **Source:** Assistant session 2026-10-28 (PLCHelper subagent).

### 2026-10-28 — no job number — Rung-structure lesson corrected to Rockwell-only
- **Work done:** Rewrote the "Rung structure" lesson in `CLAUDE.md` so it holds only what Rockwell's documents say (last instruction on a rung must be an output; input vs output definitions; compare = input, math/move = output; NOP behaves like an output), plus two working steps: finish a rung that has nothing to act on yet with NOP last, never NOP first; check the last instruction of every rung before finishing any rung edit or export. Documentation only; no script changed.
- **What failed / what fixed it:** the earlier entry below labeled NOP-last as "Doug's convention" and added an "every branch that carries an output" rule. Both removed.
- **Decisions:** Doug decided that where his wording differs from Rockwell, Rockwell is right. Rockwell has no rule that every branch ends in an output; parallel input branches are normal.
- **Learned:** NOP-last follows from Rockwell's rule that a rung must end in an output, so it is not a separate convention.
- **Open / follow-up:** nothing.
- **Billing note:** internal, no job number.
- **Source:** Assistant session 2026-10-28 (PLCHelper subagent).

### 2026-10-28 — no job number — Rung-structure lesson (NOP placement, rung endings)
- **Work done:** A rung export put NOP first on the rung. Researched Rockwell's own rung rules and added a lesson to `CLAUDE.md` under "Editing L5X files": check the ending of every rung and branch when writing rung text; NOP goes last per Doug's convention. Documentation only; no script changed.
- **What failed / what fixed it:** the current 1756-RM003 PDF was too large to fetch; the 2007 edition (1756-RM003I-EN-P) was used for instruction details.
- **Decisions:** Rockwell's rules and Doug's stricter convention are written separately, labeled.
- **Learned:** 1756-PM008J says the last instruction on a rung must be an output, and defines outputs to include copying data and calculating a value. 1756-RM003I says NOP can go anywhere on a rung — Doug's "NOP last" is a convention, not a Rockwell rule.
- **Open / follow-up:** NOP's formal input/output label not confirmed in text; whether Studio 5000 verify rejects a branch ending in an input not found in the manuals.
- **Billing note:** internal, no job number.
- **Source:** Assistant session 2026-10-28 (PLCHelper subagent).

### 2026-10-23 — no job number — New script to match PLC tags to an Ignition tag export
- **Work done:** Added `match_plc_tags_to_ignition_json.py` and `test_match_plc_tags.py`. The script takes a list of PLC tag names (xlsx or csv), strips a prefix, matches each name to an atomic tag in an Ignition tag JSON export, and writes a tag-map CSV in the columns `csv_to_ignition_opc_tags.py` reads, plus a review report. It supports skip names and excluded folders, never guesses (not found, duplicate and type mismatch are reported), and never overwrites an input. 13 tests with made-up fixtures pass, and the 12 existing TASK_014 tests still pass. Used once on a real job (details in that job's own work log) to bind 26 tags. Committed and pushed as `f03de1c`.
- **What failed / what fixed it:** nothing.
- **Decisions:** the match key and the folder exclusion are command-line inputs with no defaults, so nothing job-specific is hard-coded. Binding stays in the existing `csv_to_ignition_opc_tags.py`; the new script only builds the reviewed map.
- **Learned:** the binding script needs a template tag; one was built from an existing bound tag with the device name and path changed, which worked.
- **Open / follow-up:** nothing.
- **Billing note:** internal tooling, no job number.
- **Source:** Assistant session 2026-10-23 (PLCHelper subagent).

### 2026-10-21 — no job number — PLC comms array review skill added
- **Work done:** At Doug's direction, from a day of reviewing vendor data lists, a new skill `claude-workflow/Skills/plc-comms-array-review.skill.md` was added (15 working conventions for reviewing data arrays passed between PLCs), with a pointer line in `claude-workflow/AGENTS.md`'s PLCHelper entry and a one-line pointer in this folder's `CLAUDE.md` under "Tasks". Finished. Documentation only; no script changed.
- **What failed / what fixed it:** nothing
- **Decisions:** The content was drafted by Claude and corrected by Doug: word 0 is "often" used for control bits; BOOL arrays are "possibly not possible"; the client file default changes if the client's needs change; the instance versus input tag naming convention was explained by Doug. The content lives only in the skill file (Lesson 9); CLAUDE.md only points to it.
- **Learned:** nothing else.
- **Open / follow-up:** nothing
- **Billing note:** Internal, no job number.
- **Source:** Assistant session 2026-10-21 (PLCHelper subagent).

### 2026-10-19 — no job number — TASK_014: vendor comms-list PDF → tag-map CSV → Ignition OPC import JSON
- **Work done:** Built `pdf_comms_list_to_csv.py` (vendor "data communication list" PDFs → one reviewable tag-map CSV + issues report) and `csv_to_ignition_opc_tags.py` (reviewed CSV + existing tag export + one hand-bound sample tag → new import JSON binding each listed tag as a plain OPC atomic tag + build report), companion help files, `test_task014.py` (12 synthetic tests, all pass), and the TASK_014 catalog entry. Ran both on a client job's two lists and export: all comms sections parsed, none stopped; every tag the CSV could place was bound, with no data-type conflicts. Finished as tooling; the Ignition import itself is not yet validated (trial import pending with Doug).
- **What failed / what fixed it:** pdfplumber's table cells were unusable as rows on several pages (whole columns merged into one cell, matched only by order), so rows are rebuilt from word positions instead and the table cells are kept only as an order cross-check. First description-column detection took the most common word position and split multi-word tag names wrongly; fixed by taking the position after the widest gap in each row. A first units rule took a short remark as units; tightened to no digits / no "=", with the raw text kept in its own column.
- **Decisions:** Doug (approved plan): two scripts with a CSV between them; device name is a required argument per PDF, never guessed; counts must match per section or the section is stopped; exact-name Ignition matching only, near-misses flagged, not fixed. Coordinator (same day): build script 2 on Doug's real one-tag sample instead of a synthetic one; keep each base tag's name/folder/tooltip/engUnit, change only the binding properties; report base-vs-CSV data-type disagreements instead of choosing. Agent: a point is a row holding a type word followed by an address; direction left blank where the page header and the address array name disagree.
- **Learned:** Ignition's single-tag export of a dragged OPC tag carries only non-default properties (dataType, name, opcItemPath, opcServer, tagType, valueSource), so default deadband/scale/limit settings never need writing. Vendor lists can repeat an address, mix data types in one array, and reuse a bit-word element as a float; the scripts flag these for the vendor rather than choosing.
- **Open / follow-up:** Trial import in Ignition (TASK_014 Open Question 1); whether memory-tag `value` keys matter on an OPC tag (Open Question 2). Client-specific findings belong in that job's own work log (not written by this agent; reported to the Assistant session).
- **Billing note:** Built for a client job; the tool itself is internal.
- **Source:** Assistant session 2026-10-19 (PLCHelper subagent). Client detail removed for this git-tracked log.

### 2026-10-14 — no job number — Analog scaling, "RAW" and `_RS` convention recorded
- **Work done:** Added a new section "Analog scaling, "RAW" and `_RS` (Doug, 2026-10-14)" to `PLCHelper_Tasks.md` under TASK_013, directly after the existing `_RS` notes, and updated that file's Last-updated footer. Added a one-line pointer to it in CLAUDE.md's IO-list tag translation section, next to the Device Index pointer. Finished.
- **What failed / what fixed it:** nothing
- **Decisions:** Doug: the panel designer's IO lists end analog input descriptions with "RAW" and tag names with `_RS`, which is right for unscaled inputs scaled in the program. On module-scaled analog inputs (a channel setting maps 4-20 mA to engineering units) the PLC value is not raw, so Doug leaves `_RS`, "RAW" and obvious words like "transmitter" off what he writes. PLCHelper treats those differences as intentional (no flagging, no "fixing", no suggesting the IO list be corrected) and still transcribes verbatim when extracting. Placed in TASK_013 because the existing `_RS` and verbatim-transcription notes already live there; the new text agrees with them.
- **Learned:** The `_RS` suffix and "RAW" mark an unscaled analog input; they do not fit inputs the module scales itself.
- **Open / follow-up:** Future idea, not built: per-hardware knowledge of old-style vs. new-style analog inputs (recorded in the TASK_013 section).
- **Billing note:** Internal, no job number.
- **Source:** Assistant session 2026-10-14 (PLCHelper subagent), Doug's approved wording.

### 2026-10-05 — no job number — Ignition data storage tips added
- **Work done:** Added `Ignition_Data_Storage_Tips.md` to the repo root: general, de-identified lessons from a client investigation of a wrong stored value in Ignition daily/monthly data storage (current vs "Last" transactions, mixed PLC and gateway clocks, server/PLC time zone offset, duplicate tag folders, a day-1 month test in a tag event script, site-to-site setting differences, a stored zero after a rollover, and how to compare two sites). Each lesson is marked CONFIRMED or INFERENCE/THEORY. Finished.
- **What failed / what fixed it:** nothing
- **Decisions:** Doug: keep the tips in the job's own log during the investigation, then copy them here de-identified so they can be reused on other jobs. Placed in the repo root as a standalone file; no existing file covers Ignition transaction groups.
- **Learned:** nothing beyond the tips file.
- **Open / follow-up:** nothing
- **Billing note:** Internal, no job number (job-specific detail is in that job's own work log).
- **Source:** Assistant session 2026-10-05 (PLCHelper subagent). Client detail removed for this git-tracked log.
- **Later 2026-10-05 (Ignition 8.3.8 version note added) — work done:** Added a short "Ignition version in use (2026-10-05)" section at the top of `.claude/skills/ignition-designer-import/SKILL.md`: on a recent job both the Edge gateway (Ignition Edge 8.3.8, build b2026071409) and the standard gateway run 8.3.8, confirmed from the Designer's About box; the Edge gateway's activated module list; its history provider shown as "Edge Historian" in the Tag Editor; and a pointer that anything marked 8.1 only should be read with 8.3.8 in mind. Existing notes were not rewritten or re-verified. Finished.
- **Later 2026-10-05 (Ignition version note) — what failed / what fixed it:** nothing
- **Later 2026-10-05 (Ignition version note) — decisions:** Placed in the skill rather than CLAUDE.md or a new file, because the skill holds PLCHelper's Ignition notes and their 8.1/8.3 version statements, including the Core Historian note the open question bears on.
- **Later 2026-10-05 (Ignition version note) — learned:** A Historian Core 1.3.8 module is listed as activated on an Ignition Edge 8.3.8 gateway, which does not match earlier research notes (Core Historian as a full-gateway feature; Edge on the legacy internal historian).
- **Later 2026-10-05 (Ignition version note) — open / follow-up:** What Historian Core on Edge means for the Edge history provider is unresolved; recorded as an open question in the skill's version section.
- **Later 2026-10-05 (Ignition version note) — billing note:** Internal, no job number (job-specific detail is in that job's own work log).
- **Source (later bullet):** Assistant session 2026-10-05 (PLCHelper subagent), from the Designer's About box. Client detail removed for this git-tracked log.

### 2026-10-03 — no job number — Casne Programming Standards converted from Word to Markdown
- **Work done:** As part of re-checking every older `.docx` under the new intake rule, `Casne Programming Standards for PLC.docx` (Casne's own PLC programming standard, the source of the UDT naming convention in CLAUDE.md) was converted to `Casne Programming Standards for PLC.md` with `docx_to_md.py` (118 paragraphs, 13 document properties, no images, tables or hidden links; all checks matched) and the Word file was removed. The scan was CLEAN on a copy outside the repo (the scanner skips git-ignored files). A line was added to `.gitignore` so the `.md` stays out of the GitHub-pushed repo, as the `.docx` always was.
- **What failed / what fixed it:** The scanner skipped the converted file because the staging folder and the repo's `.gitignore` both exclude it, so it could not give a CLEAN result there; it was scanned from a neutral folder instead.
- **Also found and fixed:** the Rule 36 scan of this repo (the first full scan since the scanner learned to read Excel's list of commenters) flagged `BOP PLC_IO List  v0.5.xlsx`: an email-type user ID in `xl/persons/person.xml`. The file was committed on 2026-09-02, before the scanner read that part. The repo on GitHub is private. Doug: clean the file, but do not clean it out of the repo's history. The sanitizer redacted the one value (only that part was rewritten, everything else byte-identical, openpyxl re-opens the file), the re-scan was CLEAN, and the cleaned file was committed. The earlier version is still in the repo's history by Doug's decision.
- **Decisions:** Doug (2026-10-03): convert and replace. CLAUDE.md still names the source as the `.docx`; the file is now the `.md`. Doug: the repo is private and the history is not to be cleaned.
- **Learned:** nothing beyond the above.
- **Open / follow-up:** nothing
- **Billing note:** Internal, no job number.
- **Source:** Assistant session 2026-10-03.

### 2026-09-30 — no job number — Firmware note reordered; three notes added to CLAUDE.md
- **Work done:** Edited CLAUDE.md (finished, same day). (1) "Firmware as a network-communication troubleshooting step": rewrote the tooling step to the order that works on Compact 5000 I/O: in Logix Designer inhibit each I/O module (Module Properties > Connection > Inhibit), go offline, flash the modules first, flash the controller last, then uninhibit the modules. Added the reason and the output-module warning, and kept the old controller-first text under a dated "Corrected 2026-09-30" note. (2) Added a short note that RSLinx Classic and FactoryTalk Linx are both in use across Rockwell projects, and to ask or check which one a project uses before giving browse/driver instructions. (3) Added to the IO-list tag translation section: Studio 5000 tag names cannot contain "-", so a readability dash in an IO list or Device Index becomes "_" in the PLC tag, and a "." means a sub-element. (4) Device Index column conventions were already documented in PLCHelper_Tasks.md TASK_013, so CLAUDE.md got a one-line pointer there instead of a copy.
- **What failed / what fixed it:** The old firmware note gave the controller-first order. That is what made ControlFLASH Plus refuse the update with "target device is not in the proper mode" on 2026-09-22: a Compact 5000 I/O module rejects a firmware update while its owner controller holds an open connection to it, and Program mode keeps that connection open. Fixed by inhibiting the modules first.
- **Decisions:** Doug (2026-09-30): change the firmware note to the inhibit-first order, modules before controller; add the RSLinx Classic vs. FactoryTalk Linx note, generic (which client uses which belongs in that client's own CLAUDE.md); add the dash rule to the tag-translation section; document the Device Index conventions (first column `PLC`; Notes left blank for Doug and not copied from the panel designer's file; Tagname in dash form for reading, real PLC tag uses underscores; Rack 0 for the local rack; Type carries the IO list's literal labels such as `HART - P` / `HART - S`), pointing to an existing home if there is one.
- **Learned:** Inhibiting an output module drives its outputs to their configured Program-mode state, so check the physical effect before inhibiting.
- **Open / follow-up:** nothing
- **Billing note:** Internal, no job number.
- **Source:** Assistant session 2026-09-30.
- Correction (2026-09-30): the RSLinx vs. Linx note described above was NOT added to CLAUDE.md — the edit was blocked by the permission classifier and is still to be done (Doug approved it). The firmware-note reorder, the dash rule and the Device Index pointer were made as described.
- Resolution (2026-09-30), from Doug: the plc-helper GitHub repo is private. The two client-named spreadsheets tracked since 2026-08-27 stay as they are. The pre-push PII scan flagged an email address in one of them (not new in this push); Doug reviewed it and chose to leave it, so the two local commits were pushed.
- Update (2026-09-30): the RSLinx vs. Linx note was added to CLAUDE.md after all, in the retry later that day.

### 2026-09-24 — no job number — TASK_013: extracting equipment IO points into a job's Device/Tags index
- **Work done:** Created TASK_013 in `PLCHelper_Tasks.md`: extract a named piece of equipment's IO points from the job's IO list into that job's Device/Tags index. First run was one equipment (6 points); then bulk mode was added and run for whole sheets (three sheets in all, about 140 rows). Rules recorded in the task: verbatim transcription of names and descriptions as the IO list's author typed them; match existing rows on prefix + loop + letter + suffix, not on Tagname; dry run first and check counts; report differences with existing rows but never change them; the `PLC` value and the rack are confirmed with Doug for each sheet, never taken from the sheet name or the previous sheet; tags with no separator are split from the Equipment ID only if it joins back exactly, otherwise held back and flagged. Commits: bf3a4e5, a0aff3b, 0919bee, f65aa68, 8641ebf, 9011e3b (PII scan CAUTION each time for two `.gitignore` files, reviewed and cleared).
- **What failed / what fixed it:** The first bulk pass on a second sheet used the wrong `PLC` value, which showed up as many points at the same slot and channel as another sheet. Fixed the same day, and the task now says to compare slot and channel against sheets already extracted and to confirm the value. One push failed with a GitHub server error and succeeded on retry.
- **Decisions:** Doug: copy rows verbatim; he removes things like an `_RS` suffix himself when he types the tag into the PLC. Doug: IO extraction is not to be scripted, because people name things on the fly at the panel. Doug: when he says to use PLCHelper, use PLCHelper, so learnings are kept in its catalog.
- **Learned:** Different people name the same thing differently during development; flag it and fix it without ceremony. `PLC` and rack are per-sheet facts.
- **Open / follow-up:** nothing
- **Billing note:** Internal, no job number (job-specific detail is in that job's work log).
- **Source:** Assistant session "Assistant 1.07" (transcript read 2026-10-01), PLCHelper subagent reports. Client detail generalized for this git-tracked log.

### 2026-09-22 — no job number — CLAUDE.md: IO-list tag translation, AI diagnostic bits, two IO-wiring methods, firmware note
- **Work done:** Added the section "Analog input diagnostic bits and I/O-wiring convention" to CLAUDE.md, dictated by Doug (3235e22). It covers: flattening a panel designer's `TAG.SUFFIX` to `TAG_SUFFIX` with a per-project PLC prefix when there are several PLCs; AI-only Overrange/Underrange/Fault bits, best effort because modules differ; and two wiring methods: the "blanket" per-IO-type staging routines, and the Casne method of direct aliases referenced once in the AOI call, which is Doug's preference. Added "Firmware as a network-communication troubleshooting step" (c675b06).
- **What failed / what fixed it:** Claude first wrote the diagnostic bits as a guaranteed rule. Doug corrected it: "more like what I wish we could do". Later the same day, a firmware update on a client controller was refused until the I/O modules were inhibited (details in that job's log).
- **Decisions:** Doug: document both wiring methods and name the Casne alias method as preferred. Project-specific prefix values belong in the job's own CLAUDE.md, not here.
- **Learned:** Doug: Studio 5000 tag names can't contain "-", so a human-readable dash becomes "_" in the PLC. A dot in a tag means sub-element.
- **Open / follow-up:** Doug approved changing the firmware section to the inhibit-first order on 2026-09-30; the change was made the same day (see the 2026-09-30 entry). Doug's RSLinx vs. Linx note was never written (see report).
- **Billing note:** Knowledge from a client job; documentation is internal, no job number.
- **Source:** Assistant session "Assistant 1.06" (earlier run, transcript read 2026-09-30), PLCHelper subagent report. Client detail generalized for this git-tracked log.

### 2026-09-15 — no job number — TASK_012: alarm-embedded UDTs for 6 more AOI types; generator per-member priority gap found
- **Work done:** Used the existing `--alarms` capability and the surgical-build method to produce alarm-embedded UDT definitions for six more AOI types on a client job. There was no code change and no version bump. Commits, all pushed: a97dfea, 4c5ac9d, 31b6a23, 653d01a, d05cd04, df28241, 86b753d, 7edd3d3, b75b1ea. Before each push the PII scan returned CAUTION for two `.gitignore` files; both were reviewed and cleared. Also fixed stale PLCHelper docs: they still called the pilot unverified and still used the old pipeline shorthand. Committed `PLCHelper_Executive_Summary.md` (3180dab), which had been untracked since 2026-09-10; this closes that loose end from the 2026-09-10 Assistant log.
- **What failed / what fixed it:** The client asked for per-member priority splits on two types, which exposed a gap. `generate_ignition_udt.py --alarms` reads a single flat `ALARM_CONFIG['priority']`, so it cannot express per-member values. The splits were applied by hand in the surgical build. Regenerating those two types with `--alarms` would silently flatten them to one priority. This is documented, not fixed.
- **Decisions:** Doug: alarm priority is asked for each type and never carried over from the previous type.
- **Learned:** The native-UDT (`--datatype`) path shares the single `build_member()` call site with the AOI path, so alarms work there with no extra code (checked in the code, not assumed from an old note). The UnACK_Alm exclusion table was used for the first time. Several members can each carry an alarm named "Alarm" without colliding, because names only need to be unique per tag. PLC and Ignition type names often differ (3 of 7 types). Verify the pairing by member count, and copy the live definition's name rather than typing it.
- **Open / follow-up:** Daily Planner, Casne Admin: flagged decision on the generator's per-member priority support. PLCHelper_Tasks.md TASK_012.
- **Billing note:** Built and run for a client job (logged in that job's work log); the tool itself is internal.
- **Source:** Assistant session "Assistant 1.02" (transcript read 2026-09-30), PLCHelper subagent reports.

### 2026-09-11 — no job number — Tag generator: 3 more AOI types verified, one import failure diagnosed; Perspective know-how; /doctor trim
- **Work done:** Ran `generate_ignition_tags.py` for three more AOI types on a client job and promoted each to export-verified after Doug's Designer import (commits 8ae9974, e0b2a13, d347805, 014680f). A fourth type was generated and passed structural checks (1a59088) but failed on import. Root cause documented (47f8600, 17dd59a) and the task catalog marked it blocked (931c144). Added TASK_011: a "Broader use case" note per AOI, documentation only, first entry for CONSPD4_AOI (e7381b8). Added Perspective sections to the `ignition-designer-import` skill: tag drop configuration (`dropConfig`) (c7a9b78), view vs root custom properties (ed4544b, d8b6ec1), and Embedded View binding scope and tooltip convention (b1b3174). `/doctor` moved 68% of PLCHelper CLAUDE.md (40,845 to 13,402 characters) into that skill; left uncommitted on purpose for Doug to review.
- **What failed / what fixed it:** The import error `Bad_Unsupported(... does not have item 'EnableIn' for overrides, and cannot accept children tags)` meant the hand-built Ignition UDT had different member names from the L5X parameters the generator emits. A UDT instance cannot hold a member its definition doesn't declare. Proposed fix: remove the per-instance `tags` array and re-import with MergeOverwrite. Not applied.
- **Decisions:** Doug: TASK_011 is a written reference in `PLCHelper_Reference.md`, not a tool and not in the status file. Doug: the generator's `--udt-name` stays always-explicit (open question closed without changing anything).
- **Learned:** CONSPD4_AOI is used for any on/off device that can fail to run, not only motors. The member stubs the generator emits for each instance carry no information and are the only part that can raise this error. The Designer's Property Picker produces the correct binding path (see the client job's log).
- **Open / follow-up:** ASSISTANT_STATUS.md: the uncommitted CLAUDE.md and skill edits from `/doctor`. PLCHelper_Tasks.md TASK_005: the import fix and the 3 remaining AOI types.
- **Billing note:** The generator runs were client work under the client job's number (logged in that job's work log); the tool improvements are internal.
- **Source:** Assistant session "Assistant 1.00" (transcript read 2026-09-30).

### 2026-09-10 — no job number — generate_ignition_tags.py (TASK_005) first build; AOI-to-UDT name mapping
- **Work done:** Wrote the TASK_005 spec with Doug (d9e44e2, 36a95d9). Built `generate_ignition_tags.py`. It creates Ignition UDT instances from AOI uses in an L5X and requires `--dest-folder`, `--device-name` and similar inputs every run. First run: 31 instances of one AOI type, checked field by field against a real Ignition export; Doug imported it successfully (16b51f5, 862f3b2). Added `--udt-name` so the PLC AOI name and the Ignition UDT name can differ, and removed a hard-coded mapping table (9604c40). Added the script + help-file naming convention to CLAUDE.md (13f042f). Saved the Ignition gateway-reset tip (gwcmd.bat) to CLAUDE.md (8a14649). Moved TASK_003 here from a client job's status file, and logged the PROCESSOR_STATUS array-mapping notes in PLCHelper_Status.md.
- **What failed / what fixed it:** Pushed a partial spec (36a95d9) while Doug was still answering; see the Assistant log. The generated `Description` differs from the reference export on purpose. Doug confirmed that is the intended result.
- **Decisions:** Doug: the AOI types to run are an explicit list he supplies, never guessed by the script. Test one AOI type at a time first; the end goal is one big JSON. Doug: the destination folder is always asked, never defaulted. Doug: in the PLC, `CONSPD<n>_AOI` always maps to the Ignition UDT `CONSPD2_AOI`, so PLC version bumps don't force Ignition changes. Doug: each script gets a help file named with the script's name as a prefix.
- **Learned:** An Ignition tag import file cannot choose its own destination folder. A key missing from an export means "not overridden", not "blank". The `{"tags": [...]}` wrapper is required.
- **Open / follow-up:** PLCHelper_Tasks.md TASK_005 (where the AOI list lives; sharing L5X parsing with TASK_004).
- **Billing note:** Built for, and run on, a client job (logged in that job's work log); the tool itself is internal.
- **Source:** Assistant session "Assistant 1.00" (transcript read 2026-09-30).
