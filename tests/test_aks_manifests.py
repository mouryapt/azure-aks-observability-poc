"""
Tests for Kubernetes manifest validation.
Verifies structure, required fields, and AKS best practices.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import yaml

K8S_DIR = Path(__file__).parent.parent / "k8s"


def load_manifest(filename: str) -> dict:
    """Load and parse a YAML manifest file."""
    with open(K8S_DIR / filename) as f:
        return yaml.safe_load(f)


class TestNamespaceManifest:
    """Tests for namespace.yaml."""

    def setup_method(self):
        self.manifest = load_manifest("namespace.yaml")

    def test_namespace_api_version(self):
        assert self.manifest["apiVersion"] == "v1"

    def test_namespace_kind(self):
        assert self.manifest["kind"] == "Namespace"

    def test_namespace_has_name(self):
        assert self.manifest["metadata"]["name"] == "observability-poc"

    def test_namespace_has_labels(self):
        assert "labels" in self.manifest["metadata"]


class TestDeploymentManifest:
    """Tests for deployment.yaml."""

    def setup_method(self):
        self.manifest = load_manifest("deployment.yaml")

    def test_deployment_kind(self):
        assert self.manifest["kind"] == "Deployment"

    def test_deployment_has_replicas(self):
        assert self.manifest["spec"]["replicas"] >= 1

    def test_deployment_has_rolling_update_strategy(self):
        strategy = self.manifest["spec"]["strategy"]
        assert strategy["type"] == "RollingUpdate"

    def test_deployment_container_has_resource_limits(self):
        container = self.manifest["spec"]["template"]["spec"]["containers"][0]
        assert "limits" in container["resources"]
        assert "requests" in container["resources"]

    def test_deployment_has_liveness_probe(self):
        container = self.manifest["spec"]["template"]["spec"]["containers"][0]
        assert "livenessProbe" in container

    def test_deployment_has_readiness_probe(self):
        container = self.manifest["spec"]["template"]["spec"]["containers"][0]
        assert "readinessProbe" in container

    def test_deployment_prometheus_annotations(self):
        annotations = self.manifest["spec"]["template"]["metadata"]["annotations"]
        assert annotations.get("prometheus.io/scrape") == "true"

    def test_deployment_namespace_set(self):
        assert self.manifest["metadata"]["namespace"] == "observability-poc"


class TestServiceManifest:
    """Tests for service.yaml."""

    def setup_method(self):
        self.manifest = load_manifest("service.yaml")

    def test_service_kind(self):
        assert self.manifest["kind"] == "Service"

    def test_service_has_selector(self):
        assert "selector" in self.manifest["spec"]

    def test_service_exposes_port_80(self):
        ports = self.manifest["spec"]["ports"]
        port_numbers = [p["port"] for p in ports]
        assert 80 in port_numbers


class TestHPAManifest:
    """Tests for hpa.yaml."""

    def setup_method(self):
        self.manifest = load_manifest("hpa.yaml")

    def test_hpa_kind(self):
        assert self.manifest["kind"] == "HorizontalPodAutoscaler"

    def test_hpa_min_replicas(self):
        assert self.manifest["spec"]["minReplicas"] >= 2

    def test_hpa_max_replicas(self):
        assert self.manifest["spec"]["maxReplicas"] <= 10

    def test_hpa_has_cpu_metric(self):
        metrics = self.manifest["spec"]["metrics"]
        metric_types = [m["type"] for m in metrics]
        assert "Resource" in metric_types

    def test_hpa_references_deployment(self):
        target = self.manifest["spec"]["scaleTargetRef"]
        assert target["kind"] == "Deployment"
