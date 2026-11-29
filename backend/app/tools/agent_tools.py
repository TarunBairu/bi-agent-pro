import json
import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

from app.tools.import_tools import ImportTools
from app.tools.profiling_tools import ProfilingTools
from app.tools.cleaning_tools import CleaningTools
from app.tools.analysis_tools import AnalysisTools

logger = logging.getLogger("bi_agent_pro.agent_tools")

# Standard OpenAI / Groq Function Calling Tool Definitions
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_schema_and_preview",
            "description": "Inspect the active dataset schema: column names, inferred datatypes, total row count, missing cell counts, and a 5-row sample preview.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compute_kpis",
            "description": "Compute foundational Key Performance Indicators (Total, Mean, Min, Max, Standard Deviation) for specified numerical columns.",
            "parameters": {
                "type": "object",
                "properties": {
                    "columns": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional list of numerical column names. If omitted, computes KPIs for all numerical columns."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "detect_outliers",
            "description": "Detect statistical outliers in a numerical column using the Interquartile Range (IQR) method (Q1 - 1.5*IQR to Q3 + 1.5*IQR). Returns outlier counts, bounds, and sample values.",
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {
                        "type": "string",
                        "description": "The numerical column name to evaluate for outliers."
                    }
                },
                "required": ["column"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_group_breakdown",
            "description": "Aggregate a numerical metric grouped by a categorical dimension (e.g. Sales by Region, Revenue by City). Returns sums, averages, counts, percentage shares, and top/bottom performers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "dimension": {
                        "type": "string",
                        "description": "The categorical column name to group by (e.g. 'City', 'Region', 'Category')."
                    },
                    "metric": {
                        "type": "string",
                        "description": "The numerical column name to aggregate (e.g. 'Revenue', 'Sales', 'Profit')."
                    },
                    "top_n": {
                        "type": "integer",
                        "description": "Number of top groups to return (default: 8)."
                    }
                },
                "required": ["dimension", "metric"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_trend_analysis",
            "description": "Analyze longitudinal trajectory over time. Groups records by datetime periodicity and calculates net growth rate percentage and chronological timeline points.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date_column": {
                        "type": "string",
                        "description": "The datetime column name. If omitted, uses the first detected datetime column."
                    },
                    "metric": {
                        "type": "string",
                        "description": "The numerical metric to analyze over time."
                    },
                    "periodicity": {
                        "type": "string",
                        "enum": ["daily", "monthly", "yearly"],
                        "description": "Grouping granularity (default: 'monthly')."
                    }
                },
                "required": ["metric"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_anomaly_detection",
            "description": "Execute unsupervised multivariate anomaly detection using Scikit-learn IsolationForest across multiple numerical features.",
            "parameters": {
                "type": "object",
                "properties": {
                    "columns": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional list of numerical columns to analyze jointly. If omitted, uses top numerical columns."
                    },
                    "contamination": {
                        "type": "number",
                        "description": "Expected proportion of outliers in the dataset (default: 0.03 for 3%)."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "fit_predictive_regression",
            "description": "Fit a Scikit-learn Linear Regression model between an independent feature (X) and a target dependent metric (Y). Returns R^2 score, slope, intercept, and equation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "predictor_x": {
                        "type": "string",
                        "description": "The independent feature column name (e.g. 'Discount', 'StudyHours')."
                    },
                    "target_y": {
                        "type": "string",
                        "description": "The dependent target column name to predict (e.g. 'Sales', 'ExamScore')."
                    }
                },
                "required": ["predictor_x", "target_y"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_correlations",
            "description": "Compute Pearson correlation coefficients between numerical variables to uncover positive or negative linear relationships.",
            "parameters": {
                "type": "object",
                "properties": {
                    "columns": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional list of numerical columns to correlate."
                    }
                },
                "required": []
            }
        }
    }
]


