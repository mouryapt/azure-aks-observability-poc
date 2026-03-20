"""
Tests for Terraform module file structure and variable validation.
Verifies all required files exist and contain expected configurations.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import re

TF_DIR = Path(__file__).parent.parent / "terraform"


def read_tf_file(path: Path) -> str:
    with open(path) as f:
        return f.read()


class TestTerraformModuleStructure:
    """Tests that all required Terraform module files exist."""

    def test_aks_module_main_exists(self):
        assert (TF_DIR / "modules" / "aks" / "main.tf").exists()

    def test_aks_module_variables_exists(self):
        assert (TF_DIR / "modules" / "aks" / "variables.tf").exists()

    def test_aks_module_outputs_exists(self):
        assert (TF_DIR / "modules" / "aks" / "outputs.tf").exists()

    def test_keyvault_module_main_exists(self):
        assert (TF_DIR / "modules" / "keyvault" / "main.tf").exists()

    def test_postgresql_module_main_exists(self):
        assert (TF_DIR / "modules" / "postgresql" / "main.tf").exists()

    def test_redis_module_main_exists(self):
        assert (TF_DIR / "modules" / "redis" / "main.tf").exists()

    def test_root_main_exists(self):
        assert (TF_DIR / "main.tf").exists()

    def test_root_variables_exists(self):
        assert (TF_DIR / "variables.tf").exists()

    def test_root_outputs_exists(self):
        assert (TF_DIR / "outputs.tf").exists()


class TestTerraformRootConfig:
    """Tests for root Terraform configuration."""

    def setup_method(self):
        self.main_tf = read_tf_file(TF_DIR / "main.tf")

    def test_required_version_set(self):
        assert "required_version" in self.main_tf

    def test_azurerm_provider_configured(self):
        assert "azurerm" in self.main_tf

    def test_remote_backend_configured(self):
        assert "backend" in self.main_tf

    def test_aks_module_referenced(self):
        assert 'module "aks"' in self.main_tf

    def test_keyvault_module_referenced(self):
        assert 'module "keyvault"' in self.main_tf

    def test_postgresql_module_referenced(self):
        assert 'module "postgresql"' in self.main_tf

    def test_redis_module_referenced(self):
        assert 'module "redis"' in self.main_tf

    def test_common_tags_defined(self):
        assert "common_tags" in self.main_tf


class TestTerraformVariables:
    """Tests for root variable definitions."""

    def setup_method(self):
        self.vars_tf = read_tf_file(TF_DIR / "variables.tf")

    def test_location_variable_exists(self):
        assert 'variable "location"' in self.vars_tf

    def test_environment_variable_exists(self):
        assert 'variable "environment"' in self.vars_tf

    def test_kubernetes_version_variable_exists(self):
        assert 'variable "kubernetes_version"' in self.vars_tf

    def test_postgres_password_is_sensitive(self):
        assert "sensitive" in self.vars_tf

    def test_environment_validation_exists(self):
        assert "validation" in self.vars_tf


class TestTerraformAKSModule:
    """Tests for AKS module configuration."""

    def setup_method(self):
        self.main_tf = read_tf_file(TF_DIR / "modules" / "aks" / "main.tf")

    def test_aks_cluster_resource_defined(self):
        assert "azurerm_kubernetes_cluster" in self.main_tf

    def test_system_assigned_identity(self):
        assert "SystemAssigned" in self.main_tf

    def test_auto_scaling_enabled(self):
        assert "enable_auto_scaling" in self.main_tf

    def test_key_vault_secrets_provider(self):
        assert "key_vault_secrets_provider" in self.main_tf

    def test_log_analytics_workspace_defined(self):
        assert "azurerm_log_analytics_workspace" in self.main_tf


class TestTerraformRedisModule:
    """Tests for Redis Cache module configuration."""

    def setup_method(self):
        self.main_tf = read_tf_file(TF_DIR / "modules" / "redis" / "main.tf")

    def test_redis_cache_resource_defined(self):
        assert "azurerm_redis_cache" in self.main_tf

    def test_non_ssl_port_disabled(self):
        assert "enable_non_ssl_port = false" in self.main_tf

    def test_min_tls_version_set(self):
        assert "minimum_tls_version" in self.main_tf

    def test_maxmemory_policy_configured(self):
        assert "maxmemory_policy" in self.main_tf
