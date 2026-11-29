import os
import json
import shutil
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db, DatasetModel
from app.agents.data_import_agent import DataImportAgent
from app.tools.import_tools import ImportTools
from app.config import settings

router = APIRouter(prefix="/datasets", tags=["Datasets"])
import_agent = DataImportAgent()

@router.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    sheet_name: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload CSV or Excel file, validate format, and trigger Data Import Agent.
    """
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".csv", ".xlsx", ".xls"]:
        raise HTTPException(status_code=400, detail=f"Unsupported format '{ext}'. Allowed: .csv, .xlsx, .xls")

    # Generate unique ID
    dataset_id = ImportTools.generate_dataset_id()
    temp_path = os.path.join(settings.UPLOAD_DIR, f"temp_{dataset_id}_{file.filename}")

    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Run Data Import Agent
        result = import_agent.run({
            "filepath": temp_path,
            "original_filename": file.filename,
            "sheet_name": sheet_name,
            "dataset_id": dataset_id
        })

        if result.get("status") == "failed":
            raise HTTPException(status_code=400, detail=result.get("error", "Import failed"))

        # Save to database
        db_dataset = DatasetModel(
            dataset_id=dataset_id,
            filename=file.filename,
            original_path=result["original_path"],
            file_format=result["file_format"],
            selected_sheet=result.get("selected_sheet"),
            sheets_available=json.dumps(result.get("sheets_available")) if result.get("sheets_available") else None,
            rows=result["rows"],
            columns=result["columns"],
            column_names=json.dumps(result["column_names"]),
            data_types=json.dumps(result["data_types"]),
            column_types_summary=json.dumps(result["column_types_summary"]),
            preview_data=json.dumps(result["preview"])
        )
        db.add(db_dataset)
        db.commit()
        db.refresh(db_dataset)

        return result
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@router.get("")
def list_datasets(db: Session = Depends(get_db)):
    """
    List all uploaded datasets with summary dimensions.
    """
    datasets = db.query(DatasetModel).order_by(DatasetModel.created_at.desc()).all()
    results = []
    for d in datasets:
        results.append({
            "dataset_id": d.dataset_id,
            "filename": d.filename,
            "file_format": d.file_format,
            "rows": d.rows,
            "columns": d.columns,
            "selected_sheet": d.selected_sheet,
            "sheets_available": json.loads(d.sheets_available) if d.sheets_available else None,
            "column_types_summary": json.loads(d.column_types_summary) if d.column_types_summary else None,
            "processed": bool(d.processed_path),
            "created_at": d.created_at.isoformat() if d.created_at else None
        })
    return {"total": len(results), "datasets": results}

@router.get("/{dataset_id}")
def get_dataset(dataset_id: str, db: Session = Depends(get_db)):
    """
    Get detailed metadata for a single dataset.
    """
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    return {
        "dataset_id": d.dataset_id,
        "filename": d.filename,
        "file_format": d.file_format,
        "rows": d.rows,
        "columns": d.columns,
        "column_names": json.loads(d.column_names) if d.column_names else [],
        "data_types": json.loads(d.data_types) if d.data_types else {},
        "column_types_summary": json.loads(d.column_types_summary) if d.column_types_summary else {},
        "sheets_available": json.loads(d.sheets_available) if d.sheets_available else None,
        "selected_sheet": d.selected_sheet,
        "original_path": d.original_path,
        "processed_path": d.processed_path,
        "created_at": d.created_at.isoformat() if d.created_at else None
    }

@router.get("/{dataset_id}/preview")
def preview_dataset(
    dataset_id: str,
    limit: int = Query(25, ge=1, le=100),
    use_cleaned: bool = Query(True),
    db: Session = Depends(get_db)
):
    """
    Returns preview rows of either original or cleaned dataset.
    """
    d = db.query(DatasetModel).filter(DatasetModel.dataset_id == dataset_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Dataset not found")

    target_path = (d.processed_path if (use_cleaned and d.processed_path) else d.original_path)
    if not os.path.exists(target_path):
        target_path = d.original_path

    df, _, _ = ImportTools.load_dataframe(target_path, sheet_name=d.selected_sheet)
    preview = ImportTools.extract_preview(df, n_rows=limit)
    return {
        "dataset_id": dataset_id,
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "is_cleaned": bool(target_path == d.processed_path),
        "columns": [str(c) for c in df.columns],
        "rows": preview
    }

@router.post("/load-sample/{sample_name}")
def load_sample_dataset(sample_name: str, db: Session = Depends(get_db)):
    """
    Instant loader for sample datasets: 'sales', 'student', or 'employee'.
    """
    name_map = {
        "sales": ("sales_data.csv", "sales_data.csv"),
        "sales_excel": ("sales_data.xlsx", "sales_data.xlsx"),
        "student": ("student_performance.csv", "student_performance.csv"),
        "employee": ("employee_analytics.csv", "employee_analytics.csv"),
        "ecommerce": ("ecommerce_orders_raw.csv", "ecommerce_orders_raw.csv"),
        "ecommerce_excel": ("ecommerce_orders_workbook.xlsx", "ecommerce_orders_workbook.xlsx"),
        "dairy": ("dairy_collection_raw.csv", "dairy_collection_raw.csv"),
        "dairy_excel": ("dairy_collection_operations.xlsx", "dairy_collection_operations.xlsx"),
        "realtime_sales": ("realtime_enterprise_sales_2026.csv", "realtime_enterprise_sales_2026.csv"),
        "realtime_sales_excel": ("realtime_enterprise_sales_2026.xlsx", "realtime_enterprise_sales_2026.xlsx"),
        "milk_large": ("large_scale_dairy_milk_sales.csv", "large_scale_dairy_milk_sales.csv"),
        "milk_large_excel": ("large_scale_dairy_milk_sales.xlsx", "large_scale_dairy_milk_sales.xlsx")
    }

    if sample_name.lower() not in name_map:
        raise HTTPException(status_code=400, detail=f"Invalid sample name '{sample_name}'. Options: {list(name_map.keys())}")

    filename, base_name = name_map[sample_name.lower()]
    sample_file_path = os.path.join(settings.SAMPLE_DATA_DIR, base_name)
    if not os.path.exists(sample_file_path):
        raise HTTPException(status_code=404, detail=f"Sample file not found at {sample_file_path}")

    dataset_id = f"sample_{sample_name.lower()}_{ImportTools.generate_dataset_id()[:6]}"

    result = import_agent.run({
        "filepath": sample_file_path,
        "original_filename": filename,
        "dataset_id": dataset_id
    })

    db_dataset = DatasetModel(
        dataset_id=dataset_id,
        filename=filename,
        original_path=result["original_path"],
        file_format=result["file_format"],
        selected_sheet=result.get("selected_sheet"),
        sheets_available=json.dumps(result.get("sheets_available")) if result.get("sheets_available") else None,
        rows=result["rows"],
        columns=result["columns"],
        column_names=json.dumps(result["column_names"]),
        data_types=json.dumps(result["data_types"]),
        column_types_summary=json.dumps(result["column_types_summary"]),
        preview_data=json.dumps(result["preview"])
    )
    db.add(db_dataset)
    db.commit()

    return {
        "status": "success",
        "message": f"Sample dataset '{sample_name}' loaded successfully",
        "dataset": result
    }
