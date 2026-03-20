"""
Tests for GitHub Actions workflow YAML files.
Validates structure, required jobs, and trigger configuration.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import yaml

WORKFLOWS_DIR = Path(__file__).parent.parent / ".github" / "workflows"


def load_workflow(filename: str) -> dict:
    with open(WORKFLOWS_DIR / filename) as f:
        return yaml.safe_load(f)


def get_on_key(workflow: dict):
    """
    GitHub Actions uses 'on:' as the trigger key.
    PyYAML parses 'on' as boolean True in YAML 1.1, so check both.
    """
    if "on" in workflow:
        return workflow["on"]
    if True in workflow:
        return workflow[True]
    return {}


class TestCIWorkflow:
    """Tests for CI workflow."""

    def setup_method(self):
        self.workflow = load_workflow("ci.yml")

    def test_workflow_has_name(self):
        assert "name" in self.workflow

    def test_workflow_triggers_on_push(self):
        triggers = get_on_key(self.workflow)
        assert "push" in triggers

    def test_workflow_triggers_on_pr(self):
        triggers = get_on_key(self.workflow)
        assert "pull_request" in triggers

    def test_workflow_has_lint_job(self):
        assert "lint" in self.workflow["jobs"]

    def test_workflow_has_test_job(self):
        assert "test" in self.workflow["jobs"]

    def test_workflow_has_build_image_job(self):
        assert "build-image" in self.workflow["jobs"]

    def test_test_job_depends_on_lint(self):
        test_job = self.workflow["jobs"]["test"]
        assert "lint" in test_job.get("needs", [])

    def test_build_depends_on_test(self):
        build_job = self.workflow["jobs"]["build-image"]
        assert "test" in build_job.get("needs", [])

    def test_has_terraform_validate_job(self):
        assert "validate-terraform" in self.workflow["jobs"]


class TestDeployWorkflow:
    """Tests for AKS deploy workflow."""

    def setup_method(self):
        self.workflow = load_workflow("deploy-aks.yml")

    def test_workflow_triggers_on_tag(self):
        triggers = get_on_key(self.workflow)
        assert "push" in triggers
        tags = triggers["push"].get("tags", [])
        assert len(tags) > 0

    def test_workflow_has_build_push_job(self):
        assert "build-and-push" in self.workflow["jobs"]

    def test_workflow_has_deploy_job(self):
        assert "deploy" in self.workflow["jobs"]

    def test_deploy_depends_on_build(self):
        deploy_job = self.workflow["jobs"]["deploy"]
        assert "build-and-push" in deploy_job.get("needs", [])

    def test_workflow_has_smoke_test_job(self):
        assert "smoke-test" in self.workflow["jobs"]

    def test_workflow_supports_manual_dispatch(self):
        triggers = get_on_key(self.workflow)
        assert "workflow_dispatch" in triggers


class TestObservabilityCheckWorkflow:
    """Tests for observability health check workflow."""

    def setup_method(self):
        self.workflow = load_workflow("observability-check.yml")

    def test_workflow_runs_on_schedule(self):
        triggers = get_on_key(self.workflow)
        assert "schedule" in triggers

    def test_schedule_is_hourly(self):
        triggers = get_on_key(self.workflow)
        cron = triggers["schedule"][0]["cron"]
        assert "* * *" in cron  # Hourly pattern

    def test_has_prometheus_check_job(self):
        assert "check-prometheus" in self.workflow["jobs"]

    def test_has_grafana_check_job(self):
        assert "check-grafana" in self.workflow["jobs"]

    def test_supports_manual_dispatch(self):
        triggers = get_on_key(self.workflow)
        assert "workflow_dispatch" in triggers
