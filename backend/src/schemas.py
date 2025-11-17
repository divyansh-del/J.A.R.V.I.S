from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

# User schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

# Workspace schemas
class WorkspaceCreate(BaseModel):
    name: str

class WorkspaceResponse(BaseModel):
    id: int
    name: str
    user_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Flow schemas
class FlowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    flow_data: Dict[str, Any]
    is_active: bool = True

class FlowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    flow_data: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

class FlowResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    workspace_id: int
    flow_data: Dict[str, Any]
    is_active: bool
    webhook_id: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Run schemas
class RunCreate(BaseModel):
    trigger_type: str
    trigger_data: Optional[Dict[str, Any]] = None

class RunResponse(BaseModel):
    id: int
    flow_id: int
    status: str
    trigger_type: str
    trigger_data: Optional[Dict[str, Any]]
    execution_log: Optional[Dict[str, Any]]
    error_message: Optional[str]
    retry_count: int
    started_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True

# AI schemas
class AIGenerateFlowRequest(BaseModel):
    prompt: str
    workspace_id: int

class AIExplainFlowRequest(BaseModel):
    flow_data: Dict[str, Any]