class AgentToolDispatcher:
    """
    Executes tool calls deterministically in Python against in-memory Pandas DataFrames.
    Guarantees 100% mathematical accuracy without hallucination.
    """

    @staticmethod
    def execute(tool_name: str, arguments: Dict[str, Any], df: pd.DataFrame) -> Dict[str, Any]:
        """
        Dispatches a tool call by name and returns structured observation results.
        """
        try:
            _, classification = ImportTools.classify_columns(df)
            num_cols = classification.get("numerical", [])
            cat_cols = classification.get("categorical", [])
            date_cols = classification.get("datetime", [])

            if tool_name == "get_schema_and_preview":
                overview = ProfilingTools.calculate_dataset_overview(df)
                preview = ImportTools.extract_preview(df, n_rows=5)
                return {
                    "status": "success",
                    "total_rows": overview.get("total_rows"),
                    "total_columns": overview.get("total_columns"),
                    "missing_cells_percentage": overview.get("missing_cells_percentage"),
                    "numerical_columns": num_cols,
                    "categorical_columns": cat_cols,
                    "datetime_columns": date_cols,
                    "sample_records": preview
                }

            elif tool_name == "compute_kpis":
                cols = arguments.get("columns") or num_cols
                valid_cols = [c for c in cols if c in df.columns and c in num_cols]
                if not valid_cols:
                    return {"status": "warning", "message": "No valid numerical columns specified", "available_columns": num_cols}
                kpis = AnalysisTools.calculate_kpis(df, valid_cols)
                return {"status": "success", "kpis": kpis}

            elif tool_name == "detect_outliers":
                col = arguments.get("column")
                if not col or col not in df.columns:
                    return {"status": "error", "error": f"Column '{col}' not found in dataset. Available numerical: {num_cols}"}
                outliers = ProfilingTools.detect_outliers_iqr(df[col])
                return {"status": "success", "column": col, "outliers": outliers}

            elif tool_name == "run_group_breakdown":
                dim = arguments.get("dimension")
                metric = arguments.get("metric")
                top_n = int(arguments.get("top_n", 8))
                if not dim or dim not in df.columns:
                    return {"status": "error", "error": f"Dimension '{dim}' not found. Available categories: {cat_cols}"}
                if not metric or metric not in df.columns:
                    return {"status": "error", "error": f"Metric '{metric}' not found. Available numerical: {num_cols}"}
                breakdown = AnalysisTools.perform_group_analysis(df, dim, metric, top_n=top_n)
                return {"status": "success", "breakdown": breakdown}

            elif tool_name == "run_trend_analysis":
                metric = arguments.get("metric")
                date_col = arguments.get("date_column") or (date_cols[0] if date_cols else None)
                periodicity = arguments.get("periodicity", "monthly")
                if not metric or metric not in df.columns:
                    return {"status": "error", "error": f"Metric '{metric}' not found. Available numerical: {num_cols}"}
                if not date_col or date_col not in df.columns:
                    return {"status": "error", "error": "No valid datetime column found for trend analysis."}
                trend = AnalysisTools.perform_trend_analysis(df, date_col, metric, periodicity=periodicity)
                return {"status": "success", "trend": trend}

            elif tool_name == "run_anomaly_detection":
                cols = arguments.get("columns") or num_cols
                valid_cols = [c for c in cols if c in df.columns and c in num_cols]
                if len(valid_cols) == 0:
                    return {"status": "error", "error": "No numerical features available for IsolationForest."}
                contamination = float(arguments.get("contamination", 0.03))
                anomalies = AnalysisTools.detect_anomalies_isolation_forest(df, valid_cols, contamination=contamination)
                return {"status": "success", "anomaly_detection": anomalies}

            elif tool_name == "fit_predictive_regression":
                x_col = arguments.get("predictor_x")
                y_col = arguments.get("target_y")
                if not x_col or x_col not in df.columns:
                    return {"status": "error", "error": f"Predictor '{x_col}' not found. Available numerical: {num_cols}"}
                if not y_col or y_col not in df.columns:
                    return {"status": "error", "error": f"Target '{y_col}' not found. Available numerical: {num_cols}"}
                pred = AnalysisTools.fit_predictive_regression(df, x_col, y_col)
                return {"status": "success", "regression": pred}

            elif tool_name == "calculate_correlations":
                cols = arguments.get("columns") or num_cols
                valid_cols = [c for c in cols if c in df.columns and c in num_cols]
                corr = ProfilingTools.calculate_correlation_matrix(df, valid_cols)
                return {"status": "success", "correlations": corr}

            else:
                return {"status": "error", "error": f"Unknown tool '{tool_name}'"}

        except Exception as e:
            logger.error(f"Error executing agent tool '{tool_name}': {e}", exc_info=True)
            return {"status": "error", "error": str(e)}
