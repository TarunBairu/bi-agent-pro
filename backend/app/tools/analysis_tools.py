import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

class AnalysisTools:
    """
    Mathematical and predictive analytics engine using Pandas, NumPy, and Scikit-learn.
    Dynamically adapts to any domain (sales, education, HR, finance, healthcare).
    """

    @staticmethod
    def calculate_kpis(df: pd.DataFrame, numerical_cols: List[str]) -> List[Dict[str, Any]]:
        """
        Calculates key performance indicators (Total, Average, Max, Min, Std)
        for primary numerical columns.
        """
        kpis = []
        for col in numerical_cols:
            series = df[col].dropna()
            if len(series) == 0:
                continue

            total_val = float(series.sum())
            mean_val = float(series.mean())
            max_val = float(series.max())
            min_val = float(series.min())
            std_val = float(series.std()) if len(series) > 1 else 0.0

            kpis.append({
                "metric_name": str(col),
                "total": round(total_val, 2),
                "average": round(mean_val, 2),
                "max": round(max_val, 2),
                "min": round(min_val, 2),
                "std": round(std_val, 2),
                "record_count": int(len(series))
            })
        return kpis

    @staticmethod
    def perform_group_analysis(df: pd.DataFrame, cat_col: str, num_col: str, top_n: int = 8) -> Dict[str, Any]:
        """
        Performs group-wise aggregation (Sum, Mean, Count, Share percentage)
        for a categorical dimension against a target numerical metric.
        """
        if cat_col not in df.columns or num_col not in df.columns:
            return {}

        grouped = df.groupby(cat_col, observed=True)[num_col].agg(
            total="sum",
            mean="mean",
            count="count",
            max_val="max",
            min_val="min"
        ).reset_index()

        total_sum = grouped["total"].sum()
        grouped["percentage_share"] = (grouped["total"] / total_sum * 100).round(2) if total_sum > 0 else 0.0
        grouped = grouped.sort_values(by="total", ascending=False).head(top_n)

        records = []
        for _, row in grouped.iterrows():
            records.append({
                "category": str(row[cat_col]),
                "total": round(float(row["total"]), 2),
                "mean": round(float(row["mean"]), 2),
                "count": int(row["count"]),
                "max": round(float(row["max_val"]), 2),
                "min": round(float(row["min_val"]), 2),
                "percentage_share": round(float(row["percentage_share"]), 2)
            })

        return {
            "dimension": cat_col,
            "metric": num_col,
            "groups": records,
            "top_performer": records[0]["category"] if records else None,
            "top_performer_share": records[0]["percentage_share"] if records else 0.0
        }

    @staticmethod
    def perform_trend_analysis(df: pd.DataFrame, date_col: str, num_cols: List[str]) -> Dict[str, Any]:
        """
        Performs time-series aggregation (monthly or daily) calculating trends and growth.
        """
        if date_col not in df.columns or not num_cols:
            return {"has_trend": False}

        temp_df = df.copy()
        temp_df["__parsed_date__"] = pd.to_datetime(temp_df[date_col], errors="coerce")
        temp_df = temp_df.dropna(subset=["__parsed_date__"])

        if len(temp_df) < 5:
            return {"has_trend": False}

        # Check span: if span > 60 days, aggregate monthly; else daily
        date_range = (temp_df["__parsed_date__"].max() - temp_df["__parsed_date__"].min()).days
        freq = "M" if date_range > 60 else "D"
        format_str = "%Y-%m" if freq == "M" else "%Y-%m-%d"

        temp_df["period"] = temp_df["__parsed_date__"].dt.to_period(freq).dt.strftime(format_str)

        # Aggregate first 2 numerical columns
        target_metrics = num_cols[:2]
        agg_dict = {col: "sum" for col in target_metrics}
        trend_grouped = temp_df.groupby("period").agg(agg_dict).reset_index().sort_values(by="period")

        timeline_data = []
        for _, row in trend_grouped.iterrows():
            item = {"period": str(row["period"])}
            for col in target_metrics:
                item[col] = round(float(row[col]), 2)
            timeline_data.append(item)

        # Calculate growth rate between first and last period for primary metric
        primary_metric = target_metrics[0]
        growth_rate = 0.0
        if len(timeline_data) >= 2:
            first_val = timeline_data[0][primary_metric]
            last_val = timeline_data[-1][primary_metric]
            if first_val > 0:
                growth_rate = round(((last_val - first_val) / first_val) * 100, 2)

        return {
            "has_trend": True,
            "date_column": date_col,
            "primary_metric": primary_metric,
            "periodicity": "monthly" if freq == "M" else "daily",
            "growth_rate_percentage": growth_rate,
            "timeline": timeline_data
        }

    @staticmethod
    def detect_anomalies_isolation_forest(df: pd.DataFrame, num_cols: List[str], contamination: float = 0.02) -> Dict[str, Any]:
        """
        Multi-dimensional anomaly detection using Scikit-learn IsolationForest.
        Standardizes features with StandardScaler first.
        """
        valid_cols = [c for c in num_cols if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]
        if len(valid_cols) < 1 or len(df) < 10:
            return {"total_anomalies": 0, "anomaly_percentage": 0.0, "anomalous_records": []}

        sub_df = df[valid_cols].dropna()
        if len(sub_df) < 10:
            return {"total_anomalies": 0, "anomaly_percentage": 0.0, "anomalous_records": []}

        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(sub_df)

        # Fit IsolationForest
        iso = IsolationForest(contamination=contamination, random_state=42, n_estimators=100)
        preds = iso.fit_predict(X_scaled)  # -1 for anomaly, 1 for normal

        anomaly_mask = preds == -1
        anomaly_count = int(np.sum(anomaly_mask))
        anomaly_pct = round((anomaly_count / len(sub_df) * 100), 2)

        anomalous_rows = sub_df[anomaly_mask].head(10).to_dict(orient="records")
        clean_anomalies = []
        for r in anomalous_rows:
            clean_anomalies.append({k: (round(float(v), 2) if isinstance(v, (float, int, np.number)) else str(v)) for k, v in r.items()})

        return {
            "total_anomalies": anomaly_count,
            "anomaly_percentage": anomaly_pct,
            "columns_analyzed": valid_cols,
            "algorithm": "IsolationForest",
            "contamination_rate": contamination,
            "anomalous_samples": clean_anomalies
        }

    @staticmethod
    def perform_predictive_regression(df: pd.DataFrame, x_col: str, y_col: str) -> Dict[str, Any]:
        """
        Fits a Linear Regression model between two numerical features with validation metrics.
        Returns slope, intercept, R2 score, and line points for visualization.
        """
        if x_col not in df.columns or y_col not in df.columns:
            return {"valid_model": False, "reason": "Columns not found"}

        clean_sub = df[[x_col, y_col]].dropna()
        if len(clean_sub) < 10:
            return {"valid_model": False, "reason": "Insufficient data"}

        X = clean_sub[[x_col]].values
        y = clean_sub[y_col].values

        model = LinearRegression()
        model.fit(X, y)
        r2 = round(float(model.score(X, y)), 4)
        slope = round(float(model.coef_[0]), 4)
        intercept = round(float(model.intercept_), 4)

        # Generate regression line sample coordinates
        x_min, x_max = float(clean_sub[x_col].min()), float(clean_sub[x_col].max())
        y_min_pred = round(float(model.predict([[x_min]])[0]), 2)
        y_max_pred = round(float(model.predict([[x_max]])[0]), 2)

        return {
            "valid_model": True,
            "predictor_feature": x_col,
            "target_feature": y_col,
            "r2_score": r2,
            "slope": slope,
            "intercept": intercept,
            "relationship_summary": f"For each unit increase in {x_col}, {y_col} changes by {slope:.2f} units (R² = {r2:.2f}).",
            "regression_line": [
                {"x": round(x_min, 2), "y_pred": y_min_pred},
                {"x": round(x_max, 2), "y_pred": y_max_pred}
            ]
        }

    @staticmethod
    def calculate_distribution_bins(series: pd.Series, bins: int = 8) -> List[Dict[str, Any]]:
        """
        Computes histogram bin intervals and frequencies for numerical charts.
        """
        clean_s = series.dropna()
        if len(clean_s) < 2:
            return []

        counts, bin_edges = np.histogram(clean_s, bins=bins)
        distribution = []
        for i in range(len(counts)):
            range_label = f"{bin_edges[i]:.1f} - {bin_edges[i+1]:.1f}"
            distribution.append({
                "range": range_label,
                "count": int(counts[i]),
                "percentage": round(float(counts[i]) / len(clean_s) * 100, 2)
            })
        return distribution
