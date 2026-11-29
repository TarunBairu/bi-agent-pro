from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class AgentExecutionEvent(BaseModel):
    agent_name: str
    task: str
    status: str  # pending, running, completed, failed
    duration_seconds: float = 0.0
    input_summary: Optional[str] = None
    output_summary: Optional[str] = None
    error_message: Optional[str] = None
    timestamp: Optional[str] = None

class SharedWorkflowState(BaseModel):
    workflow_id: str
    dataset_id: str
    original_dataset: Optional[Dict[str, Any]] = None
    profile_report: Optional[Dict[str, Any]] = None
    cleaned_dataset: Optional[Dict[str, Any]] = None
    cleaning_report: Optional[Dict[str, Any]] = None
    analysis_results: Optional[Dict[str, Any]] = None
    dashboard_data: Optional[Dict[str, Any]] = None
    business_insights: List[Dict[str, Any]] = []
    workflow_status: str = "pending"  # pending, running, completed, failed
    current_agent: Optional[str] = None
    error_message: Optional[str] = None
    agent_execution_history: List[AgentExecutionEvent] = []
    user_goal: Optional[str] = None
    supervisor_plan: Optional[Dict[str, Any]] = None
    supervisor_synthesis: Optional[Dict[str, Any]] = None

class WorkflowStartInput(BaseModel):
    dataset_id: str = Field(..., description="Unique dataset identifier to process")
    cleaning_mode: str = Field("auto", description="'auto' or 'manual'")
    manual_cleaning_operations: Optional[List[Dict[str, Any]]] = None
    target_metric: Optional[str] = None
    dimension: Optional[str] = None

class SupervisedWorkflowInput(BaseModel):
    dataset_id: str = Field(..., description="Unique dataset identifier to process")
    goal: str = Field(..., description="High-level analytical objective or directive for the LLM Supervisor")
    cleaning_mode: Optional[str] = Field("auto", description="'auto' or 'manual'")
    manual_cleaning_operations: Optional[List[Dict[str, Any]]] = None
    target_metric: Optional[str] = None
    dimension: Optional[str] = None

class WorkflowStatusOutput(BaseModel):
    workflow_id: str
    dataset_id: str
    workflow_status: str
    current_agent: Optional[str]
    total_duration_seconds: float = 0.0
    state: SharedWorkflowState
    status: str = "success"
    message: Optional[str] = None
    error: Optional[str] = None
