import resend
import os
from typing import Dict, Optional
from datetime import datetime

class EmailNotificationService:
    """
    Email notification service for batch job completion.
    Uses Resend API for reliable email delivery.
    """
    
    def __init__(self):
        self.api_key = os.environ.get('RESEND_API_KEY', '')
        self.from_email = os.environ.get('NOTIFICATION_FROM_EMAIL', 'noreply@accbraze.com')
        self.enabled = bool(self.api_key)
        
        if self.enabled:
            resend.api_key = self.api_key
    
    def send_job_completion_email(self, job_data: Dict, recipient_email: str) -> bool:
        """
        Send email notification when batch job completes.
        
        Args:
            job_data: Dictionary containing job details
            recipient_email: Email address to send notification to
        
        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.enabled:
            print("Email notifications disabled: No RESEND_API_KEY configured")
            return False
        
        try:
            status = job_data.get('status', 'unknown')
            job_name = job_data.get('name', 'Unnamed Job')
            
            if status == 'completed':
                subject = f"✅ Batch Job Completed: {job_name}"
                html_content = self._generate_success_email(job_data)
            elif status == 'failed':
                subject = f"❌ Batch Job Failed: {job_name}"
                html_content = self._generate_failure_email(job_data)
            else:
                return False
            
            # Send email via Resend
            params = {
                "from": self.from_email,
                "to": [recipient_email],
                "subject": subject,
                "html": html_content
            }
            
            email = resend.Emails.send(params)
            print(f"Email sent successfully to {recipient_email}: {email['id']}")
            return True
            
        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False
    
    def _generate_success_email(self, job_data: Dict) -> str:
        """Generate HTML email for successful job completion"""
        job_name = job_data.get('name', 'Unnamed Job')
        total = job_data.get('total_templates', 0)
        completed = job_data.get('completed_templates', 0)
        failed = job_data.get('failed_templates', 0)
        created_at = self._format_datetime(job_data.get('created_at'))
        completed_at = self._format_datetime(job_data.get('completed_at'))
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Arial', sans-serif; background: #f8f9fc; margin: 0; padding: 20px; }}
                .container {{ max-width: 600px; margin: 0 auto; background: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
                .header {{ background: #10B981; color: white; padding: 30px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 24px; }}
                .content {{ padding: 30px; }}
                .stats {{ background: #f1f5f9; padding: 20px; border-radius: 8px; margin: 20px 0; }}
                .stat-row {{ display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #e2e8f0; }}
                .stat-row:last-child {{ border-bottom: none; }}
                .stat-label {{ color: #64748b; font-weight: 500; }}
                .stat-value {{ color: #18181b; font-weight: 700; }}
                .success {{ color: #10B981; }}
                .failed {{ color: #EF4444; }}
                .footer {{ background: #f8f9fc; padding: 20px; text-align: center; color: #64748b; font-size: 12px; }}
                .button {{ display: inline-block; background: #18181B; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>✅ Batch Job Completed</h1>
                </div>
                <div class="content">
                    <h2>{job_name}</h2>
                    <p>Your batch conversion job has completed successfully!</p>
                    
                    <div class="stats">
                        <div class="stat-row">
                            <span class="stat-label">Total Templates:</span>
                            <span class="stat-value">{total}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Successfully Converted:</span>
                            <span class="stat-value success">{completed}</span>
                        </div>
                        {f'<div class="stat-row"><span class="stat-label">Failed:</span><span class="stat-value failed">{failed}</span></div>' if failed > 0 else ''}
                        <div class="stat-row">
                            <span class="stat-label">Started:</span>
                            <span class="stat-value">{created_at}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Completed:</span>
                            <span class="stat-value">{completed_at}</span>
                        </div>
                    </div>
                    
                    <p style="color: #64748b;">All converted templates are now available in your dashboard.</p>
                    
                    <center>
                        <a href="https://scriptlet-bridge.preview.emergentagent.com/batch-jobs" class="button">View Job Details</a>
                    </center>
                </div>
                <div class="footer">
                    <p>ACC to Braze Migration Tool</p>
                    <p>This is an automated notification. Please do not reply to this email.</p>
                </div>
            </div>
        </body>
        </html>
        """
    
    def _generate_failure_email(self, job_data: Dict) -> str:
        """Generate HTML email for failed job"""
        job_name = job_data.get('name', 'Unnamed Job')
        total = job_data.get('total_templates', 0)
        completed = job_data.get('completed_templates', 0)
        failed = job_data.get('failed_templates', 0)
        error_message = job_data.get('error_message', 'Unknown error')
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Arial', sans-serif; background: #f8f9fc; margin: 0; padding: 20px; }}
                .container {{ max-width: 600px; margin: 0 auto; background: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
                .header {{ background: #EF4444; color: white; padding: 30px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 24px; }}
                .content {{ padding: 30px; }}
                .error-box {{ background: #FEE2E2; border: 1px solid #EF4444; padding: 15px; border-radius: 6px; margin: 20px 0; }}
                .error-box p {{ margin: 0; color: #991B1B; }}
                .stats {{ background: #f1f5f9; padding: 20px; border-radius: 8px; margin: 20px 0; }}
                .stat-row {{ display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #e2e8f0; }}
                .stat-row:last-child {{ border-bottom: none; }}
                .stat-label {{ color: #64748b; font-weight: 500; }}
                .stat-value {{ color: #18181b; font-weight: 700; }}
                .footer {{ background: #f8f9fc; padding: 20px; text-align: center; color: #64748b; font-size: 12px; }}
                .button {{ display: inline-block; background: #18181B; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>❌ Batch Job Failed</h1>
                </div>
                <div class="content">
                    <h2>{job_name}</h2>
                    <p>Your batch conversion job encountered an error and could not be completed.</p>
                    
                    <div class="error-box">
                        <p><strong>Error:</strong> {error_message}</p>
                    </div>
                    
                    <div class="stats">
                        <div class="stat-row">
                            <span class="stat-label">Total Templates:</span>
                            <span class="stat-value">{total}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Successfully Converted:</span>
                            <span class="stat-value">{completed}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Failed:</span>
                            <span class="stat-value">{failed}</span>
                        </div>
                    </div>
                    
                    <p style="color: #64748b;">Please check the error message and try again. Contact support if the issue persists.</p>
                    
                    <center>
                        <a href="https://scriptlet-bridge.preview.emergentagent.com/batch-jobs" class="button">View Job Details</a>
                    </center>
                </div>
                <div class="footer">
                    <p>ACC to Braze Migration Tool</p>
                    <p>This is an automated notification. Please do not reply to this email.</p>
                </div>
            </div>
        </body>
        </html>
        """
    
    def _format_datetime(self, dt) -> str:
        """Format datetime for display"""
        if isinstance(dt, str):
            try:
                dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
            except:
                return dt
        
        if isinstance(dt, datetime):
            return dt.strftime('%B %d, %Y at %I:%M %p')
        
        return 'N/A'
