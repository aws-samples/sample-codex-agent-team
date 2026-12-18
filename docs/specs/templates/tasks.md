# Tasks: <slug>

Tasks are organized into parallel waves. Tasks in one wave may run at the same time only when their file scopes do not overlap.

## Wave 1: <description>

Spec ref: `spec.md#<section>` - <what this implements>.

- [ ] [coding] <task-id> (owner: coding-1) <verb> <what> | `<file paths>` | <acceptance criteria>. Run: `<command>`
- [ ] [devops] <task-id> (owner: devops-1) <verb> <what> | `<file paths>` | <acceptance criteria>. Run: `<command>`
- [ ] [sa] <task-id> (owner: sa-1) <verb> <what> | `<file paths>` | <acceptance criteria>. Run: `<command>` or `[skip-verify]`

Before dispatch, give each task a stable ID and one named owner. The lead
records scope rulings and deliberate reopens on that task. A worker re-reads
the entry before acting on a late message. On completion, link the exact run
and result in `test-evidence.md`. If the group pauses, update `RESUME-HERE.md`
with the current group, workers, jobs, approvals and next action.

## Completion Notes

Use `> Done. <summary>` under completed items. Use `[!]` and a blocker note for blocked work.


## Review Scopes And Evidence

Give each independently reviewable group a stable id before dispatch; record
its non-resetting cycle count. Final integration has a separate `review-e2e.md`
counter and cannot bypass a blocked group. Name reviewer tier, sole synthesizer,
analysts' unique scratch paths and no-edit boundaries.
Map applicable T1/T2/T3/T4 checks in `test-plan.md`; record exact commands,
subjects, exit codes, key assertions and declared skips in `test-evidence.md`.
