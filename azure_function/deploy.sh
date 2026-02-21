#!/bin/bash

# Azure Functions Deployment Script
# Deploy ACC to Braze converter as serverless function

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}ACC to Braze Azure Function Deployment${NC}"
echo "========================================"
echo ""

# Configuration
RESOURCE_GROUP="acc-braze-rg"
STORAGE_ACCOUNT="accbrazestorage$RANDOM"
FUNCTION_APP="acc-braze-converter"
LOCATION="eastus"
RUNTIME="python"
RUNTIME_VERSION="3.11"

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo -e "${RED}Error: Azure CLI is not installed${NC}"
    echo "Install from: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
    exit 1
fi

# Check if logged in
az account show &> /dev/null
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}Not logged in to Azure. Logging in...${NC}"
    az login
fi

echo -e "${GREEN}Step 1: Creating Resource Group${NC}"
az group create \
  --name $RESOURCE_GROUP \
  --location $LOCATION \
  --output table

echo ""
echo -e "${GREEN}Step 2: Creating Storage Account${NC}"
az storage account create \
  --name $STORAGE_ACCOUNT \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION \
  --sku Standard_LRS \
  --output table

echo ""
echo -e "${GREEN}Step 3: Creating Function App${NC}"
az functionapp create \
  --resource-group $RESOURCE_GROUP \
  --consumption-plan-location $LOCATION \
  --runtime $RUNTIME \
  --runtime-version $RUNTIME_VERSION \
  --functions-version 4 \
  --name $FUNCTION_APP \
  --storage-account $STORAGE_ACCOUNT \
  --os-type Linux \
  --output table

echo ""
echo -e "${GREEN}Step 4: Deploying Function Code${NC}"
cd /app/azure_function

# Check if Azure Functions Core Tools is installed
if ! command -v func &> /dev/null; then
    echo -e "${YELLOW}Warning: Azure Functions Core Tools not installed${NC}"
    echo "Install from: https://docs.microsoft.com/en-us/azure/azure-functions/functions-run-local"
    echo ""
    echo "Skipping deployment. To deploy manually:"
    echo "  cd /app/azure_function"
    echo "  func azure functionapp publish $FUNCTION_APP"
    exit 0
fi

func azure functionapp publish $FUNCTION_APP

echo ""
echo -e "${GREEN}Step 5: Getting Function URL${NC}"
FUNCTION_URL=$(az functionapp function show \
  --resource-group $RESOURCE_GROUP \
  --name $FUNCTION_APP \
  --function-name convert \
  --query "invokeUrlTemplate" \
  --output tsv)

FUNCTION_KEY=$(az functionapp keys list \
  --resource-group $RESOURCE_GROUP \
  --name $FUNCTION_APP \
  --query "functionKeys.default" \
  --output tsv)

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Resource Group: $RESOURCE_GROUP"
echo "Function App: $FUNCTION_APP"
echo "Location: $LOCATION"
echo ""
echo "Function Endpoints:"
echo "  - Convert: $FUNCTION_URL?code=$FUNCTION_KEY"
echo "  - Batch Convert: ${FUNCTION_URL/convert/batch-convert}?code=$FUNCTION_KEY"
echo "  - Health: ${FUNCTION_URL/convert/health}?code=$FUNCTION_KEY"
echo ""
echo "Test the function:"
echo "  curl -X POST '$FUNCTION_URL?code=$FUNCTION_KEY' \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"content\": \"<%= recipient.firstName %>\"}'"
echo ""
echo "Monitor logs:"
echo "  az monitor app-insights component show \\"
echo "    --app $FUNCTION_APP \\"
echo "    --resource-group $RESOURCE_GROUP"
echo ""
echo -e "${YELLOW}Note: Save your function key securely!${NC}"
