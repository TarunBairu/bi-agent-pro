from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class DataAnalysisInput(BaseModel):
    dataset_id: str = Field(..., description="Unique dataset identifier")
    filepath: Optional[str] = Field(None, description="Optional path to cleaned dataset; resolved from DB/processed dir if omitted")
    target_metric: Optional[str] = Field(None, description="Optional target numerical column for analysis")
    dimension: Optional[str] = Field(None, description="Optional primary categorical dimension")
    run_regression: bool = Field(True, description="Whether to fit Scikit-learn predictive linear regression")

class KPIMetric(BaseModel):
    metric_name: str
    total: float
    average: float
    max: float
    min: float
    std: float
    record_count: int

class GroupAnalysis(BaseModel):
    dimension: str
    metric: str
    groups: List[Dict[str, Any]]
    top_performer: Optional[str] = None
    top_performer_share: Optional[float] = None

class TrendAnalysis(BaseModel):
    has_trend: bool = False
    date_column: Optional[str] = None
    primary_metric: Optional[str] = None
    periodicity: Optional[str] = None
    growth_rate_percentage: Optional[float] = None
    timeline: List[Dict[str, Any]] = []

class AnomalyAnalysis(BaseModel):
    total_anomalies: int = 0
    anomaly_percentage: float = 0.0
    columns_analyzed: List[str] = []
    algorithm: str = "IsolationForest"
    contamination_rate: float = 0.02
    anomalous_samples: List[Dict[str, Any]] = []

class PredictiveAnalysis(BaseModel):
    valid_model: bool = False
    predictor_feature: Optional[str] = None
    target_feature: Optional[str] = None
    r2_score: Optional[float] = None
    slope: Optional[float] = None
    intercept: Optional[float] = None
    relationship_summary: Optional[str] = None
    regression_line: Optional[List[Dict[str, Any]]] = None

class DataAnalysisOutput(BaseModel):
    dataset_id: str
    kpis: List[KPIMetric]
    primary_dimension_breakdown: Optional[GroupAnalysis] = None
    secondary_dimension_breakdown: Optional[GroupAnalysis] = None
    trend_analysis: TrendAnalysis
    anomaly_detection: AnomalyAnalysis
    predictive_model: Optional[PredictiveAnalysis] = None
    distributions: Dict[str, List[Dict[str, Any]]] = {}
    ai_analysis_narrative: Optional[str] = None
    generation_engine: Optional[str] = "live_llm"
    status: str = "success"
    message: str = "Data analysis successfully computed."
    error: Optional[str] = None
    execution_duration_seconds: Optional[float] = None
