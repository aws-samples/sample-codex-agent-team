# Testing Standards

Read this reference when planning, implementing, running, or reviewing tests,
delivery tooling, infrastructure, or security boundaries in a team workflow.
Apply only the tiers relevant to the acceptance criteria; a local configuration
edit does not require a cloud deployment. Existing approvals govern every check.

## Tiers And Ownership

| Tier | Evidence | Owner |
| --- | --- | --- |
| T1 unit | Isolated logic, edge/error paths, retries and cancellation; SDK mocks may isolate a dependency | coding |
| T2 integration/contract | Real component seams, schemas, outputs, configuration and error contracts | coding + devops |
| T3 deployed smoke | Real dev/ephemeral resource, application identity, actual config and network | devops |
| T4 end-to-end | Integrated acceptance journeys through the real HTTP/CLI/UI/event entry point | lead dispatches; coding/devops author |

Tiers are cumulative when applicable. Build/lint/validate proves neither T3 nor
T4. A mock is useful in T1; an assertion that merely confirms a configured stub
returned its configured value proves no boundary. Do not mock away the behavior
that the acceptance criterion exists to verify.

The lead writes `test-plan.md` mapping each component and acceptance criterion
to checks, tier, owner, command, target and prerequisites. Mark an inapplicable
tier with its reason. Each new permission, env var, schema or output needs a
meaningful check that would fail if the required element were removed.

## Seams And Denials

Contract checks read producer and consumer, rather than two copies of an
expected constant: event/API schema vs caller, table keys/GSIs vs actual queries,
IaC outputs vs readers, and code-read configuration vs supplied configuration.
Enumerate both sets and explain intentionally unused optional settings.
For authorized surfaces, test valid access and missing/invalid/unauthorized
access. Verify denial through the application's principal; administrator
credentials cannot establish least privilege. A 401/403 proves the endpoint
answered and authorization denied; it does not prove network isolation.

Use real recorded event fixtures or current official schemas. For API Gateway
proxy integrations assert the correct version-specific envelope, status,
headers and string body; do not infer the event type from whether body parses
as JSON.

## T3 Resource Checks

After an approved deploy, discover targets from verified stack outputs. Use
dev/ephemeral resources and application identity, never production by default.
T3 uses real calls, not mocked credentials or dry-run substitutes. Policy
simulation is supplemental and does not replace a real permitted/denied call.

- Lambda: inspect payload and `FunctionError`, required env vars and role
  actions; an invoke HTTP 200 is not application success.
- Routes: expected authenticated response and rejected unauthorized request;
  browser routes include preflight.
- Tables/databases: keys/indexes/schema vs actual access patterns; approved
  application-principal round trip with scoped cleanup.
- Storage: required encryption, TLS, access controls, logging and versioning;
  approved application-principal round trip and denial tests.
- Messaging: tagged publish followed by observed consumer processing with
  bounded polling; publish success alone proves no delivery.
- Workflows: terminal success and expected failure/catch path.
- Agents: expected tool invocation and its observable result; do not assert
  exact generated prose.
- Containers: health and functional route through the intended load balancer,
  served by workload identity.

Smoke tooling exits nonzero on any failed required check. Use run-scoped
identifiers, bounded waits and approved cleanup that preserves primary and
cleanup failures. Independently inspect residue for every created resource
category. If credentials, Docker or authorization are unavailable, record the
precise open gate; do not access secrets or deploy to close it implicitly.

## T4 And UI

Map each applicable acceptance criterion to a committed journey through the
real client entry point, including a failure journey and retried-write
idempotency when relevant. A manual browser session is development/review
evidence, not a repeatable committed regression test.

For visual UI work, define compact color/type/layout tokens before markup,
within the spec's direction. Inspect the running local/dev UI with available
browser tools: screenshot, critique, fix, screenshot again. Check accessible
roles/labels, visible keyboard focus, contrast, reduced motion, responsive sizes,
console errors and network failures. Preserve retained test selectors unless
their contract is intentionally changed. Browser unavailable: name the unproven
claims. Taste is non-blocking; checkable accessibility/behavior follows impact.

CI runs the project's pinned browser runner and committed tests, not an MCP
debugging session. Resolve target URL from verified config/outputs, run headless,
preserve exit status and retain screenshots/traces on failure.

## Verification Of Changed Checks

For a zero-match, unchanged-output or absence assertion, include a positive
control with a known detectable case. For executable contracts, inspect parsed
structure or invoke the entry point. Text in comments and help examples can
survive removal of the behavior. Run removal probes only in a bounded scratch
copy and establish that the runner reads that copy before changing it.

When a CI runtime or image pin changes, run the affected job on the configured
image and platform from a clean checkout. Record the job, image identity,
platform and exit status. A matching pair of version strings proves pin
consistency only. Run the repository-wide check once on the integrated group
for shell scripts, CI or verification tooling. Reuse that evidence while the
tested inputs and environment still match.

## Fixture Resource Limits

A fixture copying a tree, building an image or materializing data must declare
what it consumes. Use a named exclusion set derived from the actual files read;
exclude irrelevant provider/dependency/build caches and symlink dependencies
when importability alone is needed. Do not exclude inputs needed by the test.
Require an unmutated-copy control that passes, and a targeted perturbation
showing the control distinguishes a missing required input. Check sibling
fixtures for the same omission. Bound the consumed set rather than asserting a
machine-dependent byte size.

Let long suites finish; elapsed silence alone is not a hang. Scratch cleanup is
destructive: establish live process/lock state and authorization first, recheck
before each removal, unlink scratch symlinks without traversing their targets,
and verify the working copy afterward. A `pytest-current` symlink is not proof
of liveness. Check process-pattern status against a known live process; an
errored control is no evidence. Measure the filesystem holding the actual
scratch/repository path, not macOS's sealed system snapshot.

## Evidence Identity And Clean Checkout

Record command, exit code, key assertions, tier, cwd, pinned tool version,
commit/tree identity including dirty/untracked inputs, environment/host and
target in `test-evidence.md`. Peer contributions need unique task/instance ids
and append-only individual scratch files; the lead consolidates into the
authoritative evidence file so concurrent workers do not overwrite it.

For repository implementation, run the task's relevant checks once in a clean
checkout of the intended base plus its complete changed-file set. Include
required untracked source, exclude generated build output and ambient
credentials, and reuse isolated pinned dependencies only when they do not hide
missing inputs. Record base SHA and tested patch/tree hashes; missing prerequisites
are explicit. User-global config without a Git base uses an isolated minimal
fixture of the exact config/dependency files instead. No destructive checkout
or global dependency install is implied.

Reviewers inherit valid exact-subject evidence by citation. Re-run only a
concretely doubted check, missing/skipped check or check with a changed subject,
host, environment, tool or relevant input. Label evidence measured, deduced or
inherited; do not count a cited run as newly executed.

## Completion

Run the task's relevant tier and CI-blocking checks, and inspect the actual
signal: command status through pipelines, payloads, terminal states and test
collection. A missing/uncollected test or swallowed smoke failure is a verifier
defect, not merely a missing instance.
Declare every skipped required tier and affected acceptance criterion. An
independent review PASS with non-blocking gaps does not claim those gates ran
or close a required live-validation criterion.
