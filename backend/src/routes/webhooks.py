from fastapi import APIRouter, Request, HTTPException, status
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models import Flow, Run
from ..worker import task_queue

router = APIRouter(prefix="/webhook", tags=["webhooks"])

@router.post("/{webhook_id}")
@router.get("/{webhook_id}")
async def webhook_trigger(webhook_id: str, request: Request):
    """Handle webhook triggers."""
    db = SessionLocal()
    
    try:
        # Find flow by webhook_id
        flow = db.query(Flow).filter(Flow.webhook_id == webhook_id).first()
        
        if not flow:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Webhook not found"
            )
        
        if not flow.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Flow is not active"
            )
        
        # Get request data
        headers = dict(request.headers)
        query = dict(request.query_params)
        
        try:
            body = await request.json()
        except:
            body = {}
        
        trigger_data = {
            "headers": headers,
            "query": query,
            "body": body,
            "method": request.method
        }
        
        # Create run record
        run = Run(
            flow_id=flow.id,
            status="running",
            trigger_type="webhook",
            trigger_data=trigger_data
        )
        db.add(run)
        db.commit()
        db.refresh(run)
        
        # Enqueue execution task
        await task_queue.enqueue("execute_flow", {
            "flow_id": flow.id,
            "flow_data": flow.flow_data,
            "trigger_data": trigger_data,
            "run_id": run.id
        })
        
        return {
            "success": True,
            "message": "Webhook received and flow execution started",
            "run_id": run.id
        }
        
    finally:
        db.close()
