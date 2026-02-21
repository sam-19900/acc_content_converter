from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from pymongo import MongoClient
from bson import ObjectId
import os
from converter import ACCToLiquidConverter, create_sample_acc_templates
from scheduler import BatchJobScheduler

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB connection
MONGO_URL = os.environ.get('MONGO_URL')
DB_NAME = os.environ.get('DB_NAME', 'acc_braze_migration')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]

# Collections
templates_collection = db['templates']
configs_collection = db['configs']
migrations_collection = db['migrations']

# Initialize converter and scheduler
converter = ACCToLiquidConverter()
batch_scheduler = BatchJobScheduler(MONGO_URL, DB_NAME)

# Start scheduler on app startup
@app.on_event("startup")
async def startup_event():
    batch_scheduler.start()

@app.on_event("shutdown")
async def shutdown_event():
    batch_scheduler.shutdown()

# Pydantic models
class Template(BaseModel):
    name: str
    description: Optional[str] = ""
    content: str
    source: str = "acc"  # acc or manual
    status: str = "pending"  # pending, converted, uploaded
    converted_content: Optional[str] = None
    conversion_log: Optional[List[Dict]] = []
    created_at: Optional[datetime] = None

class Config(BaseModel):
    acc_endpoint: Optional[str] = ""
    acc_client_id: Optional[str] = ""
    acc_client_secret: Optional[str] = ""
    braze_api_key: Optional[str] = ""
    braze_rest_endpoint: Optional[str] = ""
    notification_email: Optional[str] = ""
    resend_api_key: Optional[str] = ""

class ConvertRequest(BaseModel):
    template_id: str

class UploadRequest(BaseModel):
    template_id: str

class BulkConvertRequest(BaseModel):
    template_ids: List[str]

class BatchJobRequest(BaseModel):
    name: str
    template_ids: List[str]
    schedule_type: str = "immediate"  # immediate, scheduled, recurring
    schedule_time: Optional[datetime] = None
    cron_expression: Optional[str] = None
    auto_upload: bool = False

# API Routes
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "ACC to Braze Migration Tool"}

@app.get("/api/templates")
async def get_templates():
    """Get all templates"""
    templates = list(templates_collection.find({}, {"_id": 0}))
    return {"templates": templates, "count": len(templates)}

@app.get("/api/templates/{template_id}")
async def get_template(template_id: str):
    """Get single template by ID"""
    template = templates_collection.find_one({"id": template_id}, {"_id": 0})
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template

@app.post("/api/templates")
async def create_template(template: Template):
    """Create a new template"""
    template_dict = template.dict()
    template_dict['id'] = f"tpl_{ObjectId()}"
    template_dict['created_at'] = datetime.now(timezone.utc)
    template_dict['updated_at'] = datetime.now(timezone.utc)
    
    templates_collection.insert_one(template_dict)
    
    return {"message": "Template created", "id": template_dict['id']}

