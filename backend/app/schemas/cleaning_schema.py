from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class CleaningOperation(BaseModel):
    operation_type: str = Field(..., description="Type of cleaning operation (e.g., remove_duplicates, handle_missing, handle_outliers, standardize_column_names, strip_whitespace, convert_type, drop_columns)")
    column: Optional[str] = Field(None, description="Target column name")
    strategy: Optional[str] = Field(None, description="Strategy name: mean, median, mode, custom, cap, drop, retain")
    value: Optional[Any] = Field(None, description="Custom fill value or target parameter")
    target_type: Optional[str] = Field(None, description="Target datatype for conversions: numeric, datetime, string")

class DataCleaningInput(BaseModel):
    dataset_id: str = Field(..., description="Dataset ID to clean")
    filepath: Optional[str] = Field(None, description="Optional path to raw dataset file")
    selected_sheet: Optional[str] = Field(None, description="Excel sheet name if applicable")
    mode: str = Field("auto", description="Cleaning mode: 'auto' (recommended by profiling) or 'manual'")
    manual_operations: Optional[List[CleaningOperation]] = Field(None, description="Custom list of cleaning operations for manual mode")
    profile_report: Optional[Dict[str, Any]] = Field(None, description="Optional pre-computed profile report to base automatic cleaning on")

class CleaningComparison(BaseModel):
    original_rows: int
    cleaned_rows: int
    rows_removed: int
    original_columns: int
    cleaned_columns: int
    columns_removed: int
    original_missing_cells: int
    cleaned_missing_cells: int
    missing_cells_imputed_or_handled: int

class DataCleaningOutput(BaseModel):
    dataset_id: str
    mode: str
    original_path: str
    cleaned_csv_path: str
    cleaned_excel_path: str
    operations_applied: List[Dict[str, Any]]
    comparison: CleaningComparison
    preview: List[Dict[str, Any]]
    executive_summary: Optional[str] = None
    generation_engine: Optional[str] = "live_llm"
    status: str = "success"
    message: str = "Dataset successfully cleaned."
    error: Optional[str] = None
    execution_duration_seconds: Optional[float] = None
