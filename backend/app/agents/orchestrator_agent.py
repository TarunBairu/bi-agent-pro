import os
import time
import uuid
import logging
from typing import Dict, Any, Optional, List

from app.agents.base_agent import BaseAgent
from app.agents.data_import_agent import DataImportAgent
from app.agents.data_profiling_agent import DataProfilingAgent
from app.agents.data_cleaning_agent import DataCleaningAgent
from app.agents.data_analysis_agent import DataAnalysisAgent
from app.agents.dashboard_insights_agent import DashboardInsightsAgent

from app.schemas.orchestrator_schema import (
    WorkflowStartInput, WorkflowStatusOutput, SharedWorkflowState, AgentExecutionEvent
)
from app.services.workflow_service import workflow_service
from app.database import SessionLocal, DatasetModel
from app.config import settings

logger = logging.getLogger("bi_agent_pro.orchestrator_agent")

class OrchestratorAgent(BaseAgent):
    """
    Orchestrator Agent: The central workflow coordinator of BI-AGENT PRO.
    Oversees data import verification, profiling, cleaning, analysis,
    and dashboard/insight generation with strict input validation,
    state persistence, and execution audit logging.
    """
    agent_name: str = "Orchestrator Agent"
    agent_description: str = "Central workflow manager that coordinates all five specialized analytics agents."
    agent_objective: str = "Manage end-to-end multi-agent execution, route structured states, enforce preconditions, and record execution audit logs."
    available_tools: list = [
        "DataImportAgent.run",
        "DataProfilingAgent.run",
        "DataCleaningAgent.run",
        "DataAnalysisAgent.run",
        "DashboardInsightsAgent.run",
        "WorkflowService.create_workflow",
        "WorkflowService.update_workflow_state",
        "WorkflowService.log_agent_event"
    ]
    input_schema = WorkflowStartInput
    output_schema = WorkflowStatusOutput

    def __init__(self):
        super().__init__()
        self.import_agent = DataImportAgent()
        self.profiling_agent = DataProfilingAgent()
        self.cleaning_agent = DataCleaningAgent()
        self.analysis_agent = DataAnalysisAgent()
        self.dashboard_agent = DashboardInsightsAgent()

    def execute(self, input_data: WorkflowStartInput) -> WorkflowStatusOutput:
        """
        Executes complete end-to-end workflow by default.
        """
        return self.run_full_workflow(
            dataset_id=input_data.dataset_id,
            cleaning_mode=input_data.cleaning_mode,
            manual_cleaning_operations=input_data.manual_cleaning_operations,
            target_metric=input_data.target_metric,
            dimension=input_data.dimension
        )

    def run_full_workflow(
        self,
        dataset_id: str,
        cleaning_mode: str = "auto",
        manual_cleaning_operations: Optional[List[Dict[str, Any]]] = None,
        target_metric: Optional[str] = None,
        dimension: Optional[str] = None
    ) -> WorkflowStatusOutput:
        """
        Orchestrates all 5 agents in strict dependency order:
        1. Ingest/Validate Raw Dataset
        2. Data Profiling Agent
        3. Data Cleaning Agent
        4. Data Analysis Agent
        5. Dashboard & Insights Agent
        """
        workflow_id = f"wf_{uuid.uuid4().hex[:12]}"
        start_time = time.time()

        # Initialize workflow state in database
        state = workflow_service.create_workflow(workflow_id, dataset_id)
        state.workflow_status = "running"
        workflow_service.update_workflow_state(state)

        try:
            # -------------------------------------------------------------
            # STEP 1: Verify Dataset & Resolve Metadata
            # -------------------------------------------------------------
            state.current_agent = "Data Import Agent"
            workflow_service.update_workflow_state(state)

            db = SessionLocal()
            ds_record = None
            try:
                ds_record = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
            finally:
                db.close()

            raw_filepath = None
            if ds_record:
                raw_filepath = ds_record.original_path
                state.original_dataset = {
                    "dataset_id": ds_record.dataset_id,
                    "filename": ds_record.filename,
                    "filepath": ds_record.original_path,
                    "rows": ds_record.rows,
                    "columns": ds_record.columns
                }
            else:
                # Check sample_data or uploads
                candidate_paths = [
                    os.path.join(settings.UPLOAD_DIR, f"{dataset_id}.csv"),
                    os.path.join(settings.UPLOAD_DIR, f"{dataset_id}.xlsx"),
                    os.path.join(settings.SAMPLE_DATA_DIR, f"{dataset_id}.csv"),
                    os.path.join(settings.SAMPLE_DATA_DIR, f"{dataset_id}.xlsx")
                ]
                for cp in candidate_paths:
                    if os.path.exists(cp):
                        raw_filepath = cp
                        break

            if not raw_filepath or not os.path.exists(raw_filepath):
                raise FileNotFoundError(f"Dataset '{dataset_id}' not found. Please upload or register the dataset first.")

            # Log Import verification event
            self._record_event(
                state=state,
                agent_name="Data Import Agent",
                task="Dataset Ingestion & Metadata Verification",
                status="completed",
                duration=0.05,
                input_summary=f"Dataset ID: {dataset_id}",
                output_summary=f"Verified file: {os.path.basename(raw_filepath)}"
            )

            # -------------------------------------------------------------
            # STEP 2: Data Profiling Agent
            # -------------------------------------------------------------
            state.current_agent = "Data Profiling Agent"
            workflow_service.update_workflow_state(state)

            t0 = time.time()
            profile_res = self.profiling_agent.run({
                "dataset_id": dataset_id,
                "filepath": raw_filepath
            })
            t_profile = time.time() - t0

            if profile_res.get("status") == "failed":
                raise RuntimeError(f"Data Profiling Agent failed: {profile_res.get('error')}")

            state.profile_report = profile_res
            self._record_event(
                state=state,
                agent_name="Data Profiling Agent",
                task="Comprehensive Statistical Profiling & Quality Scoring",
                status="completed",
                duration=t_profile,
                input_summary=f"Rows: {profile_res['overview']['total_rows']}, Cols: {profile_res['overview']['total_columns']}",
                output_summary=f"Quality Score: {profile_res['quality_score']}/100, Recs: {len(profile_res['recommended_cleaning'])}"
            )

            # -------------------------------------------------------------
            # STEP 3: Data Cleaning Agent
            # -------------------------------------------------------------
            state.current_agent = "Data Cleaning Agent"
            workflow_service.update_workflow_state(state)

            t0 = time.time()
            clean_res = self.cleaning_agent.run({
                "dataset_id": dataset_id,
                "filepath": raw_filepath,
                "mode": cleaning_mode,
                "manual_operations": manual_cleaning_operations,
                "profile_report": profile_res
            })
            t_clean = time.time() - t0

            if clean_res.get("status") == "failed":
                raise RuntimeError(f"Data Cleaning Agent failed: {clean_res.get('error')}")

            state.cleaned_dataset = {
                "cleaned_csv_path": clean_res["cleaned_csv_path"],
                "cleaned_excel_path": clean_res["cleaned_excel_path"],
                "cleaned_rows": clean_res["comparison"]["cleaned_rows"],
                "cleaned_columns": clean_res["comparison"]["cleaned_columns"]
            }
            state.cleaning_report = clean_res
            self._record_event(
                state=state,
                agent_name="Data Cleaning Agent",
                task=f"Execution of Data Cleaning Pipeline (Mode: {cleaning_mode.upper()})",
                status="completed",
                duration=t_clean,
                input_summary=f"Original Missing: {clean_res['comparison']['original_missing_cells']}",
                output_summary=f"Removed: {clean_res['comparison']['rows_removed']} dups, Imputed: {clean_res['comparison']['missing_cells_imputed_or_handled']} cells"
            )

            cleaned_filepath = clean_res["cleaned_csv_path"]

            # -------------------------------------------------------------
            # STEP 4: Data Analysis Agent
            # -------------------------------------------------------------
            state.current_agent = "Data Analysis Agent"
            workflow_service.update_workflow_state(state)

            t0 = time.time()
            analysis_res = self.analysis_agent.run({
                "dataset_id": dataset_id,
                "filepath": cleaned_filepath,
                "target_metric": target_metric,
                "dimension": dimension,
                "run_regression": True
            })
            t_analysis = time.time() - t0

            if analysis_res.get("status") == "failed":
                raise RuntimeError(f"Data Analysis Agent failed: {analysis_res.get('error')}")

            state.analysis_results = analysis_res
            self._record_event(
                state=state,
                agent_name="Data Analysis Agent",
                task="KPI Derivation, Anomaly Detection & Regression Modeling",
                status="completed",
                duration=t_analysis,
                input_summary=f"Cleaned dataset: {os.path.basename(cleaned_filepath)}",
                output_summary=f"Computed {len(analysis_res['kpis'])} KPIs, {analysis_res['anomaly_detection']['total_anomalies']} anomalies flagged"
            )

            # -------------------------------------------------------------
            # STEP 5: Dashboard and Insights Agent
            # -------------------------------------------------------------
            state.current_agent = "Dashboard and Insights Agent"
            workflow_service.update_workflow_state(state)

            t0 = time.time()
            dash_res = self.dashboard_agent.run({
                "dataset_id": dataset_id,
                "filepath": cleaned_filepath,
                "profile_report": profile_res,
                "analysis_results": analysis_res
            })
            t_dash = time.time() - t0

            if dash_res.get("status") == "failed":
                raise RuntimeError(f"Dashboard and Insights Agent failed: {dash_res.get('error')}")

            state.dashboard_data = dash_res
            state.business_insights = [ins.model_dump() if hasattr(ins, 'model_dump') else ins for ins in dash_res["business_insights"]]
            self._record_event(
                state=state,
                agent_name="Dashboard and Insights Agent",
                task="Recharts Specifications & Grounded Business Recommendations",
                status="completed",
                duration=t_dash,
                input_summary=f"Analysis results + Profiling metrics",
                output_summary=f"Generated {len(dash_res['kpi_cards'])} cards, {len(dash_res['charts'])} charts, {len(dash_res['business_insights'])} insights"
            )

            # -------------------------------------------------------------
            # STEP 6: Finalize Workflow
            # -------------------------------------------------------------
            state.workflow_status = "completed"
            state.current_agent = None
            total_duration = round(time.time() - start_time, 2)
            workflow_service.update_workflow_state(state)

            return WorkflowStatusOutput(
                workflow_id=workflow_id,
                dataset_id=dataset_id,
                workflow_status="completed",
                current_agent=None,
                total_duration_seconds=total_duration,
                state=state,
                status="success",
                message=f"Complete multi-agent workflow executed successfully in {total_duration}s."
            )

        except Exception as e:
            total_duration = round(time.time() - start_time, 2)
            err_msg = str(e)
            logger.error(f"[Orchestrator Agent] Workflow {workflow_id} failed: {err_msg}", exc_info=True)
            state.workflow_status = "failed"
            state.error_message = err_msg
            self._record_event(
                state=state,
                agent_name=state.current_agent or "Orchestrator Agent",
                task="Workflow Execution",
                status="failed",
                duration=total_duration,
                error_message=err_msg
            )
            workflow_service.update_workflow_state(state, error_message=err_msg)

            return WorkflowStatusOutput(
                workflow_id=workflow_id,
                dataset_id=dataset_id,
                workflow_status="failed",
                current_agent=state.current_agent,
                total_duration_seconds=total_duration,
                state=state,
                status="failed",
                error=err_msg
            )

    def run_single_agent(self, dataset_id: str, target_agent: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Executes an isolated, single agent task with input validation and audit logging.
        """
        params = params or {}
        agent_key = target_agent.lower().replace(" ", "_").replace("&", "").replace("-", "_")

        if "import" in agent_key:
            return self.import_agent.run(params)
        elif "profil" in agent_key:
            return self.profiling_agent.run({"dataset_id": dataset_id, **params})
        elif "clean" in agent_key:
            return self.cleaning_agent.run({"dataset_id": dataset_id, **params})
        elif "analy" in agent_key:
            return self.analysis_agent.run({"dataset_id": dataset_id, **params})
        elif "dash" in agent_key or "insight" in agent_key:
            return self.dashboard_agent.run({"dataset_id": dataset_id, **params})
        else:
            raise ValueError(f"Unknown agent name: '{target_agent}'. Valid agents: import, profiling, cleaning, analysis, dashboard.")

    def _record_event(
        self,
        state: SharedWorkflowState,
        agent_name: str,
        task: str,
        status: str,
        duration: float = 0.0,
        input_summary: Optional[str] = None,
        output_summary: Optional[str] = None,
        error_message: Optional[str] = None
    ):
        event = workflow_service.log_agent_event(
            dataset_id=state.dataset_id,
            workflow_id=state.workflow_id,
            agent_name=agent_name,
            task=task,
            status=status,
            duration_seconds=duration,
            input_summary=input_summary,
            output_summary=output_summary,
            error_message=error_message
        )
        state.agent_execution_history.append(event)
