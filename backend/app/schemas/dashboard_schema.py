from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class KPICard(BaseModel):
    id: str
    title: str
    value: str
    raw_value: float
    subtitle: str
    badge: str
    badge_color: str
    icon: str

class ChartSeries(BaseModel):
    key: str
    name: str
    color: str

class ChartConfig(BaseModel):
    id: str
    type: str  # bar, line, donut, scatter, histogram, area
    title: str
    description: str
    data: List[Dict[str, Any]]
    x_axis_key: Optional[str] = None
    y_axis_key: Optional[str] = None
    series: Optional[List[ChartSeries]] = None
    data_key: Optional[str] = None
    name_key: Optional[str] = None

class BusinessInsight(BaseModel):
    id: str
    title: str
    insight: str
    evidence: str
    business_interpretation: str
    actionable_recommendation: str
    category: str = "Performance"  # Performance, Risk, Growth, Concentration
    impact_level: str = "High"  # High, Medium, Strategic
    source_engine: Optional[str] = "live_llm"  # "live_llm" or "rule_grounded"

class DashboardInput(BaseModel):
    dataset_id: str = Field(..., description="Unique dataset identifier")
    filepath: Optional[str] = Field(None, description="Optional path to cleaned dataset")
    profile_report: Optional[Dict[str, Any]] = Field(None, description="Profiling report metrics")
    analysis_results: Optional[Dict[str, Any]] = Field(None, description="Data analysis output metrics")

class DashboardOutput(BaseModel):
    dataset_id: str
    kpi_cards: List[KPICard]
    charts: List[ChartConfig]
    business_insights: List[BusinessInsight]
    executive_summary: str
    generation_engine: Optional[str] = "live_llm"  # "live_llm" or "rule_grounded"
    status: str = "success"
    message: str = "Dashboard and business insights successfully generated."
    error: Optional[str] = None
    execution_duration_seconds: Optional[float] = None
