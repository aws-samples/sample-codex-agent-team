#!/usr/bin/env python3
"""Regression tests for the public six-role Codex agent-team guidance."""

from __future__ import annotations

import json
import re
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CODEX = ROOT / ".codex"
PLUGIN = ROOT / "plugins" / "codex-agent-team"

AGENTS = {
    "fullstack-agent": ("openai.gpt-6.2-sol", "high", 1600),
    "review-agent": ("openai.gpt-6.2-sol", "xhigh", 1000),
    "review-lite-agent": ("openai.gpt-6.2-sol", "medium", 300),
    "coding-agent": ("openai.gpt-6.1-terra", "high", 700),
    "sa-agent": ("openai.gpt-6.2-sol", "medium", 700),
    "devops-agent": ("openai.gpt-6.1-terra", "xhigh", 1000),
}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def words(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def missing_groups(path: Path, groups: tuple[tuple[str, ...], ...]) -> list[str]:
    text = read(path).lower()
    return [
        " | ".join(group)
        for group in groups
        if not any(term.lower() in text for term in group)
    ]


class PublicPromptInvariantTests(unittest.TestCase):
    maxDiff = None

    def assert_contract(
        self,
        path: Path,
        floor: int,
        groups: tuple[tuple[str, ...], ...],
    ) -> None:
        actual = words(read(path))
        self.assertGreaterEqual(
            actual,
            floor,
            f"{path} has {actual} words; regression floor is {floor}",
        )
        self.assertFalse(
            missing_groups(path, groups),
            f"{path} is missing required concepts: {missing_groups(path, groups)}",
        )

    def test_public_model_and_effort_matrix(self) -> None:
        self.assertEqual(
            {p.stem for p in (CODEX / "agents").glob("*.toml")}, set(AGENTS)
        )
        for name, (model, effort, _) in AGENTS.items():
            with self.subTest(agent=name):
                data = tomllib.loads(read(CODEX / "agents" / f"{name}.toml"))
                self.assertEqual(data["name"], name)
                self.assertEqual(data["model"], model)
                self.assertEqual(data["model_reasoning_effort"], effort)

        config = tomllib.loads(read(CODEX / "config.toml"))
        self.assertEqual(config["model"], "openai.gpt-6.1-sol")
        self.assertEqual(config["model_reasoning_effort"], "medium")
        self.assertEqual(config["agents"]["max_threads"], 14)
        self.assertEqual(config["agents"]["max_depth"], 2)
        self.assertNotIn("model_provider", config)
        self.assertNotIn("model_providers", config)
        self.assertNotIn("projects", config)

    def test_global_guidance(self) -> None:
        self.assert_contract(
            ROOT / "AGENTS.md",
            650,
            (
                ("authorization",),
                ("non-interactive",),
                ("project-local", "dependency isolation"),
                ("durable artifacts",),
                ("file-disjoint",),
                ("positive evidence",),
                ("wait for all", "all requested agents"),
                ("close active agents", "close every"),
                ("active-worker check", "no required worker"),
                ("task group",),
                ("group identifier", "group id"),
                ("three review cycles", "three-cycle"),
                ("does not reset", "do not reset", "non-resetting"),
                ("verify the verifier",),
                ("live-validation gate", "live validation gate"),
                ("aws and production safety",),
            ),
        )

    def test_agent_contracts(self) -> None:
        requirements = {
            "fullstack-agent": (
                ("spawn plan",),
                ("implementation-phase entry gate", "build phase entry gate"),
                ("coding-agent", "coding-1"),
                ("up to 6", "cap: 6"),
                ("up to 2", "cap: 2"),
                ("up to 4", "cap: 4"),
                ("file-disjoint width",),
                ("wait for all requested agents", "wait for every requested agent"),
                ("positive evidence",),
                ("cycle 3 is terminal",),
                ("no required worker", "no agent remains active"),
                ("team-documentation",),
            ),
            "coding-agent": (
                ("team-spec-workflow",),
                ("exact file", "delegated file"),
                ("interface contract",),
                ("test-driven-development",),
                ("systematic-debugging",),
                ("concurrent-cached-fetch",),
                ("unit tests",),
                ("integration tests",),
                ("ci-blocking", "same checks ci"),
                ("mechanically",),
                ("aws-sdk-python-usage",),
                ("aws-sdk-js-v3-usage",),
                ("team-documentation",),
                ("residual risks",),
            ),
            "devops-agent": (
                ("explicit caller",),
                ("sourced defaults",),
                ("kube-context", "kubectl context"),
                ("authoritative backend", "real backend"),
                ("|| true",),
                ("independent residue", "independently query"),
                ("distinct destinations", "separate destination"),
                ("pipefail", "pipestatus"),
                ("todo placeholders",),
                ("kms",),
                ("egress",),
                ("classified storage", "data-classification"),
                ("eks access", "cluster-admin"),
                ("deploy/smoke/teardown", "deploy -> smoke -> teardown"),
                ("rollback",),
                ("runbook",),
            ),
            "review-agent": (
                ("synthesizer",),
                ("analyst",),
                ("spec alignment",),
                ("race",),
                ("cleanup",),
                ("empirically", "empirical"),
                ("before raising a critical", "before critical"),
                ("static-verifiable",),
                ("live-validation", "live validation"),
                ("verify the verifier",),
                ("cycle 1",),
                ("cycle 2",),
                ("cycle 3",),
                ("heartbeat", "still running"),
                ("pass or fail", "pass | fail"),
            ),
            "sa-agent": (
                ("engagement triggers",),
                ("state backend",),
                ("cloudwatch log",),
                ("classified storage", "data-classification"),
                ("egress",),
                ("eks access",),
                ("operational excellence",),
                ("performance efficiency",),
                ("cost optimization",),
                ("sustainability",),
                ("aws-mcp",),
                ("pricing",),
                ("regional availability",),
                ("owner",),
                ("rollout",),
                ("rollback",),
                ("residual risk",),
            ),
            "review-lite-agent": (
                (".codex/agents/review-agent.toml",),
                ("only when no project definition exists",),
                ("missing or unreadable",),
                ("mechanical fast path",),
                ("standard-coverage gap",),
                ("no additional analyst",),
                ("same scope budget",),
            ),
        }
        for name, groups in requirements.items():
            with self.subTest(agent=name):
                self.assert_contract(
                    CODEX / "agents" / f"{name}.toml",
                    AGENTS[name][2],
                    groups,
                )

    def test_skill_contracts(self) -> None:
        requirements = {
            "git-workflow": (
                400,
                (
                    ("non-interactive",),
                    ("conventional commits",),
                    ("merge conflict",),
                    ("worktree",),
                    ("pre-push",),
                    ("status --short",),
                    ("preserve user",),
                    ("reset --hard",),
                    ("force push",),
                    ("external writes",),
                ),
            ),
            "optimize-my-codex": (
                400,
                (
                    ("behavior-preserving",),
                    ("generated cache",),
                    ("exact model",),
                    ("line and word", "line/word"),
                    ("official codex",),
                    ("authoritative plugin source", "plugin source"),
                    ("skill metadata",),
                    ("success and failure", "both success and failure"),
                    ("byte", "deep comparison"),
                    ("representative",),
                    ("restart", "new-thread"),
                ),
            ),
            "team-brainstorm": (
                450,
                (
                    ("one focused question at a time",),
                    ("pain points",),
                    ("data volume",),
                    ("availability",),
                    ("latency",),
                    ("compliance",),
                    ("budget",),
                    ("timeline",),
                    ("deployment",),
                    ("failure scenarios",),
                    ("approval",),
                    ("interface",),
                    ("task wave",),
                    ("verification",),
                ),
            ),
            "team-spec-workflow": (
                450,
                (
                    ("requirements.md",),
                    ("spec.md",),
                    ("design.md",),
                    ("tasks.md",),
                    ("decisions.md",),
                    ("review.md",),
                    ("exact interfaces",),
                    ("file-disjoint",),
                    ("task status",),
                    ("live-validation", "live validation"),
                    ("fix wave",),
                    ("three-cycle", "three review cycles"),
                    ("close active agents", "no required worker remains active"),
                ),
            ),
            "team-coordination": (
                450,
                (
                    ("unique instance name",),
                    ("exact file scope",),
                    ("acceptance criteria",),
                    ("expected output",),
                    ("wait for all", "wait for every"),
                    ("positive evidence",),
                    ("quiet",),
                    ("stale",),
                    ("steer",),
                    ("close",),
                    ("active-worker", "no agent remains active"),
                    ("billable",),
                    ("degraded",),
                ),
            ),
            "team-review-cycle": (
                450,
                (
                    ("analyst",),
                    ("synthesizer",),
                    ("review.md",),
                    ("spec alignment",),
                    ("empirically", "empirical"),
                    ("verify the verifier",),
                    ("cycle 1",),
                    ("cycle 2",),
                    ("cycle 3",),
                    ("consumed when", "cycle is consumed"),
                    ("fix wave",),
                    ("terminal",),
                    ("close agents no longer needed",),
                ),
            ),
            "team-documentation": (
                450,
                (
                    ("readme",),
                    ("api",),
                    ("runbook",),
                    ("architecture decision", "adr"),
                    ("deployment",),
                    ("configuration",),
                    ("rollback",),
                    ("ownership",),
                    ("escalation",),
                    ("command examples",),
                    ("implementation names",),
                    ("staleness",),
                ),
            ),
        }
        for name, (floor, groups) in requirements.items():
            with self.subTest(skill=name):
                self.assert_contract(
                    PLUGIN / "skills" / name / "SKILL.md",
                    floor,
                    groups,
                )

    def test_command_boundaries(self) -> None:
        requirements = {
            "brainstorm.md": (("$arguments",), ("team-brainstorm",), ("requirements.md",), ("approval",)),
            "launch-codex-team.md": (
                ("$arguments",),
                ("team-coordination",),
                ("file-disjoint",),
                ("wait",),
                ("three-cycle",),
                ("close",),
            ),
            "optimize-my-codex.md": (
                ("$arguments",),
                ("optimize-my-codex",),
                ("approval",),
                ("behavior",),
                ("generated",),
            ),
        }
        for name, groups in requirements.items():
            with self.subTest(command=name):
                missing = missing_groups(PLUGIN / "commands" / name, groups)
                self.assertFalse(missing, f"{name} missing required concepts: {missing}")

    def test_skill_metadata(self) -> None:
        for directory in (
            "git-workflow",
            "optimize-my-codex",
            "team-brainstorm",
            "team-coordination",
            "team-documentation",
            "team-review-cycle",
            "team-spec-workflow",
        ):
            with self.subTest(skill=directory):
                text = read(PLUGIN / "skills" / directory / "agents" / "openai.yaml")
                self.assertIn("display_name:", text)
                self.assertIn("short_description:", text)
                self.assertIn("default_prompt:", text)

    def test_lifecycle_regression_is_published(self) -> None:
        self.assertTrue(
            (CODEX / "hooks" / "test_subagent_lifecycle.py").is_file(),
            "Publish the race/fail-open lifecycle regression with the hook",
        )

    def test_readme_contract(self) -> None:
        path = ROOT / "README.md"
        text = read(path).lower()
        for term in (
            "openai.gpt-6.1-sol",
            "openai.gpt-6.2-sol",
            "openai.gpt-6.1-terra",
            "review-lite-agent",
            "three-cycle",
            "scripts/test_prompt_invariants.py",
            "restart",
        ):
            self.assertIn(term, text)

    def test_dispatch_template_assigns_each_example_to_its_role(self) -> None:
        template = read(ROOT / "docs/specs/templates/tasks.md")
        rows = [line for line in template.splitlines() if line.startswith("- [ ] ")]
        roles = []
        for row in rows:
            match = re.fullmatch(
                r"- \[ \] \[(coding|devops|sa)\] <task-id> \(owner: (\w+)-[1-9]\d*\) "
                r".+ \| `<file paths>` \| <acceptance criteria>\. Run: .+",
                row,
            )
            self.assertIsNotNone(match, row)
            self.assertEqual(match[1], match[2], row)
            roles.append(match[1])
        self.assertCountEqual(roles, ["coding", "devops", "sa"])

    def test_inline_dispatch_examples_have_distinct_ids_and_named_owners(self) -> None:
        skill = read(PLUGIN / "skills/team-spec-workflow/SKILL.md")
        examples = [
            line for line in skill.splitlines() if line.startswith("- [ ] [")
        ]
        roles = []
        task_ids = set()
        for row in examples:
            match = re.match(
                r"- \[ \] \[(\w+)\] ([\w-]+) \(owner: (\w+)-[1-9]\d*\) ", row
            )
            self.assertIsNotNone(match, row)
            role, task_id, owner_role = match.groups()
            self.assertEqual(role, owner_role, row)
            self.assertNotIn(task_id, task_ids)
            task_ids.add(task_id)
            roles.append(role)
        self.assertCountEqual(roles, ["coding", "devops"])

    def test_documented_plugin_version_matches_manifest(self) -> None:
        version = json.loads(read(PLUGIN / ".codex-plugin/plugin.json"))["version"]
        for path in (ROOT / "README.md", ROOT / "docs/design.md"):
            with self.subTest(document=path.name):
                self.assertEqual(
                    re.findall(r"The plugin version is `([^`]+)`", read(path)),
                    [version],
                )

    def test_documented_model_tables_match_definitions(self) -> None:
        for relative in ("README.md", "docs/design.md"):
            with self.subTest(document=relative):
                rows = [
                    [cell.strip().strip("`") for cell in line.split("|")[1:-1]]
                    for line in read(ROOT / relative).splitlines()
                    if line.startswith("| ")
                ]
                for name, (model, effort, _) in AGENTS.items():
                    self.assertTrue(
                        any(name in row and model in row and effort in row for row in rows),
                        f"{relative} lacks the current {name} model/effort row",
                    )

    def test_review_and_testing_dependency_contracts(self) -> None:
        standards = (
            PLUGIN / "skills/team-spec-workflow/references/testing-standards.md"
        )
        self.assertTrue(standards.is_file())
        for relative in (
            "skills/team-review-cycle/SKILL.md",
            "skills/team-spec-workflow/SKILL.md",
        ):
            text = read(PLUGIN / relative).lower()
            for concept in ("review-e2e.md", "testing standards"):
                self.assertIn(concept, text)
        self.assertIn(
            "review-lite-agent",
            read(PLUGIN / "skills/team-review-cycle/SKILL.md"),
        )
        self.assertIn(
            "team-review-cycle",
            read(PLUGIN / "skills/team-spec-workflow/SKILL.md"),
        )
        text = read(standards).lower()
        for concept in ("t1", "t2", "t3", "t4", "fixture", "denied", "identity"):
            self.assertIn(concept, text)
        for relative in ("review.md", "tasks.md"):
            self.assertIn(
                "review-e2e.md", read(ROOT / "docs/specs/templates" / relative)
            )
        self.assertIn(
            "docs/specs/templates/",
            read(PLUGIN / "skills/team-spec-workflow/SKILL.md"),
        )

    def test_published_configuration_is_portable(self) -> None:
        paths = [
            ROOT / "AGENTS.md",
            CODEX / "config.toml",
            CODEX / "hooks.json",
            *(CODEX / "agents").glob("*.toml"),
            *(CODEX / "rules").glob("*.rules"),
            *(PLUGIN / "skills").rglob("*.md"),
        ]
        for path in paths:
            with self.subTest(path=path.relative_to(ROOT)):
                text = read(path)
                self.assertNotIn("/Users/", text)
                self.assertNotIn("/home/", text)
        self.assertFalse((CODEX / "rules/default.rules").exists())

    def test_review_budget_is_per_task_group(self) -> None:
        paths = (
            ROOT / "AGENTS.md",
            ROOT / "README.md",
            ROOT / "SECURITY.md",
            ROOT / "docs" / "design.md",
            ROOT / "docs" / "specs" / "templates" / "review.md",
            CODEX / "agents" / "fullstack-agent.toml",
            CODEX / "agents" / "review-agent.toml",
            PLUGIN / "skills" / "team-review-cycle" / "SKILL.md",
            PLUGIN / "skills" / "team-spec-workflow" / "SKILL.md",
            PLUGIN / "commands" / "launch-codex-team.md",
        )
        forbidden = (
            "global three-cycle",
            "one whole-run cycle counter",
            "one non-resetting three-cycle budget for the full team run",
            "one non-resetting maximum of three review cycles for the entire user objective/team run",
            "one maximum three-cycle budget applies to the whole run",
            "share one maximum three-cycle budget across all waves",
            "the whole team run has one non-resetting three-cycle budget",
        )

        for path in paths:
            with self.subTest(path=path):
                text = read(path).lower()
                self.assertIn("task group", text)
                self.assertTrue(
                    "group id" in text or "group identifier" in text,
                    f"{path} must carry a durable group identifier",
                )
                self.assertIn("cycle 3", text)
                for phrase in forbidden:
                    self.assertNotIn(phrase, text)

    def test_no_unqualified_claude_mechanism_claims(self) -> None:
        names = (
            "TaskCreate",
            "TaskUpdate",
            "TaskList",
            "TaskGet",
            "SendMessage",
            "verification sentinel",
            "persistent agent memory",
        )
        paths = [
            ROOT / "AGENTS.md",
            *(CODEX / "agents").glob("*.toml"),
            *(PLUGIN / "skills").glob("*/SKILL.md"),
            *(PLUGIN / "commands").glob("*.md"),
        ]
        allowed_markers = (
            "claude",
            "does not",
            "do not",
            "no shared",
            "not expose",
            "unavailable",
            "unsupported",
            "translate",
            "instead",
            "prohibit",
        )
        bad: list[str] = []
        for path in paths:
            for number, line in enumerate(read(path).splitlines(), 1):
                lower = line.lower()
                for name in names:
                    if name.lower() in lower and not any(
                        marker in lower for marker in allowed_markers
                    ):
                        bad.append(f"{path}:{number}: {line.strip()}")
        self.assertFalse(
            bad,
            "Claude-only mechanisms are claimed without an explicit "
            f"translation/prohibition:\n{chr(10).join(bad)}",
        )


if __name__ == "__main__":
    unittest.main()
