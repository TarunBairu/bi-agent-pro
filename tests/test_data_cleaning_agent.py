import os
import sys
import pytest
import pandas as pd

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.agents.data_cleaning_agent import DataCleaningAgent

SAMPLE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sample_data"))

@pytest.fixture
def cleaning_agent():
    return DataCleaningAgent()

def test_automatic_cleaning_sales(cleaning_agent):
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    input_data = {
        "dataset_id": "clean_test_sales",
        "filepath": csv_path,
        "mode": "auto"
    }

    result = cleaning_agent.run(input_data)

    assert result["status"] == "success"
    comparison = result["comparison"]

    # Duplicates removed: 500 rows originally, 1 duplicate removed -> 499 rows
    assert comparison["original_rows"] == 500
    assert comparison["cleaned_rows"] == 499
    assert comparison["rows_removed"] == 1

    # Missing values imputed: original missing > 0, cleaned missing == 0
    assert comparison["original_missing_cells"] > 0
    assert comparison["cleaned_missing_cells"] == 0
    assert comparison["missing_cells_imputed_or_handled"] >= 3

    # Check persistence of CSV and Excel
    cleaned_csv = result["cleaned_csv_path"]
    cleaned_excel = result["cleaned_excel_path"]
    assert os.path.exists(cleaned_csv)
    assert os.path.exists(cleaned_excel)

    # Verify cleaned CSV content
    df_cleaned = pd.read_csv(cleaned_csv)
    assert len(df_cleaned) == 499
    assert df_cleaned["Sales"].isnull().sum() == 0
    assert df_cleaned["Profit"].isnull().sum() == 0
    assert df_cleaned["Region"].isnull().sum() == 0

    # Verify outlier in Sales was capped below 45000
    assert df_cleaned["Sales"].max() < 40000

def test_manual_cleaning_operations(cleaning_agent):
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    input_data = {
        "dataset_id": "manual_test_sales",
        "filepath": csv_path,
        "mode": "manual",
        "manual_operations": [
            {"operation_type": "remove_duplicates"},
            {"operation_type": "handle_missing", "column": "Sales", "strategy": "mean"},
            {"operation_type": "drop_columns", "column": "ShipMode"}
        ]
    }

    result = cleaning_agent.run(input_data)

    assert result["status"] == "success"
    comparison = result["comparison"]
    assert comparison["rows_removed"] == 1
    assert comparison["columns_removed"] == 1

    df_cleaned = pd.read_csv(result["cleaned_csv_path"])
    assert "ShipMode" not in df_cleaned.columns
    assert len(df_cleaned) == 499
    assert df_cleaned["Sales"].isnull().sum() == 0

def test_automatic_cleaning_student_dataset(cleaning_agent):
    student_path = os.path.join(SAMPLE_DIR, "student_performance.csv")
    input_data = {
        "dataset_id": "clean_test_student",
        "filepath": student_path,
        "mode": "auto"
    }

    result = cleaning_agent.run(input_data)

    assert result["status"] == "success"
    comparison = result["comparison"]
    assert comparison["cleaned_missing_cells"] == 0

    df_cleaned = pd.read_csv(result["cleaned_csv_path"])
    assert df_cleaned["GPA"].isnull().sum() == 0
    assert df_cleaned["FinalExamScore"].isnull().sum() == 0
