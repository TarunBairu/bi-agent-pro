import json
import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from app.database import SessionLocal, WorkflowModel, AgentLogModel, DatasetModel, init_db
from app.schemas.orchestrator_schema import SharedWorkflowState, AgentExecutionEvent

logger = logging.getLogger("bi_agent_pro.workflow_service")

class WorkflowService:
    """
    Manages SQLite database persistence for multi-agent workflows,
    state snapshots, and fine-grained agent execution audit logs.
    """

    def __init__(self):
        init_db()

    @staticmethod
    def create_workflow(workflow_id: str, dataset_id: str) -> SharedWorkflowState:
        db = SessionLocal()
        try:
            initial_state = SharedWorkflowState(
                workflow_id=workflow_id,
                dataset_id=dataset_id,
                workflow_status="pending",
                current_agent=None,
                agent_execution_history=[]
            )

            wf_record = WorkflowModel(
                workflow_id=workflow_id,
                dataset_id=dataset_id,
                status="pending",
                current_agent="Orchestrator Agent",
                state_data=initial_state.model_dump_json()
            )
            db.add(wf_record)
            db.commit()
            return initial_state
        finally:
            db.close()

    @staticmethod
    def update_workflow_state(state: SharedWorkflowState, error_message: Optional[str] = None):
        db = SessionLocal()
        try:
            wf = db.query(WorkflowModel).filter(WorkflowModel.workflow_id == state.workflow_id).first()
            if wf:
                wf.status = state.workflow_status
                wf.current_agent = state.current_agent
                wf.state_data = state.model_dump_json()
                if error_message:
                    wf.error_message = error_message
                wf.updated_at = datetime.utcnow()
                db.commit()
        except Exception as e:
            logger.error(f"Error persisting workflow state for {state.workflow_id}: {e}")
        finally:
            db.close()

    @staticmethod
    def get_workflow_state(workflow_id: str) -> Optional[SharedWorkflowState]:
        db = SessionLocal()
        try:
            wf = db.query(WorkflowModel).filter(WorkflowModel.workflow_id == workflow_id).first()
            if wf and wf.state_data:
                data = json.loads(wf.state_data)
                return SharedWorkflowState(**data)
            return None
        finally:
            db.close()

    @staticmethod
    def get_latest_workflow_for_dataset(dataset_id: str) -> Optional[SharedWorkflowState]:
        db = SessionLocal()
        try:
            wf = db.query(WorkflowModel).filter(WorkflowModel.dataset_id == dataset_id).order_by(WorkflowModel.created_at.desc()).first()
            if wf and wf.state_data:
                data = json.loads(wf.state_data)
                return SharedWorkflowState(**data)
            return None
        finally:
            db.close()

    @staticmethod
    def log_agent_event(
        dataset_id: str,
        agent_name: str,
        task: str,
        status: str,
        duration_seconds: float = 0.0,
        workflow_id: Optional[str] = None,
        input_summary: Optional[str] = None,
        output_summary: Optional[str] = None,
        error_message: Optional[str] = None
    ) -> AgentExecutionEvent:
        db = SessionLocal()
        event = AgentExecutionEvent(
            agent_name=agent_name,
            task=task,
            status=status,
            duration_seconds=round(duration_seconds, 3),
            input_summary=input_summary,
            output_summary=output_summary,
            error_message=error_message,
            timestamp=datetime.utcnow().isoformat()
        )
        try:
            log_record = AgentLogModel(
                workflow_id=workflow_id,
                dataset_id=dataset_id,
                agent_name=agent_name,
                status=status,
                task=task,
                duration_seconds=round(duration_seconds, 3),
                input_summary=input_summary,
                output_summary=output_summary,
                error_message=error_message
            )
            db.add(log_record)
            db.commit()
        except Exception as e:
            logger.error(f"Error logging agent event: {e}")
        finally:
            db.close()
        return event

    @staticmethod
    def get_logs_for_workflow(workflow_id: str) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            records = db.query(AgentLogModel).filter(AgentLogModel.workflow_id == workflow_id).order_by(AgentLogModel.created_at.asc()).all()
            return [
                {
                    "id": r.id,
                    "workflow_id": r.workflow_id,
                    "dataset_id": r.dataset_id,
                    "agent_name": r.agent_name,
                    "status": r.status,
                    "task": r.task,
                    "duration_seconds": r.duration_seconds,
                    "input_summary": r.input_summary,
                    "output_summary": r.output_summary,
                    "error_message": r.error_message,
                    "created_at": r.created_at.isoformat() if r.created_at else None
                }
                for r in records
            ]
        finally:
            db.close()

workflow_service = WorkflowService()
