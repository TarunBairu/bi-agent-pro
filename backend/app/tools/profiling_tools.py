import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple

class ProfilingTools:
    """
    Mathematical and statistical profiling tools using Pandas and NumPy.
    Strictly deterministic calculations without LLM fabrication.
    """

    @staticmethod
    def calculate_dataset_overview(df: pd.DataFrame) -> Dict[str, Any]:
        memory_usage_bytes = int(df.memory_usage(deep=True).sum())
        memory_usage_mb = round(memory_usage_bytes / (1024 * 1024), 2)
        total_cells = df.shape[0] * df.shape[1]
        total_missing = int(df.isnull().sum().sum())
        missing_percentage = round((total_missing / total_cells * 100), 2) if total_cells > 0 else 0.0

        return {
            "total_rows": int(df.shape[0]),
            "total_columns": int(df.shape[1]),
            "memory_usage_bytes": memory_usage_bytes,
            "memory_usage_mb": memory_usage_mb,
            "total_cells": total_cells,
            "total_missing_cells": total_missing,
            "missing_cells_percentage": missing_percentage
        }

    @staticmethod
    def detect_duplicates(df: pd.DataFrame) -> Dict[str, Any]:
        duplicate_count = int(df.duplicated().sum())
        duplicate_percentage = round((duplicate_count / len(df) * 100), 2) if len(df) > 0 else 0.0
        return {
            "duplicate_rows_count": duplicate_count,
            "duplicate_percentage": duplicate_percentage,
            "has_duplicates": duplicate_count > 0
        }

    @staticmethod
    def calculate_numerical_statistics(series: pd.Series) -> Dict[str, Any]:
        clean_s = series.dropna()
        if len(clean_s) == 0:
            return {
                "count": 0, "mean": None, "median": None, "mode": None,
                "std": None, "var": None, "min": None, "max": None,
                "q1": None, "q2": None, "q3": None, "iqr": None,
                "skewness": None, "kurtosis": None
            }

        mean_val = float(clean_s.mean())
        median_val = float(clean_s.median())
        mode_series = clean_s.mode()
        mode_val = float(mode_series.iloc[0]) if not mode_series.empty else None
        std_val = float(clean_s.std()) if len(clean_s) > 1 else 0.0
        var_val = float(clean_s.var()) if len(clean_s) > 1 else 0.0
        min_val = float(clean_s.min())
        max_val = float(clean_s.max())
        q1_val = float(clean_s.quantile(0.25))
        q2_val = float(clean_s.quantile(0.50))
        q3_val = float(clean_s.quantile(0.75))
        iqr_val = float(q3_val - q1_val)
        skew_val = float(clean_s.skew()) if len(clean_s) > 2 else 0.0
        kurt_val = float(clean_s.kurt()) if len(clean_s) > 3 else 0.0

        return {
            "count": int(len(clean_s)),
            "mean": round(mean_val, 4),
            "median": round(median_val, 4),
            "mode": round(mode_val, 4) if mode_val is not None else None,
            "std": round(std_val, 4),
            "var": round(var_val, 4),
            "min": round(min_val, 4),
            "max": round(max_val, 4),
            "q1": round(q1_val, 4),
            "q2": round(q2_val, 4),
            "q3": round(q3_val, 4),
            "iqr": round(iqr_val, 4),
            "skewness": round(skew_val, 4) if not np.isnan(skew_val) else 0.0,
            "kurtosis": round(kurt_val, 4) if not np.isnan(kurt_val) else 0.0
        }

    @staticmethod
    def detect_outliers_iqr(series: pd.Series) -> Dict[str, Any]:
        """
        Calculates outliers using the standard Interquartile Range (IQR) method:
        IQR = Q3 - Q1
        Lower Bound = Q1 - 1.5 * IQR
        Upper Bound = Q3 + 1.5 * IQR
        """
        clean_s = series.dropna()
        if len(clean_s) < 4:
            return {
                "outlier_count": 0,
                "outlier_percentage": 0.0,
                "lower_bound": None,
                "upper_bound": None,
                "outlier_samples": []
            }

        q1 = float(clean_s.quantile(0.25))
        q3 = float(clean_s.quantile(0.75))
        iqr = q3 - q1
        lower_bound = float(q1 - 1.5 * iqr)
        upper_bound = float(q3 + 1.5 * iqr)

        outliers = clean_s[(clean_s < lower_bound) | (clean_s > upper_bound)]
        outlier_count = int(len(outliers))
        outlier_pct = round((outlier_count / len(clean_s) * 100), 2)

        return {
            "outlier_count": outlier_count,
            "outlier_percentage": outlier_pct,
            "lower_bound": round(lower_bound, 4),
            "upper_bound": round(upper_bound, 4),
            "outlier_samples": [round(float(x), 4) for x in outliers.head(5).tolist()]
        }

    @staticmethod
    def calculate_categorical_statistics(series: pd.Series) -> Dict[str, Any]:
        clean_s = series.dropna().astype(str)
        total_count = len(clean_s)
        if total_count == 0:
            return {
                "distinct_count": 0,
                "unique_count": 0,
                "most_frequent": None,
                "most_frequent_frequency": 0,
                "frequency_distribution": {},
                "category_percentages": {}
            }

        val_counts = clean_s.value_counts()
        distinct_count = int(len(val_counts))
        # Truly unique values: categories occurring exactly once
        unique_count = int((val_counts == 1).sum())
        most_frequent = str(val_counts.index[0]) if distinct_count > 0 else None
        most_frequent_freq = int(val_counts.iloc[0]) if distinct_count > 0 else 0

        # Top 10 frequency distribution & percentages
        top_10 = val_counts.head(10)
        freq_dist = {str(k): int(v) for k, v in top_10.items()}
        pct_dist = {str(k): round(float(v) / total_count * 100, 2) for k, v in top_10.items()}

        return {
            "distinct_count": distinct_count,
            "unique_count": unique_count,
            "most_frequent": most_frequent,
            "most_frequent_frequency": most_frequent_freq,
            "frequency_distribution": freq_dist,
            "category_percentages": pct_dist
        }

    @staticmethod
    def calculate_correlation_matrix(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculates Pearson correlation matrix for numerical columns with at least 2 distinct values.
        """
        numeric_cols = [c for c in df.select_dtypes(include=[np.number]).columns if df[c].nunique() > 1]
        if len(numeric_cols) < 2:
            return {"columns": numeric_cols, "matrix": {}, "strong_correlations": []}

        corr_df = df[numeric_cols].corr(method="pearson").round(4)
        corr_matrix = {}
        for col in corr_df.columns:
            corr_matrix[col] = {k: (float(v) if not np.isnan(v) else 0.0) for k, v in corr_df[col].items()}

        # Find strong correlations (|r| >= 0.6 and not self)
        strong_pairs = []
        for i in range(len(numeric_cols)):
            for j in range(i + 1, len(numeric_cols)):
                c1, c2 = numeric_cols[i], numeric_cols[j]
                r_val = corr_df.loc[c1, c2]
                if not np.isnan(r_val) and abs(r_val) >= 0.5:
                    strong_pairs.append({
                        "col1": c1,
                        "col2": c2,
                        "correlation": float(r_val),
                        "direction": "positive" if r_val > 0 else "negative",
                        "strength": "strong" if abs(r_val) >= 0.7 else "moderate"
                    })

        return {
            "columns": numeric_cols,
            "matrix": corr_matrix,
            "strong_correlations": strong_pairs
        }

    @staticmethod
    def calculate_quality_score(overview: Dict[str, Any], duplicates: Dict[str, Any], column_analyses: Dict[str, Any]) -> Tuple[float, List[str]]:
        """
        Calculates an objective Data Quality Score (0 to 100) based on:
        - Completeness: Penalty for missing values (max 35% penalty)
        - Uniqueness: Penalty for duplicate rows (max 25% penalty)
        - Outliers: Penalty for extreme outlier concentrations (max 20% penalty)
        - Column Quality: Penalty for columns with > 50% missing data (max 20% penalty)
        """
        score = 100.0
        recommendations = []

        # 1. Missing data penalty
        missing_pct = overview.get("missing_cells_percentage", 0.0)
        if missing_pct > 0:
            penalty = min(35.0, missing_pct * 1.5)
            score -= penalty
            if missing_pct > 5.0:
                recommendations.append(f"Impute or handle missing values across dataset ({missing_pct}% of total cells are missing).")
            else:
                recommendations.append(f"Minor missing values detected ({missing_pct}% cells). Apply mean/median or mode imputation.")

        # 2. Duplicate rows penalty
        dup_pct = duplicates.get("duplicate_percentage", 0.0)
        dup_count = duplicates.get("duplicate_rows_count", 0)
        if dup_count > 0:
            penalty = min(25.0, dup_pct * 3.0)
            score -= penalty
            recommendations.append(f"Remove {dup_count} duplicate record(s) ({dup_pct}% of dataset).")

        # 3. Outliers penalty
        total_outliers = 0
        cols_with_outliers = []
        for col_name, analysis in column_analyses.items():
            outlier_info = analysis.get("outliers")
            if outlier_info and outlier_info.get("outlier_count", 0) > 0:
                cnt = outlier_info["outlier_count"]
                total_outliers += cnt
                cols_with_outliers.append(f"{col_name} ({cnt} outliers)")

        if total_outliers > 0:
            total_rows = max(1, overview.get("total_rows", 1))
            outlier_ratio = (total_outliers / total_rows) * 100
            penalty = min(20.0, outlier_ratio * 1.2)
            score -= penalty
            recommendations.append(f"Examine and cap/filter numerical outliers in: {', '.join(cols_with_outliers[:4])}.")

        # 4. Severe column nulls penalty
        severe_null_cols = []
        for col_name, analysis in column_analyses.items():
            if analysis.get("missing_percentage", 0) > 40.0:
                severe_null_cols.append(col_name)

        if severe_null_cols:
            score -= min(20.0, len(severe_null_cols) * 5.0)
            recommendations.append(f"Consider dropping or thoroughly investigating high-null columns (>40% missing): {', '.join(severe_null_cols)}.")

        final_score = round(max(0.0, min(100.0, score)), 1)
        if not recommendations:
            recommendations.append("Dataset has excellent data hygiene. Ready for downstream analysis.")

        return final_score, recommendations
