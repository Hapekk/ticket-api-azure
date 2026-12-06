terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 5.0"
    }
  }
}

provider "azurerm" {
  features {}
  subscription_id = "1a2d779a-5f84-43f8-9aa7-863025e48613"
}

resource "azurerm_resource_group" "main" {
  name     = "rg-ticket-api"
  location = "francecentral"
}
resource "azurerm_container_registry" "acr" {
  name                = "acrticketapimf1"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  sku                 = "Basic"
}

