terraform {
  required_version = ">= 1.6.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

provider "azurerm" {
  features {
    resource_group {
      prevent_deletion_if_contains_resources = false
    }
  }
}

locals {
  name_suffix = lower(random_string.suffix.result)
}

resource "random_string" "suffix" {
  length  = 6
  upper   = false
  special = false
}

resource "azurerm_resource_group" "rg" {
  name     = "rg-${var.project_name}-${local.name_suffix}"
  location = var.location
}

resource "azurerm_storage_account" "storage" {
  name                     = "st${var.project_name}${local.name_suffix}"
  resource_group_name      = azurerm_resource_group.rg.name
  location                 = azurerm_resource_group.rg.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
}

resource "azurerm_storage_container" "input_pdf" {
  name                  = "input-pdf"
  storage_account_id    = azurerm_storage_account.storage.id
  container_access_type = "private"

  depends_on = [
    azurerm_storage_account.storage
  ]
}

resource "azurerm_storage_container" "output_json" {
  name                  = "output-json"
  storage_account_id    = azurerm_storage_account.storage.id
  container_access_type = "private"

  depends_on = [
    azurerm_storage_account.storage
  ]
}

resource "azurerm_service_plan" "plan" {
  name                = "asp-${var.project_name}-${local.name_suffix}"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  os_type             = "Linux"
  sku_name            = "Y1"
}

resource "azurerm_linux_function_app" "function" {
  name                = "func-${var.project_name}-${local.name_suffix}"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location

  service_plan_id            = azurerm_service_plan.plan.id
  storage_account_name       = azurerm_storage_account.storage.name
  storage_account_access_key = azurerm_storage_account.storage.primary_access_key

  site_config {
    application_stack {
      python_version = "3.11"
    }
  }

  app_settings = {
    AzureWebJobsStorage                  = azurerm_storage_account.storage.primary_connection_string
    FUNCTIONS_WORKER_RUNTIME             = "python"
    DOCUMENT_INTELLIGENCE_ENDPOINT       = azurerm_cognitive_account.docintel.endpoint
    DOCUMENT_INTELLIGENCE_KEY            = azurerm_cognitive_account.docintel.primary_access_key
    INPUT_CONTAINER_NAME                 = azurerm_storage_container.input_pdf.name
    OUTPUT_CONTAINER_NAME                = azurerm_storage_container.output_json.name
  }
}

resource "azurerm_cognitive_account" "docintel" {
  name                = "di-${var.project_name}-${local.name_suffix}"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name

  kind     = "FormRecognizer"
  sku_name = "F0"
}