import os
import sys
import pytest

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.agents.data_analysis_agent import DataAnalysisAgent
from app.agents.data_cleaning_agent import DataCleaningAgent

SAMPLE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sample_data"))

@pytest.fixture
def cleaned_sales_path():
    """Ensure a cleaned version of sales dataset exists for analysis."""
    cleaning_agent = DataCleaningAgent()
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    result = cleaning_agent.run({
        "dataset_id": "analysis_test_sales",
        "filepath": csv_path,
        "mode": "auto"
    })
    return result["cleaned_csv_path"]

@pytest.fixture
def cleaned_student_path():
    """Ensure a cleaned version of student dataset exists for analysis."""
    cleaning_agent = DataCleaningAgent()
    student_path = os.path.join(SAMPLE_DIR, "student_performance.csv")
    result = cleaning_agent.run({
        "dataset_id": "analysis_test_student",
        "filepath": student_path,
        "mode": "auto"
    })
    return result["cleaned_csv_path"]

@pytest.fixture
def analysis_agent():
    return DataAnalysisAgent()

def test_kpi_calculations_sales(analysis_agent, cleaned_sales_path):
    input_data = {
        "dataset_id": "analysis_test_sales",
        "filepath": cleaned_sales_path
    }
    result = analysis_agent.run(input_data)

    assert result["status"] == "success"
    kpis = result["kpis"]
    assert len(kpis) > 0

    kpi_names = [k["metric_name"] for k in kpis]
    assert any(m in kpi_names for m in ["Sales", "Profit", "Quantity", "UnitPrice"])

    # Verify numerical sanity
    for kpi in kpis:
        assert kpi["total"] >= kpi["min"]
        assert kpi["max"] >= kpi["average"] >= kpi["min"]
        assert kpi["record_count"] == 499

def test_group_breakdown_sales(analysis_agent, cleaned_sales_path):
    input_data = {
        "dataset_id": "analysis_test_sales",
        "filepath": cleaned_sales_path,
        "target_metric": "Sales",
        "dimension": "Region"
    }
    result = analysis_agent.run(input_data)

    primary = result["primary_dimension_breakdown"]
    assert primary is not None
    assert primary["dimension"] == "Region"
    assert primary["metric"] == "Sales"
    assert len(primary["groups"]) > 0

    # Total percentage share should sum to ~100%
    total_share = sum(g["percentage_share"] for g in primary["groups"])
    assert 99.0 <= total_share <= 101.0
    assert primary["top_performer"] in ["North", "South", "East", "West", "Central"]

def test_trend_analysis_sales(analysis_agent, cleaned_sales_path):
    input_data = {
        "dataset_id": "analysis_test_sales",
        "filepath": cleaned_sales_path
    }
    result = analysis_agent.run(input_data)

    trend = result["trend_analysis"]
    assert trend["has_trend"] is True
    assert len(trend["timeline"]) >= 2
    assert "period" in trend["timeline"][0]
    assert trend["growth_rate_percentage"] is not None

def test_anomaly_detection_isolation_forest(analysis_agent, cleaned_sales_path):
    input_data = {
        "dataset_id": "analysis_test_sales",
        "filepath": cleaned_sales_path
    }
    result = analysis_agent.run(input_data)

    anomalies = result["anomaly_detection"]
    assert anomalies["algorithm"] == "IsolationForest"
    assert anomalies["total_anomalies"] > 0
    assert anomalies["anomaly_percentage"] > 0
    assert len(anomalies["anomalous_samples"]) > 0

def test_predictive_regression(analysis_agent, cleaned_sales_path):
    input_data = {
        "dataset_id": "analysis_test_sales",
        "filepath": cleaned_sales_path,
        "run_regression": True
    }
    result = analysis_agent.run(input_data)

    pred = result["predictive_model"]
    assert pred is not None
    assert pred["valid_model"] is True
    assert pred["slope"] is not None
    assert pred["intercept"] is not None
    assert pred["r2_score"] is not None
    assert len(pred["regression_line"]) == 2

def test_student_dataset_analysis(analysis_agent, cleaned_student_path):
    input_data = {
        "dataset_id": "analysis_test_student",
        "filepath": cleaned_student_path,
        "target_metric": "FinalExamScore",
        "dimension": "Major"
    }
    result = analysis_agent.run(input_data)

    assert result["status"] == "success"
    primary = result["primary_dimension_breakdown"]
    assert primary is not None
    assert primary["dimension"] == "Major"
    assert primary["metric"] == "FinalExamScore"
    assert len(primary["groups"]) >= 3
    assert result["ai_analysis_narrative"] is not None
