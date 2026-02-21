# Azure Functions - ACC to Braze Converter

## Overview

Serverless Azure Functions for converting Adobe Campaign Classic templates to Braze LIQUID syntax.

## Functions

### 1. `/api/convert` (POST)
Convert a single template from ACC to LIQUID.

**Request:**
```json
{
  "content": "<%= recipient.firstName %> <%= recipient.lastName %>"
}
```

**Response:**
```json
{
  "success": true,
  "converted": "{{ ${first_name} }} {{ ${last_name} }}",
  "changes_count": 2,
  "log": [...]
}
```

### 2. `/api/batch-convert` (POST)
Batch convert multiple templates.

**Request:**
```json
{
  "templates": [
    {"id": "tpl_001", "content": "..."},
    {"id": "tpl_002", "content": "..."}
  ]
}
```

**Response:**
```json
{
  "success": true,
  "total": 2,
  "successful": 2,
  "failed": 0,
  "results": [...]
}
```

### 3. `/api/health` (GET)
Health check endpoint.

## Deployment

### Prerequisites
- Azure CLI installed
- Azure Functions Core Tools
- Python 3.11

### Deploy to Azure

```bash
# Login to Azure
az login

# Create resource group
az group create --name acc-braze-rg --location eastus

# Create storage account
az storage account create \
  --name accbrazestorage \
  --resource-group acc-braze-rg \
  --location eastus \
  --sku Standard_LRS

# Create Function App
az functionapp create \
  --resource-group acc-braze-rg \
  --consumption-plan-location eastus \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --name acc-braze-converter \
  --storage-account accbrazestorage \
  --os-type Linux

# Deploy function
cd /app/azure_function
func azure functionapp publish acc-braze-converter
```

### Local Testing

```bash
cd /app/azure_function
func start
```

Test with curl:
```bash
curl -X POST http://localhost:7071/api/convert \
  -H "Content-Type: application/json" \
  -d '{"content": "<%= recipient.firstName %>"}'
```

## Configuration

Set environment variables in Azure Portal:
- Application Settings → New application setting

## Monitoring

View logs in Azure Portal:
- Function App → Monitor → Logs
- Application Insights for detailed telemetry

## Security

- Function uses `AuthLevel.FUNCTION` - requires function key in request
- Get function key: Azure Portal → Function App → App keys
- Add key to requests: `?code=YOUR_FUNCTION_KEY`

## Pricing

Consumption Plan pricing:
- First 1 million executions free per month
- $0.20 per million executions after
- Pay only for execution time
