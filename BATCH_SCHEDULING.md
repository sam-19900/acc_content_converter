# Batch Scheduling & Azure Functions Deployment

## New Features Added

### 1. Batch Job Scheduling

Schedule large-scale template migrations with flexible scheduling options.

#### Features:
- **Immediate Execution**: Run batch jobs instantly
- **Scheduled Jobs**: Schedule for specific date/time
- **Recurring Jobs**: Use cron expressions for periodic migrations
- **Auto-upload**: Optionally upload to Braze after conversion
- **Progress Tracking**: Real-time progress monitoring
- **Job History**: Complete audit trail of all batch jobs

#### API Endpoints:

**Create Batch Job**
```bash
POST /api/batch-jobs
{
  "name": "Weekly Migration",
  "template_ids": ["tpl_001", "tpl_002"],
  "schedule_type": "recurring",
  "cron_expression": "0 0 * * 0",
  "auto_upload": true
}
```

**List All Jobs**
```bash
GET /api/batch-jobs
```

**Get Job Status**
```bash
GET /api/batch-jobs/{job_id}
```

**Cancel Job**
```bash
DELETE /api/batch-jobs/{job_id}
```

#### Schedule Types:

1. **Immediate**: Runs as soon as created
2. **Scheduled**: One-time execution at specified datetime
3. **Recurring**: Repeats based on cron expression

#### Cron Expression Examples:

- `0 0 * * *` - Daily at midnight
- `0 0 * * 0` - Weekly on Sunday at midnight
- `0 0 1 * *` - Monthly on the 1st at midnight
- `0 */6 * * *` - Every 6 hours
- `30 2 * * 1-5` - Weekdays at 2:30 AM

### 2. Azure Functions Deployment

Serverless conversion processing with auto-scaling and pay-per-use pricing.

#### Deployment Steps:

**Quick Deploy:**
```bash
cd /app/azure_function
chmod +x deploy.sh
./deploy.sh
```

**Manual Deploy:**
```bash
# 1. Login to Azure
az login

# 2. Create Resource Group
az group create --name acc-braze-rg --location eastus

# 3. Create Storage Account
az storage account create \
  --name accbrazestorage \
  --resource-group acc-braze-rg \
  --location eastus \
  --sku Standard_LRS

# 4. Create Function App
az functionapp create \
  --resource-group acc-braze-rg \
  --consumption-plan-location eastus \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --name acc-braze-converter \
  --storage-account accbrazestorage \
  --os-type Linux

# 5. Deploy Code
cd /app/azure_function
func azure functionapp publish acc-braze-converter
```

#### Azure Function Endpoints:

1. **Convert Single Template**
   - Endpoint: `/api/convert`
   - Method: POST
   - Body: `{"content": "<ACC HTML>"}`

2. **Batch Convert**
   - Endpoint: `/api/batch-convert`
   - Method: POST
   - Body: `{"templates": [{"id": "...", "content": "..."}]}`

3. **Health Check**
   - Endpoint: `/api/health`
   - Method: GET

#### Testing Azure Function:

```bash
# Get function URL and key
FUNCTION_URL="https://acc-braze-converter.azurewebsites.net/api/convert"
FUNCTION_KEY="your-function-key"

# Test conversion
curl -X POST "$FUNCTION_URL?code=$FUNCTION_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "<h1>Hello <%= recipient.firstName %></h1>"
  }'
```

#### Azure Function Benefits:

- **Auto-scaling**: Handles 1 to 1000+ requests automatically
- **Cost-effective**: Pay only for execution time
- **High availability**: 99.95% SLA
- **Global deployment**: Deploy to multiple regions
- **Monitoring**: Built-in Application Insights
- **Security**: API key authentication included

### 3. UI Enhancements

#### Batch Jobs Page:
- Visual job status with icons (pending, running, completed, failed)
- Real-time progress bars for running jobs
- Job creation modal with template selection
- Schedule configuration (immediate, scheduled, recurring)
- Auto-upload toggle for seamless workflow

#### Navigation:
- New "Batch Jobs" menu item in sidebar
- Dedicated route: `/batch-jobs`

### 4. Backend Improvements

#### Job Scheduler:
- APScheduler integration for reliable scheduling
- Background task execution
- Job queue management
- Progress tracking and status updates
- Error handling and retry logic

#### Database Collections:
- `batch_jobs`: Store job configuration and status
- `migrations`: Enhanced with job_id references

## Architecture

```
┌─────────────────┐
│   React UI      │
│  (Batch Jobs)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────────┐
│  FastAPI        │──────▶│  APScheduler     │
│  Backend        │      │  (Job Scheduler) │
└────────┬────────┘      └──────────────────┘
         │
         ├──────────────┐
         │              │
         ▼              ▼
┌─────────────────┐  ┌──────────────────┐
│   MongoDB       │  │ Azure Functions  │
│  (Job Storage)  │  │  (Serverless)    │
└─────────────────┘  └──────────────────┘
```

## Production Considerations

### Batch Processing:
1. **Job Limits**: Set maximum concurrent jobs to prevent overload
2. **Retry Logic**: Implement exponential backoff for failed conversions
3. **Monitoring**: Set up alerts for failed jobs
4. **Cleanup**: Archive completed jobs after 30 days

### Azure Functions:
1. **Rate Limiting**: Configure function app quotas
2. **Timeout**: Default 5 minutes (configurable up to 10 minutes)
3. **Memory**: Default 1.5GB (configurable)
4. **Cold Start**: First request may take 2-3 seconds
5. **Scaling**: Max 200 instances on consumption plan

### Security:
1. **API Keys**: Rotate function keys regularly
2. **CORS**: Configure allowed origins
3. **Authentication**: Add Azure AD integration for production
4. **Secrets**: Store sensitive data in Key Vault

## Monitoring & Logs

### View Job Logs:
```bash
# Backend logs
tail -f /var/log/supervisor/backend.*.log | grep "Batch"

# MongoDB query
db.batch_jobs.find({status: "failed"})
```

### Azure Function Logs:
```bash
# Stream logs
func azure functionapp logstream acc-braze-converter

# Query Application Insights
az monitor app-insights query \
  --app acc-braze-converter \
  --analytics-query "requests | where timestamp > ago(1h)"
```

## Cost Estimation

### Azure Functions (Consumption Plan):
- **Free tier**: 1M executions/month + 400,000 GB-s
- **Beyond free**: $0.20 per million executions
- **Example**: 10,000 conversions/day = ~$0.60/month

### MongoDB Atlas:
- **Free tier**: 512MB storage
- **Shared M2**: $9/month (2GB)
- **Dedicated M10**: $57/month (10GB)

## Next Steps

1. **Real API Integration**: Replace mocks with actual ACC/Braze APIs
2. **Error Recovery**: Add automatic retry for failed templates
3. **Notifications**: Email alerts for completed/failed jobs
4. **Template Validation**: Pre-conversion syntax checking
5. **Webhook Support**: Trigger conversions from external systems
6. **Multi-region**: Deploy functions to multiple Azure regions
7. **Performance**: Add Redis caching for frequently accessed templates

## Support

For issues or questions:
- Backend logs: `/var/log/supervisor/backend.*.log`
- Azure Function logs: Azure Portal → Function App → Monitor
- MongoDB: Check `batch_jobs` collection for job status
