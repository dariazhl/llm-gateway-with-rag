provider "azurerm" {
  features {}
}

resource "azurerm_resource_group" "rg" {
  name     = "openwebui-rg"
  location = "westeurope"
}

resource "azurerm_cognitive_account" "aoai" {
  name                = "openwebui-aoai"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  kind                = "OpenAI"
  sku_name            = "S0"
}

resource "azurerm_cognitive_deployment" "model" {
  name                 = "gpt-4.1"
  cognitive_account_id = azurerm_cognitive_account.aoai.id

  model {
    format  = "OpenAI"
    name    = "gpt-4.1"
    version = "1"
  }

  scale {
    type = "Standard"
  }
}