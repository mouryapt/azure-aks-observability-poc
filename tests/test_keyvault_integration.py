"""
Tests for Azure Key Vault integration patterns.
Validates SecretProviderClass manifest and Key Vault CSI driver configuration.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import yaml

K8S_DIR = Path(__file__).parent.parent / "k8s"
TF_DIR = Path(__file__).parent.parent / "terraform"


class TestSecretProviderClassManifest:
    """Tests for Azure Key Vault CSI driver SecretProviderClass."""

    def setup_method(self):
        with open(K8S_DIR / "secret-provider.yaml") as f:
            self.manifest = yaml.safe_load(f)

    def test_secret_provider_kind(self):
        assert self.manifest["kind"] == "SecretProviderClass"

    def test_azure_provider_configured(self):
        assert self.manifest["spec"]["provider"] == "azure"

    def test_uses_managed_identity(self):
        params = self.manifest["spec"]["parameters"]
        assert params.get("useVMManagedIdentity") == "true"

    def test_redis_password_secret_configured(self):
        objects_yaml = self.manifest["spec"]["parameters"]["objects"]
        assert "redis-password" in objects_yaml

    def test_postgres_password_secret_configured(self):
        objects_yaml = self.manifest["spec"]["parameters"]["objects"]
        assert "postgres-password" in objects_yaml

    def test_redis_host_secret_configured(self):
        objects_yaml = self.manifest["spec"]["parameters"]["objects"]
        assert "redis-host" in objects_yaml

    def test_postgres_host_secret_configured(self):
        objects_yaml = self.manifest["spec"]["parameters"]["objects"]
        assert "postgres-host" in objects_yaml

    def test_secret_objects_creates_k8s_secret(self):
        secret_objects = self.manifest["spec"]["secretObjects"]
        assert len(secret_objects) > 0
        assert secret_objects[0]["type"] == "Opaque"

    def test_k8s_secret_named_app_secrets(self):
        secret_objects = self.manifest["spec"]["secretObjects"]
        names = [s["secretName"] for s in secret_objects]
        assert "app-secrets" in names


class TestKeyVaultTerraformModule:
    """Tests for Key Vault Terraform module."""

    def setup_method(self):
        with open(TF_DIR / "modules" / "keyvault" / "main.tf") as f:
            self.content = f.read()

    def test_key_vault_resource_defined(self):
        assert "azurerm_key_vault" in self.content

    def test_aks_kubelet_identity_has_access(self):
        assert "aks_kubelet_identity_id" in self.content

    def test_access_policy_get_list_permissions(self):
        assert '"Get"' in self.content
        assert '"List"' in self.content

    def test_soft_delete_retention_set(self):
        assert "soft_delete_retention_days" in self.content


class TestDeploymentUsesKeyVault:
    """Tests that deployment.yaml correctly references Key Vault secrets."""

    def setup_method(self):
        with open(K8S_DIR / "deployment.yaml") as f:
            self.manifest = yaml.safe_load(f)

    def test_deployment_uses_secret_key_ref(self):
        container = self.manifest["spec"]["template"]["spec"]["containers"][0]
        env_sources = [e for e in container["env"] if "secretKeyRef" in e.get("valueFrom", {})]
        assert len(env_sources) > 0

    def test_deployment_mounts_secrets_store_volume(self):
        volumes = self.manifest["spec"]["template"]["spec"]["volumes"]
        vol_names = [v["name"] for v in volumes]
        assert "secrets-store" in vol_names

    def test_csi_driver_used(self):
        volumes = self.manifest["spec"]["template"]["spec"]["volumes"]
        secrets_vol = next(v for v in volumes if v["name"] == "secrets-store")
        assert secrets_vol["csi"]["driver"] == "secrets-store.csi.k8s.io"
