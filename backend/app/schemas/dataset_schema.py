from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class DataImportInput(BaseModel):
    filepath: str = Field(..., description="Absolute or relative path to the uploaded file")
    original_filename: str = Field(..., description="Original filename uploaded by the user")
    sheet_name: Optional[str] = Field(None, description="Selected sheet name for Excel workbooks")
    dataset_id: Optional[str] = Field(None, description="Optional pre-generated dataset ID")

class ColumnSummary(BaseModel):
    numerical: List[str] = []
    categorical: List[str] = []
    datetime: List[str] = []

class DataImportOutput(BaseModel):
    dataset_id: str
    filename: str
    file_format: str
    rows: int
    columns: int
    column_names: List[str]
    data_types: Dict[str, str]
    column_types_summary: Dict[str, List[str]]
    sheets_available: Optional[List[str]] = None
    selected_sheet: Optional[str] = None
    preview: List[Dict[str, Any]]
    original_path: str
    status: str = "success"
    message: Optional[str] = "Dataset successfully imported and registered."
    execution_duration_seconds: Optional[float] = None
