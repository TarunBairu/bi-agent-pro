import os
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

from app.agents.base_agent import BaseAgent
from app.schemas.profiling_schema import DataProfilingInput, DataProfilingOutput, ColumnProfile
from app.tools.profiling_tools import ProfilingTools
from app.tools.import_tools import ImportTools
from app.services.llm_service import llm_service
from app.database import SessionLocal, DatasetModel

class DataProfilingAgent(BaseAgent):
    """
    Data Profiling Agent: Responsible for comprehensive statistical profiling,
    data quality auditing, anomaly/outlier detection via IQR, correlation analysis,
    and business-level quality reporting.
    """
    agent_name: str = "Data Profiling Agent"
    agent_description: str = "Inspects ingested datasets, calculates descriptive statistics, discovers missing values, duplicates, and outliers, and scores overall data quality."
    agent_objective: str = "Perform rigorous mathematical data profiling using Pandas and NumPy, identify hygiene defects, and summarize findings in plain business language."
    available_tools: list = [
        "ProfilingTools.calculate_dataset_overview",
        "ProfilingTools.detect_duplicates",
        "ProfilingTools.calculate_numerical_statistics",
        "ProfilingTools.detect_outliers_iqr",
        "ProfilingTools.calculate_categorical_statistics",
        "ProfilingTools.calculate_correlation_matrix",
        "ProfilingTools.calculate_quality_score",
        "LLMService.explain_data_profiling"
    ]
    input_schema = DataProfilingInput
    output_schema = DataProfilingOutput

    def execute(self, input_data: DataProfilingInput) -> DataProfilingOutput:
        filepath = input_data.filepath
        selected_sheet = input_data.selected_sheet
        filename = None

        # Resolve filepath from database if not explicitly passed
        if not filepath or not os.path.exists(filepath):
            db = SessionLocal()
            try:
                ds = db.query(DatasetModel).filter(DatasetModel.dataset_id == input_data.dataset_id).first()
                if ds:
                    filepath = ds.processed_path or ds.original_path
                    selected_sheet = selected_sheet or ds.selected_sheet
                    filename = ds.filename
            finally:
                db.close()

        if not filepath or not os.path.exists(filepath):
            raise FileNotFoundError(f"Dataset file could not be resolved for ID: {input_data.dataset_id} (path: {filepath})")

        if not filename:
            filename = os.path.basename(filepath)

        # 1. Load DataFrame
        df, _, loaded_sheet = ImportTools.load_dataframe(filepath, sheet_name=selected_sheet)

        # 2. Dataset Overview
        overview = ProfilingTools.calculate_dataset_overview(df)

        # 3. Duplicate Records Detection
        duplicates = ProfilingTools.detect_duplicates(df)

        # 4. Classify Columns
        _, classification = ImportTools.classify_columns(df)
        num_cols = classification["numerical"]
        cat_cols = classification["categorical"]
        date_cols = classification["datetime"]

        # 5. Column-Level Profiling
        columns_profile = {}
        columns_summary_for_llm = []

        for col in df.columns:
            series = df[col]
            missing_count = int(series.isnull().sum())
            missing_pct = round((missing_count / len(series) * 100), 2) if len(series) > 0 else 0.0
            
            # Distinct values count (cardinality: number of distinct items)
            distinct_count = int(series.nunique(dropna=True))
            distinct_pct = round((distinct_count / len(series) * 100), 2) if len(series) > 0 else 0.0
            
            # Truly unique values count (values that appear exactly once in the column)
            clean_s = series.dropna()
            if len(clean_s) > 0:
                counts = clean_s.value_counts()
                unique_count = int((counts == 1).sum())
            else:
                unique_count = 0
            unique_pct = round((unique_count / len(series) * 100), 2) if len(series) > 0 else 0.0
            
            pandas_dtype = str(series.dtype)

            col_profile = {
                "name": str(col),
                "pandas_dtype": pandas_dtype,
                "missing_count": missing_count,
                "missing_percentage": missing_pct,
                "distinct_count": distinct_count,
                "distinct_percentage": distinct_pct,
                "unique_count": unique_count,
                "unique_percentage": unique_pct,
                "numerical_stats": None,
                "outliers": None,
                "categorical_stats": None
            }

            if col in num_cols:
                col_profile["inferred_type"] = "numerical"
                num_stats = ProfilingTools.calculate_numerical_statistics(series)
                outliers_info = ProfilingTools.detect_outliers_iqr(series)
                col_profile["numerical_stats"] = num_stats
                col_profile["outliers"] = outliers_info
                columns_summary_for_llm.append({
                    "column": str(col),
                    "type": "numerical",
                    "missing_pct": missing_pct,
                    "mean": num_stats.get("mean"),
                    "std": num_stats.get("std"),
                    "outliers": outliers_info.get("outlier_count")
                })
            elif col in date_cols:
                col_profile["inferred_type"] = "datetime"
                # Parse sample dates for min/max
                parsed_dates = pd.to_datetime(series, errors="coerce")
                min_d = str(parsed_dates.min()) if parsed_dates.notnull().any() else None
                max_d = str(parsed_dates.max()) if parsed_dates.notnull().any() else None
                col_profile["categorical_stats"] = {
                    "min_date": min_d,
                    "max_date": max_d,
                    "unique_dates": unique_count
                }
                columns_summary_for_llm.append({
                    "column": str(col),
                    "type": "datetime",
                    "missing_pct": missing_pct,
                    "range": f"{min_d} to {max_d}"
                })
            else:
                col_profile["inferred_type"] = "categorical"
                cat_stats = ProfilingTools.calculate_categorical_statistics(series)
                col_profile["categorical_stats"] = cat_stats
                columns_summary_for_llm.append({
                    "column": str(col),
                    "type": "categorical",
                    "missing_pct": missing_pct,
                    "unique_count": unique_count,
                    "top_category": cat_stats.get("most_frequent")
                })

            columns_profile[str(col)] = ColumnProfile(**col_profile)

        # 6. Correlation Matrix
        correlations = ProfilingTools.calculate_correlation_matrix(df)

        # 7. Quality Scoring & Recommendations
        # Convert ColumnProfile objects to dict for quality score calculation
        cols_dict_for_scoring = {k: v.model_dump() for k, v in columns_profile.items()}
        quality_score, recommendations = ProfilingTools.calculate_quality_score(
            overview=overview,
            duplicates=duplicates,
            column_analyses=cols_dict_for_scoring
        )

        # 8. Business-level AI Explanation
        ai_insights = llm_service.explain_data_profiling(
            overview=overview,
            duplicates=duplicates,
            quality_score=quality_score,
            recommendations=recommendations,
            columns_summary=columns_summary_for_llm
        )

        generation_engine = "live_llm" if ("Grounded Analysis" not in ai_insights) else "rule_grounded"

        return DataProfilingOutput(
            dataset_id=input_data.dataset_id,
            filename=filename,
            overview=overview,
            duplicates=duplicates,
            columns_profile=columns_profile,
            correlations=correlations,
            quality_score=quality_score,
            recommended_cleaning=recommendations,
            ai_insights_summary=ai_insights,
            generation_engine=generation_engine,
            status="success"
        )
