"""
Tests for Prometheus, Grafana, and Alertmanager configurations.
Validates alert rules, dashboard structure, and routing configuration.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import yaml
import json

OBS_DIR = Path(__file__).parent.parent / "observability"


class TestPrometheusAlertRules:
    """Tests for Prometheus alert rules configuration."""

    def setup_method(self):
        with open(OBS_DIR / "prometheus" / "alert-rules.yaml") as f:
            self.config = yaml.safe_load(f)
        # Extract the inner YAML from the ConfigMap data field
        self.rules = yaml.safe_load(
            self.config["data"]["alert-rules.yaml"]
        )

    def test_has_alert_groups(self):
        assert "groups" in self.rules
        assert len(self.rules["groups"]) > 0

    def test_application_alerts_group_exists(self):
        group_names = [g["name"] for g in self.rules["groups"]]
        assert "aks-application-alerts" in group_names

    def test_node_alerts_group_exists(self):
        group_names = [g["name"] for g in self.rules["groups"]]
        assert "aks-node-alerts" in group_names

    def test_pod_restart_alert_exists(self):
        app_group = next(g for g in self.rules["groups"] if g["name"] == "aks-application-alerts")
        alert_names = [r["alert"] for r in app_group["rules"]]
        assert "PodHighRestartRate" in alert_names

    def test_pod_not_ready_alert_exists(self):
        app_group = next(g for g in self.rules["groups"] if g["name"] == "aks-application-alerts")
        alert_names = [r["alert"] for r in app_group["rules"]]
        assert "PodNotReady" in alert_names

    def test_redis_alert_exists(self):
        azure_group = next(g for g in self.rules["groups"] if g["name"] == "azure-service-alerts")
        alert_names = [r["alert"] for r in azure_group["rules"]]
        assert "RedisHighMemoryUsage" in alert_names

    def test_postgres_alert_exists(self):
        azure_group = next(g for g in self.rules["groups"] if g["name"] == "azure-service-alerts")
        alert_names = [r["alert"] for r in azure_group["rules"]]
        assert "PostgreSQLConnectionSaturation" in alert_names

    def test_all_alerts_have_severity_label(self):
        for group in self.rules["groups"]:
            for rule in group["rules"]:
                assert "severity" in rule["labels"], f"Alert {rule['alert']} missing severity label"

    def test_all_alerts_have_description_annotation(self):
        for group in self.rules["groups"]:
            for rule in group["rules"]:
                assert "description" in rule["annotations"], f"Alert {rule['alert']} missing description"


class TestGrafanaDashboard:
    """Tests for Grafana dashboard JSON structure."""

    def setup_method(self):
        with open(OBS_DIR / "grafana" / "dashboard.json") as f:
            self.dashboard = json.load(f)

    def test_dashboard_has_title(self):
        assert "title" in self.dashboard

    def test_dashboard_has_uid(self):
        assert "uid" in self.dashboard

    def test_dashboard_has_panels(self):
        assert "panels" in self.dashboard
        assert len(self.dashboard["panels"]) > 0

    def test_dashboard_has_time_range(self):
        assert "time" in self.dashboard
        assert "from" in self.dashboard["time"]
        assert "to" in self.dashboard["time"]

    def test_dashboard_has_tags(self):
        assert "tags" in self.dashboard
        assert "aks" in self.dashboard["tags"]

    def test_dashboard_has_refresh_interval(self):
        assert "refresh" in self.dashboard

    def test_all_panels_have_titles(self):
        for panel in self.dashboard["panels"]:
            assert "title" in panel, f"Panel id={panel.get('id')} missing title"

    def test_pod_availability_panel_exists(self):
        titles = [p["title"] for p in self.dashboard["panels"]]
        assert "Pod Availability" in titles


class TestAlertmanagerConfig:
    """Tests for Alertmanager routing configuration."""

    def setup_method(self):
        with open(OBS_DIR / "alertmanager" / "alertmanager.yaml") as f:
            self.config = yaml.safe_load(f)
        self.am_config = yaml.safe_load(
            self.config["data"]["alertmanager.yml"]
        )

    def test_has_route_section(self):
        assert "route" in self.am_config

    def test_has_receivers(self):
        assert "receivers" in self.am_config
        assert len(self.am_config["receivers"]) > 0

    def test_slack_receiver_configured(self):
        receiver_names = [r["name"] for r in self.am_config["receivers"]]
        assert "platform-team-slack" in receiver_names

    def test_pagerduty_receiver_configured(self):
        receiver_names = [r["name"] for r in self.am_config["receivers"]]
        assert "pagerduty-critical" in receiver_names

    def test_route_has_group_by(self):
        assert "group_by" in self.am_config["route"]

    def test_inhibit_rules_exist(self):
        assert "inhibit_rules" in self.am_config
        assert len(self.am_config["inhibit_rules"]) > 0
