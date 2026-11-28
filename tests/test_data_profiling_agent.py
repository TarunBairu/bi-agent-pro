import os
import sys
import pytest

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.agents.data_profiling_agent import DataProfilingAgent
from app.schemas.profiling_schema import DataProfilingInput

SAMPLE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sample_data"))

@pytest.fixture
def profiling_agent():
    return DataProfilingAgent()

def test_sales_profiling_overview_and_duplicates(profiling_agent):
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    input_data = {
        "dataset_id": "test_ds_sales",
        "filepath": csv_path
    }

    result = profiling_agent.run(input_data)

    assert result["status"] == "success"
    overview = result["overview"]
    assert overview["total_rows"] == 500
    assert overview["total_columns"] == 13
    assert overview["total_missing_cells"] > 0

    duplicates = result["duplicates"]
    assert duplicates["duplicate_rows_count"] >= 1
    assert duplicates["has_duplicates"] is True

def test_sales_outlier_detection_iqr(profiling_agent):
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    input_data = {
        "dataset_id": "test_ds_sales",
        "filepath": csv_path
    }

    result = profiling_agent.run(input_data)
    cols = result["columns_profile"]

    # Verify Sales column has outlier info
    assert "Sales" in cols
    sales_profile = cols["Sales"]
    assert sales_profile["inferred_type"] == "numerical"
    outliers = sales_profile["outliers"]
    assert outliers is not None
    assert outliers["outlier_count"] >= 1
    assert outliers["upper_bound"] is not None
    assert outliers["lower_bound"] is not None
    # Verify the injected 45000 is detected or bounds are valid
    assert any(x >= 40000 for x in outliers["outlier_samples"])

def test_sales_numerical_and_categorical_statistics(profiling_agent):
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    input_data = {
        "dataset_id": "test_ds_sales",
        "filepath": csv_path
    }

    result = profiling_agent.run(input_data)
    cols = result["columns_profile"]

    # Numerical statistics on Profit
    profit_profile = cols["Profit"]
    num_stats = profit_profile["numerical_stats"]
    assert num_stats is not None
    assert "mean" in num_stats
    assert "median" in num_stats
    assert "std" in num_stats
    assert "min" in num_stats
    assert "max" in num_stats
    assert "q1" in num_stats
    assert "q3" in num_stats
    assert "iqr" in num_stats

    # Categorical statistics on Region
    region_profile = cols["Region"]
    assert region_profile["distinct_count"] >= 4
    cat_stats = region_profile["categorical_stats"]
    assert cat_stats is not None
    assert cat_stats["distinct_count"] >= 4
    assert cat_stats["most_frequent"] in ["North", "South", "East", "West", "Central"]
    assert len(cat_stats["frequency_distribution"]) > 0

def test_sales_correlation_matrix(profiling_agent):
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    input_data = {
        "dataset_id": "test_ds_sales",
        "filepath": csv_path
    }

    result = profiling_agent.run(input_data)
    correlations = result["correlations"]

    assert "columns" in correlations
    assert "Sales" in correlations["columns"]
    assert "Quantity" in correlations["columns"]
    assert "matrix" in correlations
    assert "Sales" in correlations["matrix"]
    # Correlation of Sales with itself should be 1.0
    assert correlations["matrix"]["Sales"]["Sales"] == 1.0

def test_quality_score_and_recommendations(profiling_agent):
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    input_data = {
        "dataset_id": "test_ds_sales",
        "filepath": csv_path
    }

    result = profiling_agent.run(input_data)
    score = result["quality_score"]
    recs = result["recommended_cleaning"]

    assert 0.0 <= score <= 100.0
    # Because duplicates and missing cells exist, score should be penalized below 100
    assert score < 100.0
    assert len(recs) > 0
    # Recommendations should mention duplicates or missing values
    recs_str = " ".join(recs).lower()
    assert "duplicate" in recs_str or "missing" in recs_str

    # AI narrative should be present
    assert result["ai_insights_summary"] is not None
    assert len(result["ai_insights_summary"]) > 50