@app.delete("/api/templates/{template_id}")
async def delete_template(template_id: str):
    """Delete a template"""
    result = templates_collection.delete_one({"id": template_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Template not found")
    return {"message": "Template deleted"}

@app.post("/api/acc/export")
async def export_from_acc():
    """
    Mock: Export templates from Adobe Campaign Classic.
    In production, this would call ACC API.
    """
    # Create sample templates
    sample_templates = create_sample_acc_templates()
    
    # Store in database
    for template in sample_templates:
        template['created_at'] = datetime.now(timezone.utc)
        template['updated_at'] = datetime.now(timezone.utc)
        template['source'] = 'acc'
        template['status'] = 'pending'
        
        # Check if template already exists
        existing = templates_collection.find_one({"id": template['id']})
        if not existing:
            templates_collection.insert_one(template)
    
    return {
        "message": "Templates exported from ACC",
        "count": len(sample_templates),
        "templates": [{
            "id": t['id'],
            "name": t['name']
        } for t in sample_templates]
    }

@app.post("/api/convert")
async def convert_template(request: ConvertRequest):
    """
    Convert a single template from ACC to LIQUID syntax.
    """
    template = templates_collection.find_one({"id": request.template_id})
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Perform conversion
    result = converter.convert(template['content'])
    
    # Update template in database
    templates_collection.update_one(
        {"id": request.template_id},
        {
            "$set": {
                "converted_content": result['converted'],
                "conversion_log": result['log'],
                "status": "converted",
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    
    # Log migration
    migration_log = {
        "id": f"mig_{ObjectId()}",
        "template_id": request.template_id,
        "template_name": template['name'],
        "action": "convert",
        "changes_count": result['changes_count'],
        "timestamp": datetime.now(timezone.utc),
        "status": "success"
    }
    migrations_collection.insert_one(migration_log)
    
    return {
        "message": "Template converted successfully",
        "template_id": request.template_id,
        "changes_count": result['changes_count'],
        "converted_content": result['converted'],
        "log": result['log']
    }

@app.post("/api/convert/bulk")
async def convert_bulk(request: BulkConvertRequest):
    """
    Convert multiple templates at once.
    """
    results = []
    
    for template_id in request.template_ids:
        try:
            result = await convert_template(ConvertRequest(template_id=template_id))
            results.append({
                "template_id": template_id,
                "status": "success",
                "changes_count": result['changes_count']
            })
        except Exception as e:
            results.append({
                "template_id": template_id,
                "status": "failed",
                "error": str(e)
            })
    
    return {
        "message": "Bulk conversion completed",
        "results": results
    }

@app.post("/api/braze/upload")
async def upload_to_braze(request: UploadRequest):
    """
    Mock: Upload converted template to Braze.
    In production, this would call Braze API.
    """
    template = templates_collection.find_one({"id": request.template_id})
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    if not template.get('converted_content'):
        raise HTTPException(
            status_code=400,
            detail="Template not converted yet. Convert it first."
        )
    
    # Mock Braze upload - in production, call Braze API
    braze_block_id = f"braze_{ObjectId()}"
    
    # Update template status
    templates_collection.update_one(
        {"id": request.template_id},
        {
            "$set": {
                "status": "uploaded",
                "braze_block_id": braze_block_id,
                "uploaded_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )
    
    # Log migration
    migration_log = {
        "id": f"mig_{ObjectId()}",
        "template_id": request.template_id,
        "template_name": template['name'],
        "action": "upload",
        "braze_block_id": braze_block_id,
        "timestamp": datetime.now(timezone.utc),
        "status": "success"
    }
    migrations_collection.insert_one(migration_log)
    
    return {
        "message": "Template uploaded to Braze successfully",
        "template_id": request.template_id,
        "braze_block_id": braze_block_id
    }

@app.get("/api/config")
async def get_config():
    """Get API configuration"""
    config = configs_collection.find_one({"type": "api_config"}, {"_id": 0})
    if not config:
        # Return empty config
        return {
            "acc_endpoint": "",
            "acc_client_id": "",
            "braze_api_key": "",
            "braze_rest_endpoint": ""
        }
    
    # Mask sensitive data
    if config.get('acc_client_secret'):
        config['acc_client_secret'] = '****'
    if config.get('braze_api_key'):
        config['braze_api_key'] = config['braze_api_key'][:8] + '****'
    
    return config

@app.post("/api/config")
async def update_config(config: Config):
    """Update API configuration"""
    config_dict = config.dict()
    config_dict['type'] = 'api_config'
    config_dict['updated_at'] = datetime.now(timezone.utc)
    
    configs_collection.update_one(
        {"type": "api_config"},
        {"$set": config_dict},
        upsert=True
    )
    
    return {"message": "Configuration updated successfully"}

@app.get("/api/migrations")
async def get_migrations():
    """Get migration history"""
    migrations = list(
        migrations_collection.find({}, {"_id": 0})
        .sort("timestamp", -1)
        .limit(50)
    )
    return {"migrations": migrations, "count": len(migrations)}

@app.get("/api/stats")
async def get_stats():
    """Get dashboard statistics"""
    total_templates = templates_collection.count_documents({})
    pending = templates_collection.count_documents({"status": "pending"})
    converted = templates_collection.count_documents({"status": "converted"})
    uploaded = templates_collection.count_documents({"status": "uploaded"})
    total_migrations = migrations_collection.count_documents({})
    
    return {
        "total_templates": total_templates,
        "pending": pending,
        "converted": converted,
        "uploaded": uploaded,
        "total_migrations": total_migrations
    }

# Batch Job Endpoints
@app.post("/api/batch-jobs")
async def create_batch_job(request: BatchJobRequest):
    """Create a new batch conversion job"""
    try:
        job_data = request.dict()
        job_id = batch_scheduler.create_batch_job(job_data)
        
        return {
            "message": "Batch job created successfully",
            "job_id": job_id,
            "status": "scheduled"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/batch-jobs")
async def list_batch_jobs():
    """List all batch jobs"""
    jobs = batch_scheduler.list_jobs()
    return {"jobs": jobs, "count": len(jobs)}

@app.get("/api/batch-jobs/{job_id}")
async def get_batch_job(job_id: str):
    """Get status of a specific batch job"""
    job = batch_scheduler.get_job_status(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@app.delete("/api/batch-jobs/{job_id}")
async def cancel_batch_job(job_id: str):
    """Cancel a scheduled batch job"""
    success = batch_scheduler.cancel_job(job_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to cancel job")
    return {"message": "Job cancelled successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
