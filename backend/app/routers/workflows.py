from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, Body, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db, WorkflowModel, DatasetModel
from app.agents.orchestrator_agent import OrchestratorAgent
from app.services.workflow_service import workflow_service
from app.schemas.orchestrator_schema import WorkflowStartInput

router = APIRouter(prefix="/workflow", tags=["Orchestrator Workflow"])
orchestrator = OrchestratorAgent()

@router.post("/start/{dataset_id}")
def start_workflow(
    dataset_id: str,
    payload: Dict[str, Any] = Body(default={}),
    db: Session = Depends(get_db)
):
    """
    Coordinates all 5 specialized agents end-to-end via OrchestratorAgent.
    """
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    cleaning_mode = payload.get("cleaning_mode", "auto")
    manual_ops = payload.get("manual_cleaning_operations")
    target_metric = payload.get("target_metric")
    dimension = payload.get("dimension")

    result = orchestrator.run_full_workflow(
        dataset_id=dataset_id,
        cleaning_mode=cleaning_mode,
        manual_cleaning_operations=manual_ops,
        target_metric=target_metric,
        dimension=dimension
    )

    return result

@router.post("/supervised/{dataset_id}")
def start_supervised_workflow(
    dataset_id: str,
    payload: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db)
):
    """
    Executes an LLM-Supervised dynamic workflow where the Master Supervisor plans,
    selectively executes or skips specialist agents based on the user's goal, and delivers
    an executive cross-agent meta-synthesis.
    """
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    goal = payload.get("goal", "").strip()
    if not goal:
        raise HTTPException(status_code=400, detail="Strategic analytical goal must be provided for the supervisor.")

    cleaning_mode = payload.get("cleaning_mode", "auto")
    manual_ops = payload.get("manual_cleaning_operations")
    target_metric = payload.get("target_metric")
    dimension = payload.get("dimension")

    result = orchestrator.run_supervised_workflow(
        dataset_id=dataset_id,
        goal=goal,
        cleaning_mode=cleaning_mode,
        manual_cleaning_operations=manual_ops,
        target_metric=target_metric,
        dimension=dimension
    )

    return result

@router.get("/{workflow_id}/status")
def get_workflow_status(workflow_id: str):
    """
    Retrieves full workflow state, agent execution progress, and outputs.
    """
    state = workflow_service.get_workflow_state(workflow_id)
    if not state:
        raise HTTPException(status_code=404, detail=f"Workflow '{workflow_id}' not found")
    return {
        "workflow_id": workflow_id,
        "dataset_id": state.dataset_id,
        "workflow_status": state.workflow_status,
        "current_agent": state.current_agent,
        "state": state.model_dump()
    }

@router.get("/{workflow_id}/logs")
def get_workflow_logs(workflow_id: str):
    """
    Retrieves real-time audit logs of all agents executed within this workflow.
    """
    logs = workflow_service.get_logs_for_workflow(workflow_id)
    return {"workflow_id": workflow_id, "total_logs": len(logs), "logs": logs}

@router.get("/latest/{dataset_id}")
def get_latest_workflow_for_dataset(dataset_id: str):
    """
    Retrieves the most recent workflow state for a dataset.
    """
    state = workflow_service.get_latest_workflow_for_dataset(dataset_id)
    if not state:
        return {"has_workflow": False, "state": None}
    return {"has_workflow": True, "state": state.model_dump()}

@router.get("/active/summary")
def get_workflows_summary(db: Session = Depends(get_db)):
    """
    Retrieves summary of recent workflows for dashboard monitoring.
    """
    wfs = db.query(WorkflowModel).order_by(WorkflowModel.created_at.desc()).limit(10).all()
    results = []
    for w in wfs:
        results.append({
            "workflow_id": w.workflow_id,
            "dataset_id": w.dataset_id,
            "status": w.status,
            "current_agent": w.current_agent,
            "error_message": w.error_message,
            "created_at": w.created_at.isoformat() if w.created_at else None,
            "updated_at": w.updated_at.isoformat() if w.updated_at else None
        })
    return {"total": len(results), "workflows": results}
