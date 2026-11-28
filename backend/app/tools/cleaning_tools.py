import re
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple

class CleaningTools:
    """
    Deterministic data transformation and cleaning tools using Pandas and NumPy.
    Preserves audit trails, tracks affected records, and never deletes without explicit rules.
    """

    @staticmethod
    def standardize_column_names(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, str]]:
        """
        Cleans column names: removes leading/trailing spaces, replaces spaces and special chars with underscores,
        collapses multiple underscores, and ensures valid alphanumeric names.
        """
        new_df = df.copy()
        rename_map = {}
        for col in new_df.columns:
            clean_name = str(col).strip()
            # Replace spaces and hyphens with underscore
            clean_name = re.sub(r'[\s\-]+', '_', clean_name)
            # Remove any characters that are not alphanumeric or underscore
            clean_name = re.sub(r'[^\w]', '', clean_name)
            # Remove multiple consecutive underscores
            clean_name = re.sub(r'_+', '_', clean_name).strip('_')
            if not clean_name:
                clean_name = f"col_{len(rename_map)}"
            rename_map[col] = clean_name

        new_df.rename(columns=rename_map, inplace=True)
        return new_df, {str(k): str(v) for k, v in rename_map.items() if str(k) != str(v)}

    @staticmethod
    def strip_whitespace_strings(df: pd.DataFrame) -> Tuple[pd.DataFrame, int]:
        """
        Strips leading and trailing spaces from all string/object columns.
        """
        new_df = df.copy()
        affected_cells = 0
        for col in new_df.select_dtypes(include=["object", "string"]).columns:
            orig = new_df[col].dropna()
            stripped = orig.astype(str).str.strip()
            diff_mask = orig != stripped
            affected_cells += int(diff_mask.sum())
            new_df[col] = new_df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
        return new_df, affected_cells

    @staticmethod
    def remove_duplicates(df: pd.DataFrame, subset: Optional[List[str]] = None) -> Tuple[pd.DataFrame, int]:
        """
        Removes exact duplicate records. Returns new DataFrame and count of rows removed.
        """
        before_count = len(df)
        new_df = df.drop_duplicates(subset=subset, keep="first").reset_index(drop=True)
        removed_count = before_count - len(new_df)
        return new_df, removed_count

    @staticmethod
    def handle_missing_numerical(df: pd.DataFrame, column: str, strategy: str = "median", custom_value: Optional[float] = None) -> Tuple[pd.DataFrame, int, Any]:
        """
        Imputes missing values in a numerical column using mean, median, zero, or custom value.
        """
        new_df = df.copy()
        if column not in new_df.columns:
            return new_df, 0, None

        missing_count = int(new_df[column].isnull().sum())
        if missing_count == 0:
            return new_df, 0, None

        fill_val = None
        if strategy == "median":
            fill_val = float(new_df[column].dropna().median())
        elif strategy == "mean":
            fill_val = float(new_df[column].dropna().mean())
        elif strategy == "zero":
            fill_val = 0.0
        elif strategy == "custom" and custom_value is not None:
            fill_val = float(custom_value)
        elif strategy == "drop":
            new_df = new_df.dropna(subset=[column]).reset_index(drop=True)
            return new_df, missing_count, "dropped"
        else:
            fill_val = float(new_df[column].dropna().median())

        fill_val = round(fill_val, 4)
        new_df[column] = new_df[column].fillna(fill_val)
        return new_df, missing_count, fill_val

    @staticmethod
    def handle_missing_categorical(df: pd.DataFrame, column: str, strategy: str = "mode", custom_value: Optional[str] = None) -> Tuple[pd.DataFrame, int, Any]:
        """
        Imputes missing values in a categorical column using mode, 'Unknown', or custom value.
        """
        new_df = df.copy()
        if column not in new_df.columns:
            return new_df, 0, None

        missing_count = int(new_df[column].isnull().sum())
        if missing_count == 0:
            return new_df, 0, None

        fill_val = "Unknown"
        if strategy == "mode":
            mode_series = new_df[column].dropna().mode()
            fill_val = str(mode_series.iloc[0]) if not mode_series.empty else "Unknown"
        elif strategy == "custom" and custom_value is not None:
            fill_val = str(custom_value)
        elif strategy == "drop":
            new_df = new_df.dropna(subset=[column]).reset_index(drop=True)
            return new_df, missing_count, "dropped"

        new_df[column] = new_df[column].fillna(fill_val)
        return new_df, missing_count, fill_val

    @staticmethod
    def handle_outliers_iqr(df: pd.DataFrame, column: str, strategy: str = "cap") -> Tuple[pd.DataFrame, int, Dict[str, float]]:
        """
        Handles numerical outliers via IQR capping (winsorization) or removal.
        Lower Bound = Q1 - 1.5 * IQR
        Upper Bound = Q3 + 1.5 * IQR
        """
        new_df = df.copy()
        if column not in new_df.columns or not pd.api.types.is_numeric_dtype(new_df[column]):
            return new_df, 0, {}

        clean_s = new_df[column].dropna()
        if len(clean_s) < 4:
            return new_df, 0, {}

        q1 = float(clean_s.quantile(0.25))
        q3 = float(clean_s.quantile(0.75))
        iqr = q3 - q1
        lower_bound = round(q1 - 1.5 * iqr, 4)
        upper_bound = round(q3 + 1.5 * iqr, 4)

        outlier_mask = (new_df[column] < lower_bound) | (new_df[column] > upper_bound)
        outlier_count = int(outlier_mask.sum())

        if outlier_count == 0:
            return new_df, 0, {"lower_bound": lower_bound, "upper_bound": upper_bound}

        if strategy == "cap":
            new_df[column] = new_df[column].clip(lower=lower_bound, upper=upper_bound)
        elif strategy == "drop":
            new_df = new_df[~outlier_mask].reset_index(drop=True)
        # strategy == "retain" does nothing

        return new_df, outlier_count, {"lower_bound": lower_bound, "upper_bound": upper_bound}

    @staticmethod
    def convert_column_datatype(df: pd.DataFrame, column: str, target_type: str) -> Tuple[pd.DataFrame, bool, Optional[str]]:
        """
        Converts column data type to numeric, datetime, string, or category.
        """
        new_df = df.copy()
        if column not in new_df.columns:
            return new_df, False, f"Column '{column}' not found"

        try:
            if target_type in ["numeric", "float"]:
                new_df[column] = pd.to_numeric(new_df[column], errors="coerce")
            elif target_type in ["int", "integer"]:
                new_df[column] = pd.to_numeric(new_df[column], errors="coerce").round().astype("Int64")
            elif target_type in ["datetime", "date"]:
                new_df[column] = pd.to_datetime(new_df[column], errors="coerce")
            elif target_type in ["str", "string"]:
                new_df[column] = new_df[column].astype(str)
            elif target_type == "category":
                new_df[column] = new_df[column].astype("category")
            return new_df, True, None
        except Exception as e:
            return new_df, False, str(e)

    @staticmethod
    def drop_columns(df: pd.DataFrame, columns: List[str]) -> Tuple[pd.DataFrame, List[str]]:
        """
        Drops specified columns if present.
        """
        existing = [c for c in columns if c in df.columns]
        new_df = df.drop(columns=existing)
        return new_df, existing
