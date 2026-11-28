import os
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db, DatasetModel
from app.services.workflow_service import workflow_service
from app.services.report_service import report_service
from app.agents.orchestrator_agent import OrchestratorAgent

router = APIRouter(prefix="/reports", tags=["Report Center"])
orchestrator = OrchestratorAgent()

def _ensure_dataset_workflow(dataset_id: str, db: Session):
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    wf_state = workflow_service.get_latest_workflow_for_dataset(dataset_id)
    if not wf_state or not wf_state.dashboard_data:
        # Run workflow if missing
        wf_res = orchestrator.run_full_workflow(dataset_id)
        if wf_res.status == "failed":
            raise HTTPException(status_code=500, detail=f"Failed to generate reports: {wf_res.error}")
        wf_state = wf_res.state
    return d, wf_state

@router.get("/{dataset_id}/pdf")
def download_pdf_report(
    dataset_id: str,
    report_type: str = Query("complete", pattern="^(complete|profiling|cleaning|analysis)$"),
    db: Session = Depends(get_db)
):
    """
    Generates and returns an executive PDF report.
    """
    d, wf_state = _ensure_dataset_workflow(dataset_id, db)

    pdf_path = report_service.generate_pdf_report(
        dataset_id=dataset_id,
        filename=d.filename,
        profile_data=wf_state.profile_report,
        cleaning_data=wf_state.cleaning_report,
        analysis_data=wf_state.analysis_results,
        dashboard_data=wf_state.dashboard_data,
        report_type=report_type
    )

    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=500, detail="PDF generation failed")

    return FileResponse(
        pdf_path,
        filename=os.path.basename(pdf_path),
        media_type="application/pdf"
    )

@router.get("/{dataset_id}/excel")
def download_excel_report(dataset_id: str, db: Session = Depends(get_db)):
    """
    Generates and returns a comprehensive multi-tab Excel workbook report.
    """
    d, wf_state = _ensure_dataset_workflow(dataset_id, db)

    cleaned_csv = wf_state.cleaned_dataset.get("cleaned_csv_path") if wf_state.cleaned_dataset else d.processed_path
    xlsx_path = report_service.generate_excel_report(
        dataset_id=dataset_id,
        filename=d.filename,
        cleaned_csv_path=cleaned_csv,
        profile_data=wf_state.profile_report,
        analysis_data=wf_state.analysis_results,
        dashboard_data=wf_state.dashboard_data
    )

    if not os.path.exists(xlsx_path):
        raise HTTPException(status_code=500, detail="Excel generation failed")

    return FileResponse(
        xlsx_path,
        filename=os.path.basename(xlsx_path),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

@router.get("/{dataset_id}/complete")
def download_complete_report(
    dataset_id: str,
    format: str = Query("pdf", pattern="^(pdf|excel)$"),
    db: Session = Depends(get_db)
):
    """
    Downloads complete analytics report in chosen format.
    """
    if format == "pdf":
        return download_pdf_report(dataset_id, "complete", db)
    else:
        return download_excel_report(dataset_id, db)

@router.get("/{dataset_id}/profiling")
def download_profiling_report(dataset_id: str, db: Session = Depends(get_db)):
    return download_pdf_report(dataset_id, "profiling", db)

@router.get("/{dataset_id}/cleaning")
def download_cleaning_report(dataset_id: str, db: Session = Depends(get_db)):
    return download_pdf_report(dataset_id, "cleaning", db)

@router.get("/{dataset_id}/analysis")
def download_analysis_report(dataset_id: str, db: Session = Depends(get_db)):
    return download_pdf_report(dataset_id, "analysis", db)
