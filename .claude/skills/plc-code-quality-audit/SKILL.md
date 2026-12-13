---
name: plc-code-quality-audit
description: Runs Doug's numbered audit checks against PLC code and reports only the findings that need fixing - currently a manual-status alarm for every device with a manual/auto indicator, and trip acknowledgment behavior checked against the project specification (latching vs. auto-clearing). Use it whenever Doug asks for a PLC code audit, code review, quality check, "check the alarms", "check the trips", or wants a program looked over before delivery, even if he does not name this skill.
---
# PLC Code Quality Audit Skill
*For use with GitHub Copilot Chat — drag into any new session to activate*

---

## Purpose

This skill defines audit checks for PLC code. When Doug asks for a PLC code audit, run all checks defined below and report findings. New checks will be added over time.

---

## How to Run an Audit

Doug will provide PLC code or describe the program to audit. Run every check in this skill against it and report all findings. For each finding, state which check it came from and what specifically needs to be fixed.

If no issues are found for a check, do not mention that check in the report — only report findings that need attention.

---

## Audit Checks

### Check 1 — Manual Status Alarm Coverage

For every device that has a manual/auto status indicator:
- Verify that an alarm is defined for the manual state.
- The alarm message must clearly identify the specific device and state that it is in manual, preventing the system from running.
- Acceptable alarm message format (adapt to the specific device): "[Device name] is in manual status — system cannot run."

Flag any device that has a manual status indicator but is missing the corresponding alarm.

---

### Check 2 — Trip Acknowledgment Requirements

This check requires the project specification document. Ask Doug to provide it before running this check.

For each trip point defined in the specification:
- If the specification requires operator acknowledgment: verify that the trip latches and will not clear until the operator has explicitly acknowledged it, even if the trip condition is no longer active.
- If the specification does not require operator acknowledgment: verify that the trip clears automatically once the trip condition is no longer active, with no acknowledgment step required.

Flag any trip point where the PLC behavior does not match the specification requirement.

---

## Adding New Checks

This skill will grow over time. New audit checks are added as numbered sections following the same format: check name, what to look for, what to flag.

---

*Last updated: 2026-08-26*
