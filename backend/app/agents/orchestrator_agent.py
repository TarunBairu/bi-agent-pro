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
    WorkflowStartInput, SupervisedWorkflowInput, WorkflowStatusOutput, SharedWorkflowState, AgentExecutionEvent
)
from app.services.workflow_service import workflow_service
from app.services.llm_service import llm_service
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

    # =========================================================================
    # LLM SUPERVISOR MULTI-AGENT ORCHESTRATION
    # =========================================================================

    def _plan_with_supervisor(
        self,
        goal: str,
        raw_filepath: str,
        cleaning_mode: str = "auto",
        target_metric: Optional[str] = None,
        dimension: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Queries the LLM Supervisor to formulate a bespoke execution plan determining
        which specialist agents to execute or skip based on user intent and dataset metadata.
        """
        import json
        from app.tools.import_tools import ImportTools

        col_names = []
        row_count = 0
        try:
            df_quick, _, _ = ImportTools.load_dataframe(raw_filepath)
            col_names = [str(c) for c in df_quick.columns]
            row_count = len(df_quick)
        except Exception:
            pass

        system_prompt = (
            "You are the Chief Analytics Officer and Master Supervisor Orchestrator in BI-AGENT PRO.\n"
            "You supervise 4 specialized enterprise analytics agents:\n"
            "1. 'Data Profiling Agent': Statistical distributions, missing value checks, duplicate counts, data quality score (0-100).\n"
            "2. 'Data Cleaning Agent': Missing cell imputation, duplicate removal, outlier handling (mode: 'auto' or 'manual').\n"
            "3. 'Data Analysis Agent': KPI computation, group breakdowns, time trends, IsolationForest anomaly detection, linear regression forecasting.\n"
            "4. 'Dashboard and Insights Agent': Visual chart specs (Recharts), KPI cards, grounded strategic recommendations.\n\n"
            "Your task: Inspect the user's analytical goal and dataset context. Determine which agents MUST be executed and which can be SKIPPED.\n"
            "Return ONLY valid JSON matching this exact structure:\n"
            "{\n"
            '  "plan_summary": "Concise 1-2 sentence strategy summary",\n'
            '  "reasoning": "Why this specific combination of agents was selected",\n'
            '  "suggested_target_metric": "string or null",\n'
            '  "suggested_dimension": "string or null",\n'
            '  "stages": [\n'
            '    {"agent": "Data Profiling Agent", "action": "execute", "reason": "...", "parameters": {}},\n'
            '    {"agent": "Data Cleaning Agent", "action": "execute", "reason": "...", "parameters": {"mode": "auto"}},\n'
            '    {"agent": "Data Analysis Agent", "action": "execute", "reason": "...", "parameters": {"run_regression": true}},\n'
            '    {"agent": "Dashboard and Insights Agent", "action": "execute", "reason": "...", "parameters": {}}\n'
            '  ]\n'
            "}"
        )

        user_prompt = f"""
Dataset Context:
- File: {os.path.basename(raw_filepath)}
- Total Rows: {row_count}
- Columns ({len(col_names)}): {', '.join(col_names[:15])}
- User Explicit Target Metric: {target_metric or 'Not specified (auto-detect)'}
- User Explicit Dimension: {dimension or 'Not specified (auto-detect)'}
- User Cleaning Preference: {cleaning_mode}

User Analytical Goal:
"{goal}"

Produce the optimal multi-agent execution plan now in strict JSON format.
"""

        plan_json = None
        if llm_service.is_available():
            try:
                completion = llm_service.generate_completion(system_prompt, user_prompt, temperature=0.1, max_tokens=1200)
                if completion:
                    cleaned = completion.strip()
                    if cleaned.startswith("```"):
                        cleaned = cleaned.split("\n", 1)[1]
                    if cleaned.endswith("```"):
                        cleaned = cleaned.rsplit("\n", 1)[0]
                    if cleaned.startswith("json"):
                        cleaned = cleaned[4:].strip()
                    plan_json = json.loads(cleaned.strip())
            except Exception as e:
                logger.warning(f"Failed to parse LLM supervisor plan: {e}. Falling back to rule-grounded supervisor.")

        # Deterministic Rule-Based Supervisor Fallback
        if not plan_json or "stages" not in plan_json:
            goal_lower = goal.lower()
            skip_cleaning = any(w in goal_lower for w in ["no clean", "skip clean", "without clean", "raw data", "raw", "as is"])
            only_profiling = any(w in goal_lower for w in ["only profile", "just profile", "quality check", "hygiene score", "data quality"])
            only_cleaning = any(w in goal_lower for w in ["only clean", "just clean", "clean and export"])
            run_reg = any(w in goal_lower for w in ["predict", "forecast", "regression", "future", "trend"])

            stages = [
                {
                    "agent": "Data Profiling Agent",
                    "action": "execute",
                    "reason": "Establish baseline data quality metrics, missing value rates, and statistical distributions.",
                    "parameters": {}
                }
            ]

            if skip_cleaning:
                stages.append({
                    "agent": "Data Cleaning Agent",
                    "action": "skip",
                    "reason": "Skipped per user goal requesting raw / uncleaned dataset analysis.",
                    "parameters": {}
                })
            else:
                stages.append({
                    "agent": "Data Cleaning Agent",
                    "action": "execute",
                    "reason": f"Perform automated cleaning in '{cleaning_mode}' mode for robust downstream calculations.",
                    "parameters": {"mode": cleaning_mode}
                })

            if only_profiling or only_cleaning:
                stages.append({
                    "agent": "Data Analysis Agent",
                    "action": "skip",
                    "reason": "Skipped per scoped single-purpose goal.",
                    "parameters": {}
                })
                stages.append({
                    "agent": "Dashboard and Insights Agent",
                    "action": "skip",
                    "reason": "Skipped per scoped single-purpose goal.",
                    "parameters": {}
                })
            else:
                stages.append({
                    "agent": "Data Analysis Agent",
                    "action": "execute",
                    "reason": "Compute KPIs, multidimensional group breakdowns, anomaly detection, and predictive regression.",
                    "parameters": {
                        "run_regression": run_reg or True,
                        "target_metric": target_metric,
                        "dimension": dimension
                    }
                })
                stages.append({
                    "agent": "Dashboard and Insights Agent",
                    "action": "execute",
                    "reason": "Generate interactive Recharts specifications, KPI summary cards, and grounded business recommendations.",
                    "parameters": {}
                })

            plan_json = {
                "plan_summary": f"Tailored multi-agent execution plan designed for: '{goal}'",
                "reasoning": "Determined by deterministic supervisor heuristics evaluating keyword preconditions and dependencies.",
                "suggested_target_metric": target_metric,
                "suggested_dimension": dimension,
                "stages": stages
            }

        return plan_json

    def _synthesize_with_supervisor(
        self,
        goal: str,
        plan: Dict[str, Any],
        state: SharedWorkflowState,
        duration: float
    ) -> Dict[str, Any]:
        """
        Synthesizes high-level cross-agent findings addressing the user's strategic goal.
        """
        executed_agents = [ev.agent_name for ev in state.agent_execution_history if ev.status == "completed"]
        quality_score = state.profile_report.get("quality_score", "N/A") if state.profile_report else "N/A"
        kpis_raw = state.analysis_results.get("kpis", []) if state.analysis_results else []
        if isinstance(kpis_raw, dict):
            kpis = list(kpis_raw.keys())
        elif isinstance(kpis_raw, list):
            kpis = [k.get("metric", k.get("name", str(k))) if isinstance(k, dict) else str(k) for k in kpis_raw]
        else:
            kpis = []
        anomalies = state.analysis_results.get("anomaly_detection", {}).get("total_anomalies", 0) if state.analysis_results else 0
        insights_count = len(state.business_insights)

        system_prompt = (
            "You are the Executive Analytics Supervisor in BI-AGENT PRO.\n"
            "You planned and supervised the execution of multiple specialist agents to address a strategic user goal.\n"
            "Synthesize the findings across all completed agents into a concise, professional executive briefing.\n"
            "Highlight how the data answered the goal, any critical data quality or anomaly caveats, and strategic next steps.\n"
            "Strictly anchor your answer to the verified calculated numbers."
        )

        user_prompt = f"""
User Goal: "{goal}"
Orchestration Plan Summary: {plan.get('plan_summary')}
Executed Agents: {', '.join(executed_agents)}
Total Workflow Duration: {duration}s

Verified Outputs:
- Data Quality Score: {quality_score} / 100
- Derived KPIs: {', '.join(kpis[:6]) if kpis else 'None'}
- Anomalies Detected: {anomalies}
- Business Insights Generated: {insights_count}

Provide a 3-part strategic synthesis:
1. Executive Goal Resolution (Direct answer with calculated facts)
2. Cross-Agent Strategic Observations (Data Quality -> Analysis -> Visuals)
3. Governance & Recommended Next Actions
"""

        synthesis_text = None
        if llm_service.is_available():
            try:
                synthesis_text = llm_service.generate_completion(system_prompt, user_prompt, temperature=0.2, max_tokens=700)
            except Exception as e:
                logger.warning(f"LLM synthesis generation failed: {e}")

        if not synthesis_text:
            synthesis_text = (
                f"**Executive Goal Resolution**:\n"
                f"The Supervised Multi-Agent Workflow successfully resolved goal: '{goal}' in {duration}s.\n\n"
                f"• **Supervised Execution**: {len(executed_agents)} specialist agents were dynamically orchestrated per supervisor plan.\n"
                f"• **Data Health & Anomaly Context**: Baseline hygiene scored at {quality_score}/100, with {anomalies} anomalous records detected via IsolationForest.\n"
                f"• **Key Metrics & Insights**: Computed {len(kpis)} enterprise KPIs and established {insights_count} verified business recommendations."
            )

        return {
            "goal": goal,
            "executive_summary": synthesis_text,
            "executed_agents_count": len(executed_agents),
            "total_duration_seconds": duration,
            "quality_score": quality_score,
            "anomalies_flagged": anomalies
        }

    def run_supervised_workflow(
        self,
        dataset_id: str,
        goal: str,
        cleaning_mode: str = "auto",
        manual_cleaning_operations: Optional[List[Dict[str, Any]]] = None,
        target_metric: Optional[str] = None,
        dimension: Optional[str] = None
    ) -> WorkflowStatusOutput:
        """
        Executes a dynamically planned and supervised multi-agent workflow:
        1. Formulates a bespoke execution plan using LLM Supervisor.
        2. Selectively executes or skips specialist agents based on the plan.
        3. Maintains shared state and adaptive runtime governance.
        4. Synthesizes high-level cross-agent findings.
        """
        workflow_id = f"wf_sup_{uuid.uuid4().hex[:10]}"
        start_time = time.time()

        state = workflow_service.create_workflow(workflow_id, dataset_id)
        state.workflow_status = "running"
        state.user_goal = goal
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

            self._record_event(
                state=state,
                agent_name="Data Import Agent",
                task="Dataset Ingestion & Metadata Verification",
                status="completed",
                duration=0.04,
                input_summary=f"Dataset ID: {dataset_id}",
                output_summary=f"Verified file: {os.path.basename(raw_filepath)}"
            )

            # -------------------------------------------------------------
            # STEP 2: LLM Supervisor Planning
            # -------------------------------------------------------------
            state.current_agent = "Supervisor Agent (Planning)"
            workflow_service.update_workflow_state(state)

            t_plan_start = time.time()
            plan = self._plan_with_supervisor(
                goal=goal,
                raw_filepath=raw_filepath,
                cleaning_mode=cleaning_mode,
                target_metric=target_metric,
                dimension=dimension
            )
            state.supervisor_plan = plan
            t_plan = round(time.time() - t_plan_start, 2)

            self._record_event(
                state=state,
                agent_name="Supervisor Agent",
                task="Dynamic Agent Planning & Intent Decomposition",
                status="completed",
                duration=t_plan,
                input_summary=f"Goal: '{goal[:80]}...'",
                output_summary=f"Plan: {plan.get('plan_summary', '')} ({len(plan.get('stages', []))} stages)"
            )

            # Resolve effective target_metric and dimension from supervisor if not explicitly provided
            eff_metric = target_metric or plan.get("suggested_target_metric")
            eff_dimension = dimension or plan.get("suggested_dimension")
            working_filepath = raw_filepath

            # Log omitted agents that were excluded from plan entirely
            known_agents = ["Data Profiling Agent", "Data Cleaning Agent", "Data Analysis Agent", "Dashboard and Insights Agent"]
            planned_names = [s.get("agent", "").lower() for s in plan.get("stages", [])]
            for ka in known_agents:
                if not any(ka.lower() in pn for pn in planned_names):
                    self._record_event(
                        state=state,
                        agent_name=ka,
                        task="Supervised Workflow Execution",
                        status="skipped",
                        duration=0.0,
                        input_summary="Omitted from plan by supervisor",
                        output_summary=f"Skipped: Not required to fulfill strategic goal: '{goal}'"
                    )

            # -------------------------------------------------------------
            # STEP 3: Supervised Multi-Agent Execution Loop
            # -------------------------------------------------------------
            for stage in plan.get("stages", []):
                agent_name = stage.get("agent", "")
                action = stage.get("action", "execute")
                stage_params = stage.get("parameters", {}) or {}
                stage_reason = stage.get("reason", "")

                if action == "skip":
                    self._record_event(
                        state=state,
                        agent_name=agent_name,
                        task="Supervised Workflow Execution",
                        status="skipped",
                        duration=0.0,
                        input_summary="Skipped per supervisor plan",
                        output_summary=f"Reason: {stage_reason}"
                    )
                    continue

                # Stage: Data Profiling Agent
                if "profil" in agent_name.lower():
                    state.current_agent = "Data Profiling Agent"
                    workflow_service.update_workflow_state(state)
                    t0 = time.time()
                    profile_res = self.profiling_agent.run({
                        "dataset_id": dataset_id,
                        "filepath": raw_filepath
                    })
                    dur = round(time.time() - t0, 2)
                    if profile_res.get("status") == "failed":
                        raise RuntimeError(f"Data Profiling Agent failed: {profile_res.get('error')}")
                    state.profile_report = profile_res
                    self._record_event(
                        state=state,
                        agent_name="Data Profiling Agent",
                        task="Statistical Profiling & Quality Scoring",
                        status="completed",
                        duration=dur,
                        input_summary=f"Evaluated {profile_res['overview']['total_rows']} rows",
                        output_summary=f"Quality Score: {profile_res['quality_score']}/100"
                    )

                # Stage: Data Cleaning Agent
                elif "clean" in agent_name.lower():
                    state.current_agent = "Data Cleaning Agent"
                    workflow_service.update_workflow_state(state)
                    t0 = time.time()
                    c_mode = stage_params.get("mode", cleaning_mode)
                    clean_res = self.cleaning_agent.run({
                        "dataset_id": dataset_id,
                        "filepath": raw_filepath,
                        "mode": c_mode,
                        "manual_operations": manual_cleaning_operations,
                        "profile_report": state.profile_report
                    })
                    dur = round(time.time() - t0, 2)
                    if clean_res.get("status") == "failed":
                        raise RuntimeError(f"Data Cleaning Agent failed: {clean_res.get('error')}")
                    state.cleaned_dataset = {
                        "cleaned_csv_path": clean_res["cleaned_csv_path"],
                        "cleaned_excel_path": clean_res["cleaned_excel_path"],
                        "cleaned_rows": clean_res["comparison"]["cleaned_rows"],
                        "cleaned_columns": clean_res["comparison"]["cleaned_columns"]
                    }
                    state.cleaning_report = clean_res
                    working_filepath = clean_res["cleaned_csv_path"]
                    self._record_event(
                        state=state,
                        agent_name="Data Cleaning Agent",
                        task=f"Data Cleaning Pipeline (Mode: {c_mode.upper()})",
                        status="completed",
                        duration=dur,
                        input_summary=f"Original rows: {clean_res['comparison']['original_rows']}",
                        output_summary=f"Dups removed: {clean_res['comparison']['rows_removed']}, Imputed: {clean_res['comparison']['missing_cells_imputed_or_handled']}"
                    )

                # Stage: Data Analysis Agent
                elif "analy" in agent_name.lower():
                    state.current_agent = "Data Analysis Agent"
                    workflow_service.update_workflow_state(state)
                    t0 = time.time()
                    analysis_res = self.analysis_agent.run({
                        "dataset_id": dataset_id,
                        "filepath": working_filepath,
                        "target_metric": stage_params.get("target_metric", eff_metric),
                        "dimension": stage_params.get("dimension", eff_dimension),
                        "run_regression": stage_params.get("run_regression", True)
                    })
                    dur = round(time.time() - t0, 2)
                    if analysis_res.get("status") == "failed":
                        raise RuntimeError(f"Data Analysis Agent failed: {analysis_res.get('error')}")
                    state.analysis_results = analysis_res
                    self._record_event(
                        state=state,
                        agent_name="Data Analysis Agent",
                        task="KPIs, Anomaly Detection & Predictive Modeling",
                        status="completed",
                        duration=dur,
                        input_summary=f"Target: {eff_metric or 'auto'}, Dimension: {eff_dimension or 'auto'}",
                        output_summary=f"{len(analysis_res.get('kpis', {}))} KPIs, {analysis_res.get('anomaly_detection', {}).get('total_anomalies', 0)} anomalies flagged"
                    )

                # Stage: Dashboard and Insights Agent
                elif "dash" in agent_name.lower() or "insight" in agent_name.lower():
                    state.current_agent = "Dashboard and Insights Agent"
                    workflow_service.update_workflow_state(state)
                    t0 = time.time()
                    dash_res = self.dashboard_agent.run({
                        "dataset_id": dataset_id,
                        "filepath": working_filepath,
                        "profile_report": state.profile_report,
                        "analysis_results": state.analysis_results
                    })
                    dur = round(time.time() - t0, 2)
                    if dash_res.get("status") == "failed":
                        raise RuntimeError(f"Dashboard and Insights Agent failed: {dash_res.get('error')}")
                    state.dashboard_data = dash_res
                    state.business_insights = [ins.model_dump() if hasattr(ins, 'model_dump') else ins for ins in dash_res["business_insights"]]
                    self._record_event(
                        state=state,
                        agent_name="Dashboard and Insights Agent",
                        task="Chart Generation & Business Recommendations",
                        status="completed",
                        duration=dur,
                        input_summary="Analysis + Profiling state",
                        output_summary=f"{len(dash_res['kpi_cards'])} cards, {len(dash_res['charts'])} charts, {len(dash_res['business_insights'])} insights"
                    )

            # -------------------------------------------------------------
            # STEP 4: Supervisor Meta-Synthesis
            # -------------------------------------------------------------
            state.current_agent = "Supervisor Agent (Synthesis)"
            workflow_service.update_workflow_state(state)

            total_duration = round(time.time() - start_time, 2)
            synthesis = self._synthesize_with_supervisor(
                goal=goal,
                plan=plan,
                state=state,
                duration=total_duration
            )
            state.supervisor_synthesis = synthesis

            self._record_event(
                state=state,
                agent_name="Supervisor Agent",
                task="Executive Meta-Synthesis & Goal Resolution",
                status="completed",
                duration=0.5,
                input_summary=f"Synthesized findings across executed agents",
                output_summary=synthesis.get("executive_summary", "")[:120] + "..."
            )

            # -------------------------------------------------------------
            # STEP 5: Finalize Workflow
            # -------------------------------------------------------------
            state.workflow_status = "completed"
            state.current_agent = None
            workflow_service.update_workflow_state(state)

            return WorkflowStatusOutput(
                workflow_id=workflow_id,
                dataset_id=dataset_id,
                workflow_status="completed",
                current_agent=None,
                total_duration_seconds=total_duration,
                state=state,
                status="success",
                message=f"Supervised multi-agent workflow executed successfully in {total_duration}s."
            )

        except Exception as e:
            total_duration = round(time.time() - start_time, 2)
            err_msg = str(e)
            logger.error(f"[Supervisor Orchestrator] Workflow {workflow_id} failed: {err_msg}", exc_info=True)
            state.workflow_status = "failed"
            state.error_message = err_msg
            self._record_event(
                state=state,
                agent_name=state.current_agent or "Supervisor Agent",
                task="Supervised Workflow Execution",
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
