# Review: <slug>

> Authored by the assigned `review-agent` or `review-lite-agent` synthesizer. The lead does not author PASS/FAIL verdicts. Under parallel review, one synthesizer owns this file and analysts return findings to the synthesizer. Every section carries the durable task group identifier and that group's independent cycle count.

## Task Group <group-id> - Cycle N - YYYY-MM-DD

Reviewing: Wave M - <description>

### Spec Alignment

Does each task satisfy acceptance criteria and interface contracts?

### Critical

- [file:line] Issue and recommended fix

### Warning

- [file:line] Issue and recommended fix

### Suggestion

- [file:line] Improvement

### Cross-Task Consistency

Interfaces match across tasks? Naming consistent? Conflicting assumptions?

### Security And Compliance

- [ ] Encryption at rest verified where applicable
- [ ] Encryption in transit verified where applicable
- [ ] Access logging enabled where applicable
- [ ] Data classification tags present where applicable
- [ ] Secret handling reviewed
- [ ] Scan findings triaged where applicable

### Tests

- [ ] Required verification passed
- [ ] Test coverage adequate

### Verdict: PASS | FAIL

Reason: <one-line if FAIL>

---

Cycle focus: Cycle 1 is full review. Cycle 2 verifies fixes and regressions. Cycle 3 is terminal for this task group.

Each task group has its own maximum three-cycle budget. The counter does not
reset for that group's implementation/fix waves, reviewer replacements,
interrupted retries, review-file changes, or resumed sessions. Renaming or
artificially splitting an exhausted group does not create a new budget.


For integrated scope use `review-e2e.md` and its own three-cycle counter, after
all required groups PASS. It is not another cycle for a blocked group.
Name tier and subject identity, cite inherited evidence, and account for every
analyst filing id with final rating/reason. Only Critical/Severe/High findings
or failing executed tests FAIL; other findings remain recorded. A required
unexecuted acceptance/live gate remains open even when independent review PASSes.
