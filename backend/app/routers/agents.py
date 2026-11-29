import os
import logging
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, HTTPException, Depends, Query, Body
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db, DatasetModel
from app.agents.data_profiling_agent import DataProfilingAgent
from app.agents.data_cleaning_agent import DataCleaningAgent
from app.agents.data_analysis_agent import DataAnalysisAgent
from app.agents.dashboard_insights_agent import DashboardInsightsAgent
from app.schemas.cleaning_schema import CleaningOperation
from app.services.workflow_service import workflow_service
from app.services.llm_service import llm_service
from app.tools.import_tools import ImportTools
from app.config import settings

logger = logging.getLogger("bi_agent_pro.agents_router")

router = APIRouter(prefix="", tags=["Specialized Agents"])

profiling_agent = DataProfilingAgent()
cleaning_agent = DataCleaningAgent()
analysis_agent = DataAnalysisAgent()
dashboard_agent = DashboardInsightsAgent()

# -----------------------------------------------------------------
# AGENT 2: DATA PROFILING
# -----------------------------------------------------------------
@router.post("/agents/profiling/{dataset_id}")
def run_profiling(dataset_id: str, db: Session = Depends(get_db)):
    """
    Executes Data Profiling Agent on specified dataset.
    """
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    result = profiling_agent.run({
        "dataset_id": dataset_id,
        "filepath": d.original_path,
        "selected_sheet": d.selected_sheet
    })
    if result.get("status") == "failed":
        raise HTTPException(status_code=500, detail=result.get("error"))
    return result

@router.get("/datasets/{dataset_id}/profile")
def get_profile(dataset_id: str, db: Session = Depends(get_db)):
    """
    Returns latest profile report for dataset (runs profiling if not yet cached).
    """
    # Check latest workflow for cached profile
    wf_state = workflow_service.get_latest_workflow_for_dataset(dataset_id)
    if wf_state and wf_state.profile_report:
        return wf_state.profile_report

    # Otherwise run profiling now
    return run_profiling(dataset_id, db)

# -----------------------------------------------------------------
# AGENT 3: DATA CLEANING
# -----------------------------------------------------------------
@router.post("/agents/cleaning/{dataset_id}")
def run_cleaning(
    dataset_id: str,
    payload: Dict[str, Any] = Body(default={"mode": "auto"}),
    db: Session = Depends(get_db)
):
    """
    Executes Data Cleaning Agent in automatic or manual mode.
    """
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    mode = payload.get("mode", "auto")
    manual_ops = payload.get("manual_operations")

    result = cleaning_agent.run({
        "dataset_id": dataset_id,
        "filepath": d.original_path,
        "selected_sheet": d.selected_sheet,
        "mode": mode,
        "manual_operations": manual_ops
    })

    if result.get("status") == "failed":
        raise HTTPException(status_code=500, detail=result.get("error"))

    # Update processed path in DB
    d.processed_path = result["cleaned_csv_path"]
    db.commit()

    return result

@router.get("/datasets/{dataset_id}/cleaning-report")
def get_cleaning_report(dataset_id: str, db: Session = Depends(get_db)):
    """
    Returns before-and-after cleaning comparison report.
    """
    wf_state = workflow_service.get_latest_workflow_for_dataset(dataset_id)
    if wf_state and wf_state.cleaning_report:
        return wf_state.cleaning_report

    # Run auto cleaning if not present
    return run_cleaning(dataset_id, {"mode": "auto"}, db)

