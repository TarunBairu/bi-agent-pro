import os
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

from app.agents.base_agent import BaseAgent
from app.schemas.analysis_schema import (
    DataAnalysisInput, DataAnalysisOutput, KPIMetric, GroupAnalysis,
    TrendAnalysis, AnomalyAnalysis, PredictiveAnalysis
)
from app.tools.analysis_tools import AnalysisTools
from app.tools.import_tools import ImportTools
from app.services.llm_service import llm_service
from app.config import settings
from app.database import SessionLocal, DatasetModel

class DataAnalysisAgent(BaseAgent):
    """
    Data Analysis Agent: Responsible for computing descriptive KPIs,
    group-wise dimensional breakdowns, longitudinal trend patterns,
    IsolationForest anomaly detection, and Scikit-learn predictive modeling.
    """
    agent_name: str = "Data Analysis Agent"
    agent_description: str = "Performs advanced statistical, group-wise, trend, and anomaly analysis on cleaned data using Pandas, NumPy, and Scikit-learn."
    agent_objective: str = "Derive KPIs, evaluate dimensional concentrations, detect anomalies using IsolationForest, model predictive relationships, and explain findings in business language."
    available_tools: list = [
        "AnalysisTools.calculate_kpis",
        "AnalysisTools.perform_group_analysis",
        "AnalysisTools.perform_trend_analysis",
        "AnalysisTools.detect_anomalies_isolation_forest",
        "AnalysisTools.perform_predictive_regression",
        "AnalysisTools.calculate_distribution_bins",
        "LLMService.explain_data_analysis"
    ]
    input_schema = DataAnalysisInput
    output_schema = DataAnalysisOutput

    def execute(self, input_data: DataAnalysisInput) -> DataAnalysisOutput:
        filepath = input_data.filepath

        # 1. Resolve dataset file path (prefer cleaned/processed version)
        if not filepath or not os.path.exists(filepath):
            # Check processed directory
            candidate_cleaned = os.path.join(settings.PROCESSED_DIR, f"{input_data.dataset_id}_cleaned.csv")
            if os.path.exists(candidate_cleaned):
                filepath = candidate_cleaned
            else:
                db = SessionLocal()
                try:
                    ds = db.query(DatasetModel).filter(DatasetModel.dataset_id == input_data.dataset_id).first()
                    if ds:
                        filepath = ds.processed_path or ds.original_path
                finally:
                    db.close()

        if not filepath or not os.path.exists(filepath):
            raise FileNotFoundError(f"Cleaned dataset could not be resolved for ID: {input_data.dataset_id} (path: {filepath})")

        # 2. Load dataset
        df, _, _ = ImportTools.load_dataframe(filepath)
        if len(df) == 0:
            raise ValueError("Dataset is empty. Cannot perform analysis.")

        # 3. Dynamic Column Classification
        _, classification = ImportTools.classify_columns(df)
        num_cols = classification["numerical"]
        cat_cols = classification["categorical"]
        date_cols = classification["datetime"]

        # Filter suitable categorical columns (between 2 and 30 distinct values)
        suitable_cat_cols = []
        for c in cat_cols:
            n_unique = df[c].nunique()
            if 2 <= n_unique <= 30:
                suitable_cat_cols.append(c)

        # 4. KPI Calculations
        kpis_raw = AnalysisTools.calculate_kpis(df, num_cols[:6])
        kpis = [KPIMetric(**k) for k in kpis_raw]

        # Determine target metric
        target_metric = input_data.target_metric or (num_cols[0] if num_cols else None)

        # 5. Group Breakdowns
        primary_breakdown = None
        secondary_breakdown = None

        primary_dim = input_data.dimension or (suitable_cat_cols[0] if suitable_cat_cols else (cat_cols[0] if cat_cols else None))
        if primary_dim and target_metric:
            grp_dict = AnalysisTools.perform_group_analysis(df, primary_dim, target_metric, top_n=8)
            if grp_dict:
                primary_breakdown = GroupAnalysis(**grp_dict)

        # Secondary breakdown if another dimension exists
        if len(suitable_cat_cols) > 1 and target_metric:
            sec_dim = suitable_cat_cols[1]
            sec_metric = num_cols[1] if len(num_cols) > 1 else target_metric
            sec_grp_dict = AnalysisTools.perform_group_analysis(df, sec_dim, sec_metric, top_n=8)
            if sec_grp_dict:
                secondary_breakdown = GroupAnalysis(**sec_grp_dict)

        # 6. Trend / Time-series Analysis
        trend_dict = {"has_trend": False}
        if date_cols and num_cols:
            trend_dict = AnalysisTools.perform_trend_analysis(df, date_cols[0], num_cols[:3])
        trend_analysis = TrendAnalysis(**trend_dict)

        # 7. Anomaly Detection (IsolationForest)
        anomaly_dict = AnalysisTools.detect_anomalies_isolation_forest(df, num_cols[:5], contamination=0.02)
        anomaly_detection = AnomalyAnalysis(**anomaly_dict)

        # 8. Predictive Modeling (Linear Regression)
        predictive_model = None
        if input_data.run_regression and len(num_cols) >= 2:
            # Pick two features with correlation if possible, or first two numeric
            x_col = num_cols[0]
            y_col = num_cols[1]
            pred_dict = AnalysisTools.perform_predictive_regression(df, x_col, y_col)
            if pred_dict.get("valid_model"):
                predictive_model = PredictiveAnalysis(**pred_dict)

        # 9. Histogram Distributions
        distributions = {}
        for col in num_cols[:3]:
            distributions[col] = AnalysisTools.calculate_distribution_bins(df[col], bins=8)

        # 10. AI Analytics Synthesis
        narrative = llm_service.explain_data_analysis(
            kpis=kpis_raw,
            primary_breakdown=primary_breakdown.model_dump() if primary_breakdown else None,
            trend=trend_dict,
            anomalies=anomaly_dict,
            predictive=predictive_model.model_dump() if predictive_model else None
        )
        generation_engine = "live_llm" if ("Grounded Analysis" not in narrative) else "rule_grounded"

        return DataAnalysisOutput(
            dataset_id=input_data.dataset_id,
            kpis=kpis,
            primary_dimension_breakdown=primary_breakdown,
            secondary_dimension_breakdown=secondary_breakdown,
            trend_analysis=trend_analysis,
            anomaly_detection=anomaly_detection,
            predictive_model=predictive_model,
            distributions=distributions,
            ai_analysis_narrative=narrative,
            generation_engine=generation_engine,
            status="success"
        )
