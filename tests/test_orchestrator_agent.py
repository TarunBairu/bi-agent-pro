import os
import sys
import pytest

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.agents.orchestrator_agent import OrchestratorAgent
from app.agents.data_import_agent import DataImportAgent
from app.services.workflow_service import workflow_service
from app.database import SessionLocal, DatasetModel

SAMPLE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sample_data"))

@pytest.fixture
def imported_sales_dataset():
    """Import sales dataset first to populate DB record."""
    agent = DataImportAgent()
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    result = agent.run({
        "filepath": csv_path,
        "original_filename": "sales_data.csv",
        "dataset_id": "orch_test_sales"
    })
    # Save to DB so Orchestrator can resolve it
    db = SessionLocal()
    try:
        existing = db.query(DatasetModel).filter(DatasetModel.dataset_id == "orch_test_sales").first()
        if not existing:
            rec = DatasetModel(
                dataset_id="orch_test_sales",
                filename="sales_data.csv",
                original_path=result["original_path"],
                file_format="CSV",
                rows=result["rows"],
                columns=result["columns"]
            )
            db.add(rec)
            db.commit()
    finally:
        db.close()
    return "orch_test_sales"

@pytest.fixture
def imported_employee_dataset():
    """Import employee dataset to populate DB record."""
    agent = DataImportAgent()
    csv_path = os.path.join(SAMPLE_DIR, "employee_analytics.csv")
    result = agent.run({
        "filepath": csv_path,
        "original_filename": "employee_analytics.csv",
        "dataset_id": "orch_test_emp"
    })
    db = SessionLocal()
    try:
        existing = db.query(DatasetModel).filter(DatasetModel.dataset_id == "orch_test_emp").first()
        if not existing:
            rec = DatasetModel(
                dataset_id="orch_test_emp",
                filename="employee_analytics.csv",
                original_path=result["original_path"],
                file_format="CSV",
                rows=result["rows"],
                columns=result["columns"]
            )
            db.add(rec)
            db.commit()
    finally:
        db.close()
    return "orch_test_emp"

@pytest.fixture
def orchestrator():
    return OrchestratorAgent()

def test_full_workflow_execution_sales(orchestrator, imported_sales_dataset):
    result = orchestrator.run_full_workflow(
        dataset_id=imported_sales_dataset,
        cleaning_mode="auto"
    )

    assert result.status == "success"
    assert result.workflow_status == "completed"
    assert result.current_agent is None
    assert result.total_duration_seconds > 0.0

    state = result.state
    assert state.workflow_id is not None
    assert state.dataset_id == imported_sales_dataset

    # Verify every agent's contribution in state
    assert state.profile_report is not None
    assert state.profile_report["quality_score"] > 0

    assert state.cleaned_dataset is not None
    assert os.path.exists(state.cleaned_dataset["cleaned_csv_path"])

    assert state.analysis_results is not None
    assert len(state.analysis_results["kpis"]) > 0

    assert state.dashboard_data is not None
    assert len(state.dashboard_data["kpi_cards"]) > 0
    assert len(state.dashboard_data["charts"]) > 0

    assert len(state.business_insights) > 0

    # Verify agent execution audit history
    history = state.agent_execution_history
    assert len(history) >= 5
    agent_names = [evt.agent_name for evt in history]
    assert "Data Import Agent" in agent_names
    assert "Data Profiling Agent" in agent_names
    assert "Data Cleaning Agent" in agent_names
    assert "Data Analysis Agent" in agent_names
    assert "Dashboard and Insights Agent" in agent_names

def test_single_agent_execution_profiling(orchestrator, imported_sales_dataset):
    res = orchestrator.run_single_agent(
        dataset_id=imported_sales_dataset,
        target_agent="profiling"
    )
    assert res["status"] == "success"
    assert res["quality_score"] > 0
    assert "overview" in res

def test_full_workflow_employee_analytics(orchestrator, imported_employee_dataset):
    result = orchestrator.run_full_workflow(
        dataset_id=imported_employee_dataset,
        cleaning_mode="auto"
    )

    assert result.status == "success"
    assert result.workflow_status == "completed"
    assert len(result.state.business_insights) > 0
    assert result.state.analysis_results["anomaly_detection"]["total_anomalies"] >= 0

def test_error_handling_nonexistent_dataset(orchestrator):
    result = orchestrator.run_full_workflow(
        dataset_id="nonexistent_dataset_99999"
    )

    assert result.status == "failed"
    assert result.workflow_status == "failed"
    assert "not found" in result.error.lower()

def test_supervisor_workflow_planning_and_execution(orchestrator, imported_sales_dataset):
    goal = "Investigate key revenue drivers and forecast next period; skip heavy cleaning since data is valid."
    result = orchestrator.run_supervised_workflow(
        dataset_id=imported_sales_dataset,
        goal=goal
    )

    assert result.status == "success"
    assert result.workflow_status == "completed"
    assert result.state.supervisor_plan is not None
    assert "stages" in result.state.supervisor_plan
    assert len(result.state.supervisor_plan["stages"]) >= 2
    assert result.state.supervisor_synthesis is not None
    assert "executive_summary" in result.state.supervisor_synthesis
    assert result.state.user_goal == goal

def test_supervisor_workflow_profiling_focus(orchestrator, imported_sales_dataset):
    goal = "Only profile dataset health and quality score without building charts."
    result = orchestrator.run_supervised_workflow(
        dataset_id=imported_sales_dataset,
        goal=goal
    )

    assert result.status == "success"
    assert result.workflow_status == "completed"
    assert result.state.supervisor_plan is not None
    # Check that skipped stages exist in execution history
    skipped_events = [ev for ev in result.state.agent_execution_history if ev.status == "skipped"]
    assert len(skipped_events) >= 1
