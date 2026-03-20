output "aks_cluster_name" {
  description = "Name of the AKS cluster"
  value       = module.aks.cluster_name
}

output "aks_resource_group" {
  description = "Resource group containing the AKS cluster"
  value       = azurerm_resource_group.main.name
}

output "key_vault_name" {
  description = "Name of the Azure Key Vault"
  value       = module.keyvault.key_vault_name
}

output "key_vault_uri" {
  description = "URI of the Azure Key Vault"
  value       = module.keyvault.key_vault_uri
}

output "postgresql_fqdn" {
  description = "FQDN of the PostgreSQL Flexible Server"
  value       = module.postgresql.fqdn
}

output "redis_hostname" {
  description = "Hostname of Azure Cache for Redis"
  value       = module.redis.hostname
}

output "redis_ssl_port" {
  description = "SSL port for Azure Cache for Redis"
  value       = module.redis.ssl_port
}

output "aks_kubelet_identity" {
  description = "Object ID of the AKS kubelet managed identity"
  value       = module.aks.kubelet_identity_object_id
  sensitive   = false
}
