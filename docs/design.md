# Design: Codex Agent Team Sample

This repository packages a reusable Codex team workflow without copying personal Codex runtime state.

The project config defaults the main thread to `openai.gpt-6.1-sol` at `medium`
while intentionally omitting private provider, credential, profile, region, and
trust settings.

## System Overview

```text
User request
  -> main Codex thread or fullstack-agent
  -> .codex/specs/<slug>/ artifacts
  -> coding/devops/sa agents for scoped, file-disjoint work
  -> review-lite-agent or review-agent for scope PASS/FAIL
  -> final integrated review-e2e.md after required group PASS
  -> main thread consolidation
```

## Component Responsibilities

| Component | Responsibility |
| --- | --- |
| `.codex/agents` | Project-scoped custom agent definitions for Codex subagent workflows |
| `plugins/codex-agent-team` | Installable plugin containing reusable team skills and prompt shortcuts |
| `.agents/plugins/marketplace.json` | Repo marketplace so Codex can discover and install the plugin |
| `scripts/install_personal_plugin.py` | Optional helper that wires the same plugin into the default personal marketplace using the canonical `~/plugins/codex-agent-team` path |
| `.codex/hooks` | Fail-open lifecycle logging for sessions and subagents |
| `.codex/rules` | Guardrails for commands that should remain explicit approvals |
| `docs/specs/templates` | Starter artifacts for spec-driven work |

## Agent Defaults

| Agent | Model | Reasoning Effort | Primary Responsibility |
| --- | --- | --- | --- |
| `fullstack-agent` | `openai.gpt-6.2-sol` | `high` | Spawned lead for specs, delegation and consolidation |
| `coding-agent` | `openai.gpt-6.1-terra` | `high` | Scoped production code, tests and fixes |
| `devops-agent` | `openai.gpt-6.1-terra` | `xhigh` | CI/CD, containers, infrastructure and runbooks |
| `review-agent` | `openai.gpt-6.2-sol` | `xhigh` | Independent standard-risk PASS/FAIL review |
| `review-lite-agent` | `openai.gpt-6.2-sol` | `medium` | Mechanical/docs-only and narrow low-risk fix review |
| `sa-agent` | `openai.gpt-6.2-sol` | `medium` | Architecture, reliability, cost and security guidance |

## Parallel Pool Model

The team supports multiple same-role instances when a wave has enough independent file scopes:

| Role | Cap | Naming | Coordination Rule |
| --- | ---: | --- | --- |
| `coding-agent` | 6 | `coding-1` ... `coding-6` | Each instance owns one implementation slice and must not edit outside it. |
| `devops-agent` | 2 | `devops-1`, `devops-2` | Each instance owns one delivery, CI/CD, infra, environment, or runbook slice. |
| `review-agent` / `review-lite-agent` | 4 combined | `review-1` ... `review-4`, or scope names | Standard analysts own disjoint slices; lite operates alone. One synthesizer owns the scope file and verdict. |
| `sa-agent` | 1 | `sa-1` or a scope name | Architecture advice is intentionally not pooled by default. |

The repo config uses `max_threads = 14` and `max_depth = 2`. The thread limit supports a spawned lead plus the maximum intended first-level role pool. The depth limit allows nested delegation, but the agent prompts instruct spawned agents not to spawn their own agents unless the user explicitly asks for recursive delegation.

Codex does not provide a shared queue for this workflow. `tasks.md` is the durable plan, and every subagent prompt must include an explicit instance name, file scope, expected output, verification expectation, and warning not to overwrite peer work.

## Review Lifecycle

The review budget is per task group. Each independently reviewable group gets a
durable group identifier and its own three-cycle counter. A synthesizer spawn
consumes that group's cycle; replacements and interrupted retries count, cycles
1 and 2 may create one fix wave, and cycle 3 is terminal for the group. The
counter does not reset for that group's new implementation/fix wave, reviewer,
session, or review file, and renaming or artificially splitting the group does
not create a new budget. Independent groups may continue after one group is
blocked, although a required blocked group prevents objective completion. The
earlier disposable smoke project was removed; adopters must validate the
current model availability and pool behavior in their own sandbox.

Lite review inherits the project reviewer first, with user-home fallback only
when no project definition exists. Missing/unreadable selected definitions stop
review. Higher-risk hunks need standard coverage, retaining the same scope's
counter. Analysts use original append-only scratch findings; only the named
synthesizer owns the scope verdict. Critical/Severe/High or failing executed tests
produce FAIL; required unexecuted gates remain open independently of PASS.

After required groups PASS, integrated seams and final gates use review-e2e.md
with a separate non-resetting three-cycle budget. It never supplies a fourth
cycle to an exhausted group. Testing Standards in team-spec-workflow define
applicable T1–T4 coverage, bounded fixtures, producer/consumer and denial checks,
app identity, UI evidence and exact-subject evidence reuse.

## Public Source Mapping

The six published agents share workflow guidance with the personal team and retain
the model defaults listed above. The personal plugin supplies five team skills
and three commands. This public
bundle also packages referenced personal AWS-security, git-workflow,
optimize-my-codex and concurrent-cached-fetch skills. Spec templates publish
under docs/specs/templates. The plugin version is `0.1.3+codex.20261217.1`.

Private provider settings, account access, personal default.rules, generated
cache and task/session state are excluded. Public license/keywords/prompts,
repo marketplace/MCP integration, portable hook wiring and the extra pip-install
approval rule remain. Hook implementations match the maintained source. These
packaging differences preserve portability and existing public safeguards.

## Design Decisions

| Decision | Rationale |
| --- | --- |
| Keep agents in `.codex/agents` | Codex custom agents are project/user configuration files rather than ordinary plugin contents. |
| Package workflow instructions as a plugin | Plugins are the shareable distribution unit for skills and prompt shortcuts. |
| Use a repo marketplace | A checked-in `.agents/plugins/marketplace.json` lets adopters install the plugin from the repo. |
| Keep personal-marketplace paths canonical | When installed through the default personal marketplace, Codex resolves `./plugins/codex-agent-team` to `~/plugins/codex-agent-team`; the installer creates that symlink instead of relying on `~/.codex/plugins` or `~/.agents/plugins/plugins`. |
| Exclude runtime specs and logs | Specs, session logs, SQLite state, caches, and shell snapshots are per-user runtime artifacts. |
| Keep hooks project-local | Adopters can inspect, trust, or disable them with Codex's normal hook review flow. |

## Security Considerations

- Custom agents and hooks run with the user's normal Codex permissions and sandbox settings.
- Subagents share the repository filesystem. File boundaries are enforced by instruction, review, and user oversight rather than by OS isolation.
- Hooks execute local Python code and must be reviewed before trust.
- Parallel subagent lifecycle logging uses an advisory file lock around rotation and append operations.
- Rules reduce accidental destructive operations but do not replace sandboxing, code review, or careful approval decisions.
- Ops smoke tasks should include non-production target preflight, bounded retry and timeout behavior, abort criteria, and evidence capture before checking external endpoints.
- No secrets, provider credentials, local auth files, or machine-specific model/provider settings are included.

## Extension Points

- Add domain agents as additional `.codex/agents/*.toml` files.
- Add workflow skills under `plugins/codex-agent-team/skills`.
- Add plugin assets only when the manifest references them.
- Add MCP configuration only after documenting required authentication, data access, and legal/security review.
