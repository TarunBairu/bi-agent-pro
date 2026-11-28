import os
import sys
import pytest

# Add backend directory to sys.path so app modules import properly
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.agents.data_import_agent import DataImportAgent
from app.schemas.dataset_schema import DataImportInput

SAMPLE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sample_data"))

@pytest.fixture
def import_agent():
    return DataImportAgent()

def test_csv_import(import_agent):
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    assert os.path.exists(csv_path), "Sample sales_data.csv does not exist"

    input_data = {
        "filepath": csv_path,
        "original_filename": "sales_data.csv"
    }

    result = import_agent.run(input_data)

    assert result["status"] == "success"
    assert result["filename"] == "sales_data.csv"
    assert result["file_format"] == "CSV"
    assert result["rows"] == 500  # 500 records (including duplicate and outlier)
    assert result["columns"] == 13
    assert "OrderID" in result["column_names"]
    assert "Sales" in result["column_names"]
    assert "Profit" in result["column_names"]
    assert "Region" in result["column_names"]
    assert len(result["preview"]) == 10
    assert "numerical" in result["column_types_summary"]
    assert "Sales" in result["column_types_summary"]["numerical"]
    assert "datetime" in result["column_types_summary"]
    assert "OrderDate" in result["column_types_summary"]["datetime"]

def test_excel_import_default_sheet(import_agent):
    excel_path = os.path.join(SAMPLE_DIR, "sales_data.xlsx")
    assert os.path.exists(excel_path), "Sample sales_data.xlsx does not exist"

    input_data = {
        "filepath": excel_path,
        "original_filename": "sales_data.xlsx"
    }

    result = import_agent.run(input_data)

    assert result["status"] == "success"
    assert result["file_format"] == "XLSX"
    assert result["sheets_available"] == ["Transactions", "RegionalTargets"]
    assert result["selected_sheet"] == "Transactions"
    assert result["rows"] == 500
    assert result["columns"] == 13

def test_excel_import_specific_sheet(import_agent):
    excel_path = os.path.join(SAMPLE_DIR, "sales_data.xlsx")
    input_data = {
        "filepath": excel_path,
        "original_filename": "sales_data.xlsx",
        "sheet_name": "RegionalTargets"
    }

    result = import_agent.run(input_data)

    assert result["status"] == "success"
    assert result["selected_sheet"] == "RegionalTargets"
    assert result["rows"] == 5
    assert result["columns"] == 3
    assert "AnnualTargetSales" in result["column_names"]

def test_student_dataset_import(import_agent):
    student_path = os.path.join(SAMPLE_DIR, "student_performance.csv")
    input_data = {
        "filepath": student_path,
        "original_filename": "student_performance.csv"
    }

    result = import_agent.run(input_data)

    assert result["status"] == "success"
    assert result["rows"] == 350
    assert "GPA" in result["column_names"]
    assert "FinalExamScore" in result["column_names"]

def test_invalid_file_extension(import_agent):
    dummy_path = os.path.join(SAMPLE_DIR, "invalid.txt")
    with open(dummy_path, "w") as f:
        f.write("test content")

    try:
        input_data = {
            "filepath": dummy_path,
            "original_filename": "invalid.txt"
        }
        result = import_agent.run(input_data)
        assert result["status"] == "failed"
        assert "Unsupported file format" in result["error"]
    finally:
        if os.path.exists(dummy_path):
            os.remove(dummy_path)

def test_nonexistent_file(import_agent):
    input_data = {
        "filepath": "nonexistent_file_path.csv",
        "original_filename": "nonexistent_file_path.csv"
    }
    result = import_agent.run(input_data)
    assert result["status"] == "failed"
    assert "not found" in result["error"].lower()