def test_excel_dataset_profiling(profiling_agent):
    excel_path = os.path.join(SAMPLE_DIR, "sales_data.xlsx")
    input_data = {
        "dataset_id": "test_ds_excel",
        "filepath": excel_path,
        "selected_sheet": "RegionalTargets"
    }

    result = profiling_agent.run(input_data)

    assert result["status"] == "success"
    assert result["overview"]["total_rows"] == 5
    assert result["overview"]["total_columns"] == 3
    assert "AnnualTargetSales" in result["columns_profile"]

def test_student_performance_profiling(profiling_agent):
    student_path = os.path.join(SAMPLE_DIR, "student_performance.csv")
    input_data = {
        "dataset_id": "test_ds_student",
        "filepath": student_path
    }

    result = profiling_agent.run(input_data)

    assert result["status"] == "success"
    assert result["overview"]["total_rows"] == 350
    assert "GPA" in result["columns_profile"]
    assert "FinalExamScore" in result["columns_profile"]
    assert result["columns_profile"]["GPA"]["inferred_type"] == "numerical"

def test_distinct_vs_unique_cardinality_precision(profiling_agent, tmp_path):
    """
    Test with a mathematically controlled dataset to verify:
    - distinct_count: total non-identical values (nunique)
    - unique_count: values that occur EXACTLY once
    """
    import pandas as pd
    
    # Controlled data structure:
    # col_mixed: ['A', 'A', 'B', 'C', 'C', 'D', 'E', 'E', 'E'] (len = 9)
    # Distinct values: 'A', 'B', 'C', 'D', 'E' -> exactly 5 distinct
    # Unique values (occur once): 'B', 'D' -> exactly 2 unique
    #
    # col_all_unique: [101, 102, 103, 104, 105, 106, 107, 108, 109]
    # Distinct: 9, Unique: 9
    #
    # col_all_duplicates: ['Same', 'Same', 'Same', 'Same', 'Same', 'Same', 'Same', 'Same', 'Same']
    # Distinct: 1, Unique: 0
    df = pd.DataFrame({
        "col_mixed": ['A', 'A', 'B', 'C', 'C', 'D', 'E', 'E', 'E'],
        "col_all_unique": [101, 102, 103, 104, 105, 106, 107, 108, 109],
        "col_all_duplicates": ['Same'] * 9
    })
    
    test_csv = str(tmp_path / "controlled_distinct_unique.csv")
    df.to_csv(test_csv, index=False)
    
    result = profiling_agent.run({
        "dataset_id": "test_controlled_ds",
        "filepath": test_csv
    })
    
    assert result["status"] == "success"
    cols = result["columns_profile"]
    
    # 1. Test col_mixed: 5 distinct, 2 unique
    mixed = cols["col_mixed"]
    assert mixed["distinct_count"] == 5, f"Expected 5 distinct, got {mixed['distinct_count']}"
    assert mixed["unique_count"] == 2, f"Expected 2 unique, got {mixed['unique_count']}"
    assert round(mixed["distinct_percentage"], 2) == round(5 / 9 * 100, 2)
    assert round(mixed["unique_percentage"], 2) == round(2 / 9 * 100, 2)
    
    # Categorical stats also include the distinct & unique breakdown
    cat_mixed = mixed["categorical_stats"]
    assert cat_mixed["distinct_count"] == 5
    assert cat_mixed["unique_count"] == 2
    
    # 2. Test col_all_unique: 9 distinct, 9 unique
    all_uniq = cols["col_all_unique"]
    assert all_uniq["distinct_count"] == 9
    assert all_uniq["unique_count"] == 9
    assert all_uniq["distinct_percentage"] == 100.0
    assert all_uniq["unique_percentage"] == 100.0
    
    # 3. Test col_all_duplicates: 1 distinct, 0 unique
    all_dup = cols["col_all_duplicates"]
    assert all_dup["distinct_count"] == 1
    assert all_dup["unique_count"] == 0
    assert round(all_dup["distinct_percentage"], 2) == round(1 / 9 * 100, 2)
    assert all_dup["unique_percentage"] == 0.0

