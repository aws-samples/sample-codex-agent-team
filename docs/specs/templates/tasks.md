# Tasks: <slug>

Tasks are organized into parallel waves. Tasks in one wave may run at the same time only when their file scopes do not overlap.

## Wave 1: <description>

Spec ref: `spec.md#<section>` - <what this implements>.

- [ ] [coding] <verb> <what> | `<file paths>` | <acceptance criteria>. Run: `<command>`
- [ ] [devops] <verb> <what> | `<file paths>` | <acceptance criteria>. Run: `<command>`
- [ ] [sa] <verb> <what> | `<file paths>` | <acceptance criteria>. Run: `<command>` or `[skip-verify]`

## Completion Notes

Use `> Done. <summary>` under completed items. Use `[!]` and a blocker note for blocked work.


## Review Scopes And Evidence

Give each independently reviewable group a stable id before dispatch; record
its non-resetting cycle count. Final integration has a separate `review-e2e.md`
counter and cannot bypass a blocked group. Name reviewer tier, sole synthesizer,
analysts' unique scratch paths and no-edit boundaries.
Map applicable T1/T2/T3/T4 checks in `test-plan.md`; record exact commands,
subjects, exit codes, key assertions and declared skips in `test-evidence.md`.
