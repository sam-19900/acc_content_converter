from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.date import DateTrigger
from datetime import datetime, timezone
from pymongo import MongoClient
from bson import ObjectId
import os
from converter import ACCToLiquidConverter
from email_service import EmailNotificationService

class BatchJobScheduler:
    def __init__(self, mongo_url, db_name):
        self.scheduler = BackgroundScheduler()
        self.converter = ACCToLiquidConverter()
        self.email_service = EmailNotificationService()
        
        # MongoDB connection
        client = MongoClient(mongo_url)
        db = client[db_name]
        self.jobs_collection = db['batch_jobs']
        self.templates_collection = db['templates']
        self.migrations_collection = db['migrations']
        self.configs_collection = db['configs']
        
    def start(self):
        """Start the scheduler"""
        if not self.scheduler.running:
            self.scheduler.start()
            print("Batch scheduler started")
    
    def shutdown(self):
        """Shutdown the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            print("Batch scheduler stopped")
    
    def create_batch_job(self, job_data):
        """
        Create a new batch job.
        job_data should contain:
        - name: Job name
        - template_ids: List of template IDs to convert
        - schedule_type: 'immediate', 'scheduled', 'recurring'
        - schedule_time: datetime for scheduled jobs
        - cron_expression: for recurring jobs
        - auto_upload: boolean to auto-upload after conversion
        """
        job_id = f"job_{ObjectId()}"
        
        job_record = {
            'id': job_id,
            'name': job_data.get('name', 'Unnamed Job'),
            'template_ids': job_data.get('template_ids', []),
            'schedule_type': job_data.get('schedule_type', 'immediate'),
            'schedule_time': job_data.get('schedule_time'),
            'cron_expression': job_data.get('cron_expression'),
            'auto_upload': job_data.get('auto_upload', False),
            'status': 'pending',
            'progress': 0,
            'total_templates': len(job_data.get('template_ids', [])),
            'completed_templates': 0,
            'failed_templates': 0,
            'created_at': datetime.now(timezone.utc),
            'started_at': None,
            'completed_at': None,
            'error_message': None
        }
        
        # Insert job record
        self.jobs_collection.insert_one(job_record)
        
        # Schedule the job
        schedule_type = job_data.get('schedule_type', 'immediate')
        
        if schedule_type == 'immediate':
            # Run immediately
            self.scheduler.add_job(
                self.execute_batch_job,
                args=[job_id],
                id=job_id
            )
        elif schedule_type == 'scheduled':
            # Run at specific time
            schedule_time = job_data.get('schedule_time')
            if schedule_time:
                trigger = DateTrigger(run_date=schedule_time)
                self.scheduler.add_job(
                    self.execute_batch_job,
                    trigger=trigger,
                    args=[job_id],
                    id=job_id
                )
        elif schedule_type == 'recurring':
            # Recurring job with cron expression
            cron_expression = job_data.get('cron_expression', '0 0 * * *')  # Default: daily at midnight
            # Parse cron: minute hour day month day_of_week
            cron_parts = cron_expression.split()
            if len(cron_parts) == 5:
                trigger = CronTrigger(
                    minute=cron_parts[0],
                    hour=cron_parts[1],
                    day=cron_parts[2],
                    month=cron_parts[3],
                    day_of_week=cron_parts[4]
                )
                self.scheduler.add_job(
                    self.execute_batch_job,
                    trigger=trigger,
                    args=[job_id],
                    id=job_id
                )
        
        return job_id
    
    def execute_batch_job(self, job_id):
        """
        Execute a batch conversion job.
        """
        print(f"Executing batch job: {job_id}")
        
        # Get job details
        job = self.jobs_collection.find_one({'id': job_id})
        if not job:
            print(f"Job {job_id} not found")
            return
        
        # Update job status to running
        self.jobs_collection.update_one(
            {'id': job_id},
            {
                '$set': {
                    'status': 'running',
                    'started_at': datetime.now(timezone.utc)
                }
            }
        )
        
        template_ids = job['template_ids']
        auto_upload = job.get('auto_upload', False)
        completed = 0
        failed = 0
        
        try:
            for template_id in template_ids:
                try:
                    # Get template
                    template = self.templates_collection.find_one({'id': template_id})
                    if not template:
                        failed += 1
                        continue
                    
                    # Convert template
                    result = self.converter.convert(template['content'])
                    
                    # Update template
                    self.templates_collection.update_one(
                        {'id': template_id},
                        {
                            '$set': {
                                'converted_content': result['converted'],
                                'conversion_log': result['log'],
                                'status': 'converted' if not auto_upload else 'uploaded',
                                'updated_at': datetime.now(timezone.utc)
                            }
                        }
                    )
                    
                    # Log migration
                    migration_log = {
                        'id': f"mig_{ObjectId()}",
                        'job_id': job_id,
                        'template_id': template_id,
                        'template_name': template['name'],
                        'action': 'batch_convert',
                        'changes_count': result['changes_count'],
                        'timestamp': datetime.now(timezone.utc),
                        'status': 'success'
                    }
                    self.migrations_collection.insert_one(migration_log)
                    
                    # Mock upload to Braze if auto_upload is enabled
                    if auto_upload:
                        braze_block_id = f"braze_{ObjectId()}"
                        self.templates_collection.update_one(
                            {'id': template_id},
                            {
                                '$set': {
                                    'braze_block_id': braze_block_id,
                                    'uploaded_at': datetime.now(timezone.utc)
                                }
                            }
                        )
                    
                    completed += 1
                    
                    # Update progress
                    progress = int((completed / len(template_ids)) * 100)
                    self.jobs_collection.update_one(
                        {'id': job_id},
                        {
                            '$set': {
                                'progress': progress,
                                'completed_templates': completed,
                                'failed_templates': failed
                            }
                        }
                    )
                    
                except Exception as e:
                    print(f"Error converting template {template_id}: {str(e)}")
                    failed += 1
            
            # Mark job as completed
            self.jobs_collection.update_one(
                {'id': job_id},
                {
                    '$set': {
                        'status': 'completed',
                        'progress': 100,
                        'completed_templates': completed,
                        'failed_templates': failed,
                        'completed_at': datetime.now(timezone.utc)
                    }
                }
            )
            
            # Send email notification
            self._send_notification(job_id, 'completed')
            
            print(f"Batch job {job_id} completed: {completed} success, {failed} failed")
            
        except Exception as e:
            # Mark job as failed
            self.jobs_collection.update_one(
                {'id': job_id},
                {
                    '$set': {
                        'status': 'failed',
                        'error_message': str(e),
                        'completed_at': datetime.now(timezone.utc)
                    }
                }
            )
            
            # Send failure notification
            self._send_notification(job_id, 'failed')
            
            print(f"Batch job {job_id} failed: {str(e)}")
    
    def cancel_job(self, job_id):
        """Cancel a scheduled job"""
        try:
            self.scheduler.remove_job(job_id)
            self.jobs_collection.update_one(
                {'id': job_id},
                {'$set': {'status': 'cancelled'}}
            )
            return True
        except Exception as e:
            print(f"Error cancelling job {job_id}: {str(e)}")
            return False
    
    def get_job_status(self, job_id):
        """Get status of a batch job"""
        return self.jobs_collection.find_one({'id': job_id}, {'_id': 0})
    
    def list_jobs(self, limit=50):
        """List all batch jobs"""
        return list(
            self.jobs_collection.find({}, {'_id': 0})
            .sort('created_at', -1)
            .limit(limit)
        )
    
    def _send_notification(self, job_id, status):
        """Send email notification for job completion"""
        try:
            # Get job details
            job = self.jobs_collection.find_one({'id': job_id})
            if not job:
                return
            
            # Get notification email from config
            config = self.configs_collection.find_one({'type': 'api_config'})
            notification_email = config.get('notification_email') if config else None
            
            if not notification_email:
                print(f"No notification email configured for job {job_id}")
                return
            
            # Send email
            self.email_service.send_job_completion_email(job, notification_email)
            
        except Exception as e:
            print(f"Error sending notification for job {job_id}: {str(e)}")
