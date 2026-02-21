# 📧 Email Notifications Setup Guide

## Overview

The ACC to Braze Migration Tool now includes automated email notifications for batch job completion and failure alerts.

## Features

✅ **Job Completion Emails**: Receive beautiful HTML emails when batch jobs complete
✅ **Failure Alerts**: Get notified immediately when jobs fail
✅ **Detailed Statistics**: Email includes success/failure counts and timestamps
✅ **Professional Templates**: Branded HTML email templates
✅ **Resend Integration**: Reliable email delivery with 99.9% uptime

## Email Service: Resend

We use [Resend](https://resend.com) for email delivery:
- **Free Tier**: 100 emails/day, 3,000/month
- **Paid Plans**: Start at $20/month for 50,000 emails
- **Features**: High deliverability, detailed analytics, webhooks
- **API**: Simple REST API with official SDKs

## Setup Instructions

### 1. Get Resend API Key

1. Go to [resend.com](https://resend.com) and sign up
2. Navigate to **API Keys** section
3. Click **Create API Key**
4. Copy your API key (starts with `re_`)

### 2. Configure in Application

#### Via Web UI:
1. Go to **Configuration** page
2. Scroll to **Email Notifications** section
3. Enter your email address in **Notification Email**
4. Paste your Resend API key in **Resend API Key**
5. Click **Save Configuration**

#### Via Environment Variables:
```bash
# Add to /app/backend/.env
RESEND_API_KEY=re_xxxxxxxxxxxxxxxx
NOTIFICATION_FROM_EMAIL=noreply@yourdomain.com  # Optional, defaults to noreply@accbraze.com
```

#### Via API:
```bash
curl -X POST https://your-app.com/api/config \
  -H "Content-Type: application/json" \
  -d '{
    "notification_email": "your-email@company.com",
    "resend_api_key": "re_xxxxxxxxxxxxxxxx"
  }'
```

### 3. Verify Domain (Production)

For production use, verify your sending domain:

1. Go to Resend Dashboard → **Domains**
2. Click **Add Domain**
3. Enter your domain (e.g., `yourdomain.com`)
4. Add DNS records as shown
5. Wait for verification (usually 5-10 minutes)
6. Update `NOTIFICATION_FROM_EMAIL` to use your domain

## Email Templates

### Success Email
![Success Email](docs/email-success.png)

Includes:
- ✅ Job name and status
- 📊 Success/failure statistics
- ⏰ Start and completion timestamps
- 🔗 Link to view job details

### Failure Email
![Failure Email](docs/email-failure.png)

Includes:
- ❌ Job name and failure status
- 🚨 Error message
- 📊 Partial completion statistics
- 🔗 Link to troubleshoot

## Testing Email Notifications

### Test via UI:
1. Go to **Batch Jobs** page
2. Create a new batch job with 1-2 templates
3. Select **Immediate** execution
4. Submit job
5. Check your email inbox (~30 seconds after completion)

### Test via API:
```bash
# Create test batch job
curl -X POST https://your-app.com/api/batch-jobs \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Email Notification",
    "template_ids": ["tpl_001"],
    "schedule_type": "immediate",
    "auto_upload": false
  }'
```

## Email Notification Flow

```
Batch Job Created
      ↓
  Job Running
      ↓
Job Completes/Fails
      ↓
Email Service Called
      ↓
 Resend API Request
      ↓
Email Delivered 📧
```

## Customization

### Custom Email Template

Edit `/app/backend/email_service.py` to customize:

```python
def _generate_success_email(self, job_data: Dict) -> str:
    # Customize HTML template here
    return """
    <!DOCTYPE html>
    <html>
    <!-- Your custom HTML -->
    </html>
    """
```

### Custom From Email

Set custom sender:
```bash
NOTIFICATION_FROM_EMAIL=migrations@yourdomain.com
```

### Multiple Recipients

Modify `send_job_completion_email()` in `email_service.py`:
```python
"to": [
    recipient_email,
    "manager@company.com",
    "team@company.com"
]
```

## Monitoring & Logs

### View Email Logs:
```bash
# Backend logs
tail -f /var/log/supervisor/backend.*.log | grep "Email"

# Check sent emails in Resend Dashboard
# Visit: https://resend.com/emails
```

### Common Log Messages:
- ✅ `Email sent successfully to user@example.com: re_...`
- ⚠️ `No notification email configured for job job_xxx`
- ❌ `Failed to send email: Invalid API key`

## Troubleshooting

### Email Not Received

1. **Check Configuration**:
   ```bash
   curl https://your-app.com/api/config
   # Verify notification_email is set
   ```

2. **Check API Key**:
   - Ensure key starts with `re_`
   - Verify key is active in Resend dashboard
   - Check key hasn't expired

3. **Check Spam Folder**:
   - Emails might be filtered
   - Whitelist sender domain

4. **Check Resend Dashboard**:
   - Go to resend.com/emails
   - View delivery status
   - Check bounce/spam reports

### Error: "Invalid API Key"
- Verify API key in configuration
- Regenerate key in Resend dashboard
- Check for extra spaces in key

### Error: "Domain not verified"
- Using custom domain without verification
- Either verify domain or use default
- See "Verify Domain" section above

### Emails Go to Spam
- Verify your sending domain
- Add SPF, DKIM, DMARC records
- Warm up domain with gradual sending
- Use professional email content

## Production Best Practices

1. **Use Custom Domain**:
   - Verify your domain in Resend
   - Use branded sender email
   - Improves deliverability

2. **Monitor Email Quota**:
   - Track daily/monthly usage
   - Set up billing alerts
   - Upgrade plan if needed

3. **Handle Failures**:
   - Log all email attempts
   - Implement retry logic for failures
   - Monitor bounce rates

4. **Test Regularly**:
   - Send test emails weekly
   - Verify all templates render correctly
   - Check links work

5. **Compliance**:
   - Add unsubscribe link (if applicable)
   - Include company address
   - Follow CAN-SPAM Act requirements

## API Reference

### Email Service Methods

```python
from email_service import EmailNotificationService

# Initialize
email_service = EmailNotificationService()

# Send job completion email
email_service.send_job_completion_email(
    job_data={
        'name': 'Migration Job',
        'status': 'completed',
        'total_templates': 10,
        'completed_templates': 9,
        'failed_templates': 1,
        'created_at': datetime.now(),
        'completed_at': datetime.now()
    },
    recipient_email='user@example.com'
)
```

## Cost Estimation

### Resend Pricing:
- **Free**: 3,000 emails/month
- **Pro**: $20/month for 50,000 emails
- **Scale**: Custom pricing for higher volumes

### Typical Usage:
- 100 batch jobs/month = 100 emails
- Well within free tier for most users
- Cost-effective even at scale

## Alternative Email Providers

While we use Resend, you can integrate others:

1. **SendGrid**: Popular, generous free tier
2. **Mailgun**: Developer-friendly
3. **AWS SES**: Very low cost
4. **Postmark**: Excellent deliverability

To switch providers, modify `email_service.py`.

## Support

For email-related issues:
- 📖 Resend Documentation: https://resend.com/docs
- 💬 Resend Support: support@resend.com
- 🐛 Report Issues: GitHub Issues

---

**Setup Time**: 5 minutes
**Cost**: Free for most users (3,000 emails/month)
**Deliverability**: 99.9%
