terraform {
  required_version = ">= 1.5.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.110"
    }
    azuread = {
      source  = "hashicorp/azuread"
      version = "~> 2.53"
    }
  }

  backend "azurerm" {
    resource_group_name  = "rg-terraform-state"
    storage_account_name = "stterraformstate"
    container_name       = "tfstate"
    key                  = "aks-observability-poc.terraform.tfstate"
  }
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy = false
    }
    resource_group {
      prevent_deletion_if_contains_resources = false
    }
  }
}

# Resource Group
resource "azurerm_resource_group" "main" {
  name     = "rg-aks-observability-poc"
  location = var.location

  tags = local.common_tags
}

# AKS Cluster
module "aks" {
  source = "./modules/aks"

  resource_group_name = azurerm_resource_group.main.name
  location            = var.location
  cluster_name        = "aks-observability-poc"
  dns_prefix          = "aksobspoc"
  kubernetes_version  = var.kubernetes_version
  node_count          = var.aks_node_count
  vm_size             = var.aks_vm_size
  environment         = var.environment

  depends_on = [azurerm_resource_group.main]
}

# Azure Key Vault
module "keyvault" {
  source = "./modules/keyvault"

  resource_group_name      = azurerm_resource_group.main.name
  location                 = var.location
  key_vault_name           = "kv-aks-obs-poc"
  aks_kubelet_identity_id  = module.aks.kubelet_identity_object_id
  environment              = var.environment

  depends_on = [module.aks]
}

# Azure PostgreSQL Flexible Server
module "postgresql" {
  source = "./modules/postgresql"

  resource_group_name = azurerm_resource_group.main.name
  location            = var.location
  server_name         = "psql-aks-obs-poc"
  database_name       = "appdb"
  admin_username      = var.postgres_admin_username
  admin_password      = var.postgres_admin_password
  sku_name            = var.postgres_sku_name
  environment         = var.environment

  depends_on = [azurerm_resource_group.main]
}

# Azure Cache for Redis
module "redis" {
  source = "./modules/redis"

  resource_group_name = azurerm_resource_group.main.name
  location            = var.location
  redis_name          = "redis-aks-obs-poc"
  capacity            = var.redis_capacity
  family              = var.redis_family
  sku_name            = var.redis_sku_name
  environment         = var.environment

  depends_on = [azurerm_resource_group.main]
}

# Store Redis connection string in Key Vault
resource "azurerm_key_vault_secret" "redis_password" {
  name         = "redis-password"
  value        = module.redis.primary_access_key
  key_vault_id = module.keyvault.key_vault_id

  depends_on = [module.keyvault, module.redis]
}

resource "azurerm_key_vault_secret" "redis_host" {
  name         = "redis-host"
  value        = module.redis.hostname
  key_vault_id = module.keyvault.key_vault_id

  depends_on = [module.keyvault, module.redis]
}

# Store PostgreSQL connection info in Key Vault
resource "azurerm_key_vault_secret" "postgres_password" {
  name         = "postgres-password"
  value        = var.postgres_admin_password
  key_vault_id = module.keyvault.key_vault_id

  depends_on = [module.keyvault]
}

resource "azurerm_key_vault_secret" "postgres_host" {
  name         = "postgres-host"
  value        = module.postgresql.fqdn
  key_vault_id = module.keyvault.key_vault_id

  depends_on = [module.keyvault, module.postgresql]
}

locals {
  common_tags = {
    environment = var.environment
    project     = "aks-observability-poc"
    managed_by  = "terraform"
    owner       = "platform-team"
  }
}
