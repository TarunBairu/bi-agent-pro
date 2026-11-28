import os
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple

from app.agents.base_agent import BaseAgent
from app.schemas.cleaning_schema import DataCleaningInput, DataCleaningOutput, CleaningComparison, CleaningOperation
from app.tools.cleaning_tools import CleaningTools
from app.tools.import_tools import ImportTools
from app.config import settings
from app.database import SessionLocal, DatasetModel
from app.services.llm_service import llm_service

class DataCleaningAgent(BaseAgent):
    """
    Data Cleaning Agent: Responsible for transforming messy raw datasets
    into high-quality, analysis-ready datasets.
    Supports both Automatic (profile-driven) and Manual (user-controlled) cleaning modes.
    """
    agent_name: str = "Data Cleaning Agent"
    agent_description: str = "Cleans and transforms raw datasets into analysis-ready datasets using Pandas and NumPy."
    agent_objective: str = "Handle missing values, remove duplicates, cap outliers via IQR, standardize schemas, and preserve immutable source data with full audit tracking."
    available_tools: list = [
        "CleaningTools.standardize_column_names",
        "CleaningTools.strip_whitespace_strings",
        "CleaningTools.remove_duplicates",
        "CleaningTools.handle_missing_numerical",
        "CleaningTools.handle_missing_categorical",
        "CleaningTools.handle_outliers_iqr",
        "CleaningTools.convert_column_datatype",
        "CleaningTools.drop_columns"
    ]
    input_schema = DataCleaningInput
    output_schema = DataCleaningOutput

    def execute(self, input_data: DataCleaningInput) -> DataCleaningOutput:
        filepath = input_data.filepath
        selected_sheet = input_data.selected_sheet
        db = SessionLocal()
        ds = None

        try:
            # 1. Resolve source file path
            if not filepath or not os.path.exists(filepath):
                ds = db.query(DatasetModel).filter(DatasetModel.dataset_id == input_data.dataset_id).first()
                if ds:
                    filepath = ds.original_path
                    selected_sheet = selected_sheet or ds.selected_sheet

            if not filepath or not os.path.exists(filepath):
                raise FileNotFoundError(f"Source dataset not found for ID: {input_data.dataset_id} (path: {filepath})")

            # 2. Load original dataset (preserve immutability)
            df, _, loaded_sheet = ImportTools.load_dataframe(filepath, sheet_name=selected_sheet)
            original_df = df.copy()

            orig_rows, orig_cols = original_df.shape
            orig_missing = int(original_df.isnull().sum().sum())

            operations_applied = []
            working_df = df.copy()

            # 3. Execute Cleaning based on Mode
            if input_data.mode.lower() == "manual" and input_data.manual_operations:
                working_df, operations_applied = self._execute_manual_cleaning(working_df, input_data.manual_operations)
            else:
                working_df, operations_applied = self._execute_automatic_cleaning(working_df, input_data.profile_report)

            # 4. Calculate Before-and-After Comparison
            cleaned_rows, cleaned_cols = working_df.shape
            cleaned_missing = int(working_df.isnull().sum().sum())

            comparison = CleaningComparison(
                original_rows=orig_rows,
                cleaned_rows=cleaned_rows,
                rows_removed=max(0, orig_rows - cleaned_rows),
                original_columns=orig_cols,
                cleaned_columns=cleaned_cols,
                columns_removed=max(0, orig_cols - cleaned_cols),
                original_missing_cells=orig_missing,
                cleaned_missing_cells=cleaned_missing,
                missing_cells_imputed_or_handled=max(0, orig_missing - cleaned_missing)
            )

            # 5. Persist Cleaned Dataset (both CSV and Excel)
            cleaned_csv_path = os.path.join(settings.PROCESSED_DIR, f"{input_data.dataset_id}_cleaned.csv")
            cleaned_excel_path = os.path.join(settings.PROCESSED_DIR, f"{input_data.dataset_id}_cleaned.xlsx")

            working_df.to_csv(cleaned_csv_path, index=False)
            with pd.ExcelWriter(cleaned_excel_path, engine="openpyxl") as writer:
                working_df.to_excel(writer, sheet_name="CleanedData", index=False)

            # Update DB record if exists
            if ds:
                ds.processed_path = cleaned_csv_path
                db.commit()

            # 6. Extract Cleaned Preview
            preview = ImportTools.extract_preview(working_df, n_rows=10)

            # 7. Synthesize Executive Cleaning Remediation Summary via LLM
            exec_summary = llm_service.explain_data_cleaning(comparison.model_dump(), operations_applied)
            generation_engine = "live_llm" if ("Grounded Policy" not in exec_summary) else "rule_grounded"

            return DataCleaningOutput(
                dataset_id=input_data.dataset_id,
                mode=input_data.mode,
                original_path=filepath,
                cleaned_csv_path=cleaned_csv_path,
                cleaned_excel_path=cleaned_excel_path,
                operations_applied=operations_applied,
                comparison=comparison,
                preview=preview,
                executive_summary=exec_summary,
                generation_engine=generation_engine,
                status="success",
                message=f"Cleaned dataset: {comparison.rows_removed} duplicate rows removed, {comparison.missing_cells_imputed_or_handled} missing values handled."
            )
        finally:
            db.close()

    def _execute_automatic_cleaning(self, df: pd.DataFrame, profile_report: Optional[Dict[str, Any]]) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
        """
        Mode A: Automatic cleaning guided by data profiling metrics.
        """
        ops = []
        working_df = df.copy()

        # Step 1: Standardize Column Names
        working_df, rename_map = CleaningTools.standardize_column_names(working_df)
        if rename_map:
            ops.append({
                "operation": "standardize_column_names",
                "details": f"Standardized {len(rename_map)} column names to clean identifiers",
                "affected_items": rename_map
            })

        # Step 2: Strip Whitespace in String Columns
        working_df, stripped_cells = CleaningTools.strip_whitespace_strings(working_df)
        if stripped_cells > 0:
            ops.append({
                "operation": "strip_whitespace",
                "details": f"Stripped leading/trailing whitespace across {stripped_cells} text cells",
                "affected_cells": stripped_cells
            })

        # Step 3: Remove Exact Duplicates
        working_df, dups_removed = CleaningTools.remove_duplicates(working_df)
        if dups_removed > 0:
            ops.append({
                "operation": "remove_duplicates",
                "details": f"Identified and removed {dups_removed} duplicate rows",
                "records_affected": dups_removed
            })

        # Step 4: Classify remaining columns
        _, classification = ImportTools.classify_columns(working_df)

        # Step 5: Impute Missing Numerical Values (Median Imputation)
        for num_col in classification["numerical"]:
            if working_df[num_col].isnull().any():
                working_df, count, fill_val = CleaningTools.handle_missing_numerical(working_df, num_col, strategy="median")
                ops.append({
                    "operation": "handle_missing_numerical",
                    "column": num_col,
                    "strategy": "median_imputation",
                    "imputed_value": fill_val,
                    "records_affected": count
                })

        # Step 6: Impute Missing Categorical Values (Mode Imputation)
        for cat_col in classification["categorical"]:
            if working_df[cat_col].isnull().any():
                working_df, count, fill_val = CleaningTools.handle_missing_categorical(working_df, cat_col, strategy="mode")
                ops.append({
                    "operation": "handle_missing_categorical",
                    "column": cat_col,
                    "strategy": "mode_imputation",
                    "imputed_value": fill_val,
                    "records_affected": count
                })

        # Step 7: Parse & Standardize Datetime Columns
        for date_col in classification["datetime"]:
            working_df, success, _ = CleaningTools.convert_column_datatype(working_df, date_col, "datetime")
            if success:
                # Format to standard YYYY-MM-DD string for clean serialization
                working_df[date_col] = working_df[date_col].dt.strftime("%Y-%m-%d").fillna("")
                ops.append({
                    "operation": "standardize_datetime",
                    "column": date_col,
                    "format": "YYYY-MM-DD"
                })

        # Step 8: Handle Severe Outliers in Numerical Columns via IQR Capping
        for num_col in classification["numerical"]:
            working_df, outlier_count, bounds = CleaningTools.handle_outliers_iqr(working_df, num_col, strategy="cap")
            if outlier_count > 0:
                ops.append({
                    "operation": "handle_outliers_iqr",
                    "column": num_col,
                    "strategy": "iqr_capping",
                    "bounds": bounds,
                    "records_affected": outlier_count
                })

        return working_df, ops

    def _execute_manual_cleaning(self, df: pd.DataFrame, manual_ops: List[CleaningOperation]) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
        """
        Mode B: Manual cleaning following user-specified operations.
        """
        ops = []
        working_df = df.copy()

        for op in manual_ops:
            op_type = op.operation_type.lower()

            if op_type == "standardize_column_names":
                working_df, rename_map = CleaningTools.standardize_column_names(working_df)
                ops.append({"operation": op_type, "details": "Standardized column names", "renamed": rename_map})

            elif op_type == "strip_whitespace":
                working_df, stripped = CleaningTools.strip_whitespace_strings(working_df)
                ops.append({"operation": op_type, "affected_cells": stripped})

            elif op_type == "remove_duplicates":
                working_df, dups = CleaningTools.remove_duplicates(working_df)
                ops.append({"operation": op_type, "records_affected": dups})

            elif op_type in ["handle_missing", "impute_missing"]:
                col = op.column
                if col in working_df.columns:
                    if pd.api.types.is_numeric_dtype(working_df[col]):
                        strat = op.strategy or "median"
                        working_df, count, fill_val = CleaningTools.handle_missing_numerical(working_df, col, strat, op.value)
                        ops.append({"operation": op_type, "column": col, "strategy": strat, "value": fill_val, "records_affected": count})
                    else:
                        strat = op.strategy or "mode"
                        working_df, count, fill_val = CleaningTools.handle_missing_categorical(working_df, col, strat, op.value)
                        ops.append({"operation": op_type, "column": col, "strategy": strat, "value": fill_val, "records_affected": count})

            elif op_type in ["handle_outliers", "outliers"]:
                col = op.column
                strat = op.strategy or "cap"
                working_df, count, bounds = CleaningTools.handle_outliers_iqr(working_df, col, strat)
                ops.append({"operation": op_type, "column": col, "strategy": strat, "bounds": bounds, "records_affected": count})

            elif op_type in ["convert_type", "cast"]:
                col = op.column
                tgt = op.target_type or "numeric"
                working_df, success, err = CleaningTools.convert_column_datatype(working_df, col, tgt)
                ops.append({"operation": op_type, "column": col, "target_type": tgt, "success": success, "error": err})

            elif op_type in ["drop_columns", "remove_columns"]:
                cols_to_drop = [op.column] if op.column else []
                if isinstance(op.value, list):
                    cols_to_drop.extend(op.value)
                working_df, dropped = CleaningTools.drop_columns(working_df, cols_to_drop)
                ops.append({"operation": op_type, "columns_dropped": dropped})

        return working_df, ops
