output "resource_group_name" {
  value = azurerm_resource_group.rg.name
}

output "storage_account_name" {
  value = azurerm_storage_account.storage.name
}

output "function_app_name" {
  value = azurerm_linux_function_app.function.name
}

output "document_intelligence_endpoint" {
  value = azurerm_cognitive_account.docintel.endpoint
}

output "input_container" {
  value = azurerm_storage_container.input_pdf.name
}

output "output_container" {
  value = azurerm_storage_container.output_json.name
}