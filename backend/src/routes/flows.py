from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid
from ..database import get_db
from ..models import User, Workspace, Flow, Run
from ..schemas import FlowCreate, FlowUpdate, FlowResponse, RunCreate, RunResponse
from ..auth import get_current_user
from ..worker import task_queue

router = APIRouter(prefix="/flows", tags=["flows"])

@router.get("/workspace/{workspace_id}", response_model=List[FlowResponse])
def list_flows(
    workspace_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all flows in a workspace."""
    # Verify workspace belongs to user
    workspace = db.query(Workspace).filter(
        Workspace.id == workspace_id,
        Workspace.user_id == current_user.id
    ).first()
    
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )
    
    flows = db.query(Flow).filter(Flow.workspace_id == workspace_id).all()
    return flows

@router.post("/workspace/{workspace_id}", response_model=FlowResponse)
async def create_flow(
    workspace_id: int,
    flow_data: FlowCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new flow."""
    # Verify workspace belongs to user
    workspace = db.query(Workspace).filter(
        Workspace.id == workspace_id,
        Workspace.user_id == current_user.id
    ).first()
    
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )
    
    # Check if flow has webhook trigger
    webhook_id = None
    nodes = flow_data.flow_data.get("nodes", [])
    for node in nodes:
        if node.get("type") == "webhook":
            webhook_id = str(uuid.uuid4())
            break
    
    # Create flow
    flow = Flow(
        name=flow_data.name,
        description=flow_data.description,
        workspace_id=workspace_id,
        flow_data=flow_data.flow_data,
        is_active=flow_data.is_active,
        webhook_id=webhook_id
    )
    db.add(flow)
    db.commit()
    db.refresh(flow)
    
    return flow

@router.get("/{flow_id}", response_model=FlowResponse)
def get_flow(
    flow_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a flow by ID."""
    flow = db.query(Flow).join(Workspace).filter(
        Flow.id == flow_id,
        Workspace.user_id == current_user.id
    ).first()
    
    if not flow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flow not found"
        )
    
    return flow

@router.put("/{flow_id}", response_model=FlowResponse)
async def update_flow(
    flow_id: int,
    flow_data: FlowUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a flow."""
    flow = db.query(Flow).join(Workspace).filter(
        Flow.id == flow_id,
        Workspace.user_id == current_user.id
    ).first()
    
    if not flow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flow not found"
        )
    
    # Update fields
    if flow_data.name is not None:
        flow.name = flow_data.name
    if flow_data.description is not None:
        flow.description = flow_data.description
    if flow_data.flow_data is not None:
        flow.flow_data = flow_data.flow_data
        
        # Update webhook_id if needed
        nodes = flow_data.flow_data.get("nodes", [])
        has_webhook = any(node.get("type") == "webhook" for node in nodes)
        if has_webhook and not flow.webhook_id:
            flow.webhook_id = str(uuid.uuid4())
        elif not has_webhook:
            flow.webhook_id = None
    
    if flow_data.is_active is not None:
        flow.is_active = flow_data.is_active
    
    db.commit()
    db.refresh(flow)
    
    return flow

@router.delete("/{flow_id}")
def delete_flow(
    flow_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a flow."""
    flow = db.query(Flow).join(Workspace).filter(
        Flow.id == flow_id,
        Workspace.user_id == current_user.id
    ).first()
    
    if not flow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flow not found"
        )
    
    db.delete(flow)
    db.commit()
    
    return {"message": "Flow deleted"}

@router.post("/{flow_id}/run", response_model=RunResponse)
async def run_flow(
    flow_id: int,
    run_data: RunCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Manually run a flow."""
    flow = db.query(Flow).join(Workspace).filter(
        Flow.id == flow_id,
        Workspace.user_id == current_user.id
    ).first()
    
    if not flow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flow not found"
        )
    
    if not flow.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Flow is not active"
        )
    
    # Create run record
    run = Run(
        flow_id=flow_id,
        status="running",
        trigger_type=run_data.trigger_type,
        trigger_data=run_data.trigger_data
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    
    # Enqueue execution task
    await task_queue.enqueue("execute_flow", {
        "flow_id": flow_id,
        "flow_data": flow.flow_data,
        "trigger_data": run_data.trigger_data or {},
        "run_id": run.id
    })
    
    return run

@router.get("/{flow_id}/runs", response_model=List[RunResponse])
def list_runs(
    flow_id: int,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List runs for a flow."""
    flow = db.query(Flow).join(Workspace).filter(
        Flow.id == flow_id,
        Workspace.user_id == current_user.id
    ).first()
    
    if not flow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flow not found"
        )
    
    runs = db.query(Run).filter(Run.flow_id == flow_id).order_by(Run.started_at.desc()).limit(limit).all()
    return runs
