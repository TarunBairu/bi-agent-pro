import os
import uuid
import json
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
import openpyxl

class ImportTools:
    """
    Core file handling and dataset inspection tools for Data Import Agent.
    """

    ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}

    @staticmethod
    def validate_file_extension(filename: str) -> str:
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ImportTools.ALLOWED_EXTENSIONS:
            raise ValueError(f"Unsupported file format: '{ext}'. Supported formats: {', '.join(ImportTools.ALLOWED_EXTENSIONS)}")
        return ext

    @staticmethod
    def get_excel_sheet_names(filepath: str) -> List[str]:
        wb = openpyxl.load_workbook(filepath, read_only=True, keep_links=False)
        sheets = wb.sheetnames
        wb.close()
        return sheets

    @staticmethod
    def load_dataframe(filepath: str, sheet_name: Optional[str] = None) -> Tuple[pd.DataFrame, Optional[List[str]], Optional[str]]:
        ext = os.path.splitext(filepath)[1].lower()
        sheet_names = None
        selected_sheet = None

        if ext == ".csv":
            try:
                df = pd.read_csv(filepath, encoding="utf-8")
            except UnicodeDecodeError:
                df = pd.read_csv(filepath, encoding="latin1")
        elif ext in [".xlsx", ".xls"]:
            sheet_names = ImportTools.get_excel_sheet_names(filepath)
            selected_sheet = sheet_name if sheet_name and sheet_name in sheet_names else sheet_names[0]
            df = pd.read_excel(filepath, sheet_name=selected_sheet)
        else:
            raise ValueError(f"Unsupported file format: {ext}")

        return df, sheet_names, selected_sheet

    @staticmethod
    def classify_columns(df: pd.DataFrame) -> Tuple[Dict[str, str], Dict[str, List[str]]]:
        """
        Classifies columns into numerical, categorical, and datetime.
        """
        data_types = {}
        classification = {
            "numerical": [],
            "categorical": [],
            "datetime": []
        }

        for col in df.columns:
            series = df[col]
            dtype_str = str(series.dtype)

            # Check if datetime
            is_date = False
            if pd.api.types.is_datetime64_any_dtype(series):
                is_date = True
            elif pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series):
                # Sample non-null entries to check if datetime parseable
                valid_sample = series.dropna().head(25)
                if len(valid_sample) > 0:
                    try:
                        parsed = pd.to_datetime(valid_sample, errors="coerce", format="mixed")
                        if parsed.notnull().mean() > 0.8:
                            is_date = True
                    except Exception:
                        is_date = False

            if is_date:
                data_types[col] = "datetime"
                classification["datetime"].append(col)
            elif pd.api.types.is_numeric_dtype(series):
                # Distinguish if numeric is an ID or binary/categorical or continuous numeric
                data_types[col] = dtype_str
                classification["numerical"].append(col)
            else:
                data_types[col] = dtype_str
                classification["categorical"].append(col)

        return data_types, classification

    @staticmethod
    def extract_preview(df: pd.DataFrame, n_rows: int = 10) -> List[Dict[str, Any]]:
        """
        Extracts preview rows serialized to JSON-safe dictionary.
        """
        preview_df = df.head(n_rows).replace({np.nan: None})
        # Convert any timestamp or date objects to string
        records = []
        for row in preview_df.to_dict(orient="records"):
            clean_row = {}
            for k, v in row.items():
                if isinstance(v, (pd.Timestamp, np.datetime64)):
                    clean_row[k] = str(v)
                elif isinstance(v, float) and (np.isnan(v) or np.isinf(v)):
                    clean_row[k] = None
                else:
                    clean_row[k] = v
            records.append(clean_row)
        return records

    @staticmethod
    def generate_dataset_id() -> str:
        return f"ds_{uuid.uuid4().hex[:12]}"