@router.get("/datasets/{dataset_id}/download")
def download_cleaned_dataset(
    dataset_id: str,
    format: str = Query("csv", pattern="^(csv|excel)$"),
    db: Session = Depends(get_db)
):
    """
    Download cleaned dataset as CSV or Excel.
    """
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    if not d.processed_path or not os.path.exists(d.processed_path):
        # Auto clean first if not yet processed
        run_cleaning(dataset_id, {"mode": "auto"}, db)
        db.refresh(d)

    if format == "csv":
        csv_path = d.processed_path
        return FileResponse(
            csv_path,
            filename=f"{dataset_id}_cleaned.csv",
            media_type="text/csv"
        )
    else:
        excel_path = os.path.join(settings.PROCESSED_DIR, f"{dataset_id}_cleaned.xlsx")
        if not os.path.exists(excel_path):
            raise HTTPException(status_code=404, detail="Excel version not found")
        return FileResponse(
            excel_path,
            filename=f"{dataset_id}_cleaned.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

# -----------------------------------------------------------------
# AGENT 4: DATA ANALYSIS
# -----------------------------------------------------------------
@router.post("/agents/analysis/{dataset_id}")
def run_analysis(
    dataset_id: str,
    payload: Dict[str, Any] = Body(default={}),
    db: Session = Depends(get_db)
):
    """
    Executes Data Analysis Agent on cleaned dataset.
    """
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    cleaned_path = d.processed_path or os.path.join(settings.PROCESSED_DIR, f"{dataset_id}_cleaned.csv")
    if not os.path.exists(cleaned_path):
        run_cleaning(dataset_id, {"mode": "auto"}, db)
        db.refresh(d)
        cleaned_path = d.processed_path

    result = analysis_agent.run({
        "dataset_id": dataset_id,
        "filepath": cleaned_path,
        "target_metric": payload.get("target_metric"),
        "dimension": payload.get("dimension"),
        "run_regression": payload.get("run_regression", True)
    })

    if result.get("status") == "failed":
        raise HTTPException(status_code=500, detail=result.get("error"))

    return result

@router.get("/datasets/{dataset_id}/analysis")
def get_analysis(dataset_id: str, db: Session = Depends(get_db)):
    """
    Returns latest data analysis results for dataset.
    """
    wf_state = workflow_service.get_latest_workflow_for_dataset(dataset_id)
    if wf_state and wf_state.analysis_results:
        return wf_state.analysis_results

    return run_analysis(dataset_id, {}, db)

# -----------------------------------------------------------------
# AGENT 5: DASHBOARD & INSIGHTS
# -----------------------------------------------------------------
@router.post("/agents/dashboard/{dataset_id}")
def run_dashboard(dataset_id: str, db: Session = Depends(get_db)):
    """
    Executes Dashboard & Insights Agent.
    """
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    cleaned_path = d.processed_path or os.path.join(settings.PROCESSED_DIR, f"{dataset_id}_cleaned.csv")
    if not os.path.exists(cleaned_path):
        run_cleaning(dataset_id, {"mode": "auto"}, db)
        db.refresh(d)
        cleaned_path = d.processed_path

    result = dashboard_agent.run({
        "dataset_id": dataset_id,
        "filepath": cleaned_path
    })

    if result.get("status") == "failed":
        raise HTTPException(status_code=500, detail=result.get("error"))

    # Persist the freshly generated dashboard to the workflow state cache
    try:
        wf_state = workflow_service.get_latest_workflow_for_dataset(dataset_id)
        if wf_state:
            wf_state.dashboard_data = result
            workflow_service.update_workflow_state(wf_state)
    except Exception as e:
        logger.warning(f"Could not persist dashboard_data to workflow cache: {e}")

    return result

@router.get("/datasets/{dataset_id}/dashboard")
def get_dashboard(dataset_id: str, db: Session = Depends(get_db)):
    """
    Returns Recharts chart configs, KPI cards, and strategic business insights.
    """
    wf_state = workflow_service.get_latest_workflow_for_dataset(dataset_id)
    if wf_state and wf_state.dashboard_data:
        return wf_state.dashboard_data

    return run_dashboard(dataset_id, db)

# -----------------------------------------------------------------
# CONVERSATIONAL AI COPILOT
# -----------------------------------------------------------------
@router.post("/datasets/{dataset_id}/chat")
def chat_with_dataset(
    dataset_id: str,
    payload: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db)
):
    """
    Conversational AI Copilot: Queries the dataset in natural language using LLM.
    """
    user_query = payload.get("query", "").strip()
    if not user_query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    target_path = d.processed_path or d.original_path
    if not target_path or not os.path.exists(target_path):
        target_path = d.original_path
        if not target_path or not os.path.exists(target_path):
            # Try finding sample dataset fallback
            sample_candidate = os.path.join(settings.SAMPLE_DATA_DIR, d.filename)
            if os.path.exists(sample_candidate):
                target_path = sample_candidate
            else:
                raise HTTPException(status_code=404, detail=f"Dataset file '{d.filename}' not found on disk")

    try:
        df, _, _ = ImportTools.load_dataframe(target_path, sheet_name=d.selected_sheet)
        preview = ImportTools.extract_preview(df, n_rows=5)
        dtypes = {str(col): str(df[col].dtype) for col in df.columns}
        columns = [str(c) for c in df.columns]

        response = llm_service.ask_dataset(
            df_sample=preview,
            columns=columns,
            dtypes=dtypes,
            user_query=user_query
        )
        return response
    except Exception as e:
        logger.error(f"Error in chat_with_dataset: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Copilot query failed: {str(e)}")

# -----------------------------------------------------------------
# AUTONOMOUS REACT TOOL-CALLING AGENT
# -----------------------------------------------------------------
@router.post("/datasets/{dataset_id}/autonomous-agent")
@router.post("/agents/datasets/{dataset_id}/autonomous-agent")
def run_autonomous_agent(
    dataset_id: str,
    payload: Dict[str, Any] = Body(...),
    db: Session = Depends(get_db)
):
    """
    Autonomous ReAct Agent Loop: Solves user-defined analytical goals by dynamically
    selecting tools, executing them in a loop against Pandas/Scikit-learn, and synthesizing answers.
    """
    from app.agents.autonomous_react_agent import autonomous_react_agent

    goal = payload.get("goal", "").strip()
    if not goal:
        raise HTTPException(status_code=400, detail="Goal cannot be empty")
    max_steps = int(payload.get("max_steps", 6))

    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    target_path = None
    selected_sheet = None

    if d:
        selected_sheet = d.selected_sheet
        target_path = d.processed_path or d.original_path
        if not target_path or not os.path.exists(target_path):
            target_path = d.original_path
            if not target_path or not os.path.exists(target_path):
                sample_candidate = os.path.join(settings.SAMPLE_DATA_DIR, d.filename)
                if os.path.exists(sample_candidate):
                    target_path = sample_candidate

    if not target_path or not os.path.exists(target_path):
        # Fallback candidate checks in UPLOAD_DIR and SAMPLE_DATA_DIR
        candidate_paths = [
            os.path.join(settings.UPLOAD_DIR, f"{dataset_id}.csv"),
            os.path.join(settings.UPLOAD_DIR, f"{dataset_id}.xlsx"),
            os.path.join(settings.SAMPLE_DATA_DIR, f"{dataset_id}.csv"),
            os.path.join(settings.SAMPLE_DATA_DIR, f"{dataset_id}.xlsx"),
            os.path.join(settings.SAMPLE_DATA_DIR, "sales_data.csv")
        ]
        for cp in candidate_paths:
            if os.path.exists(cp):
                target_path = cp
                break

    if not target_path or not os.path.exists(target_path):
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found on server")

    try:
        df, _, _ = ImportTools.load_dataframe(target_path, sheet_name=selected_sheet)
        result = autonomous_react_agent.run_goal(df, goal=goal, dataset_id=dataset_id, max_steps=max_steps)
        return result
    except Exception as e:
        logger.error(f"Autonomous agent execution failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Autonomous agent failed: {str(e)}")


