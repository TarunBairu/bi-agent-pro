from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class DataProfilingInput(BaseModel):
    dataset_id: str = Field(..., description="Unique dataset identifier")
    filepath: Optional[str] = Field(None, description="Optional path to dataset file; resolved from database if omitted")
    selected_sheet: Optional[str] = Field(None, description="Excel sheet name if applicable")

class ColumnProfile(BaseModel):
    name: str
    inferred_type: str  # numerical, categorical, datetime, boolean
    pandas_dtype: str
    missing_count: int
    missing_percentage: float
    distinct_count: int = Field(..., description="Number of distinct values (nunique)")
    distinct_percentage: float = Field(..., description="Percentage of distinct values out of total rows")
    unique_count: int = Field(..., description="Number of truly unique values that appear exactly once")
    unique_percentage: float = Field(..., description="Percentage of truly unique values that appear exactly once")
    numerical_stats: Optional[Dict[str, Any]] = None
    outliers: Optional[Dict[str, Any]] = None
    categorical_stats: Optional[Dict[str, Any]] = None

class DataProfilingOutput(BaseModel):
    dataset_id: str
    filename: Optional[str] = None
    overview: Dict[str, Any]
    duplicates: Dict[str, Any]
    columns_profile: Dict[str, ColumnProfile]
    correlations: Dict[str, Any]
    quality_score: float
    recommended_cleaning: List[str]
    ai_insights_summary: Optional[str] = None
    generation_engine: Optional[str] = "live_llm"
    status: str = "success"
    error: Optional[str] = None
    execution_duration_seconds: Optional[float] = None
