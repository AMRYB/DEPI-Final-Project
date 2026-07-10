param location string = resourceGroup().location
param projectName string = 'depi-eurosat'
param environment string = 'dev'

var suffix = uniqueString(resourceGroup().id, projectName, environment)
var storageName = toLower('st${replace(projectName, '-', '')}${environment}${suffix}')
var adfName = 'adf-${projectName}-${environment}'
var keyVaultName = 'kv-${projectName}-${environment}-${suffix}'
var synapseName = 'syn-${projectName}-${environment}-${suffix}'

resource storage 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: take(storageName, 24)
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    isHnsEnabled: true
    minimumTlsVersion: 'TLS1_2'
  }
}

resource rawFs 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-01-01' = {
  name: '${storage.name}/default/raw'
}

resource bronzeFs 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-01-01' = {
  name: '${storage.name}/default/bronze'
}

resource silverFs 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-01-01' = {
  name: '${storage.name}/default/silver'
}

resource goldFs 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-01-01' = {
  name: '${storage.name}/default/gold'
}

resource dataFactory 'Microsoft.DataFactory/factories@2018-06-01' = {
  name: adfName
  location: location
  identity: {
    type: 'SystemAssigned'
  }
}

resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: take(keyVaultName, 24)
  location: location
  properties: {
    tenantId: subscription().tenantId
    sku: {
      family: 'A'
      name: 'standard'
    }
    enableRbacAuthorization: true
  }
}

resource synapseWorkspace 'Microsoft.Synapse/workspaces@2021-06-01' = {
  name: take(synapseName, 50)
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    defaultDataLakeStorage: {
      accountUrl: 'https://${storage.name}.dfs.core.windows.net'
      filesystem: 'gold'
    }
    sqlAdministratorLogin: 'sqladminuser'
    sqlAdministratorLoginPassword: 'ReplaceWithKeyVaultSecret123!'
  }
}

output storageAccountName string = storage.name
output dataFactoryName string = dataFactory.name
output synapseWorkspaceName string = synapseWorkspace.name
output keyVaultName string = keyVault.name
