import os
import sys
import pytest

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.agents.dashboard_insights_agent import DashboardInsightsAgent
from app.agents.data_cleaning_agent import DataCleaningAgent

SAMPLE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sample_data"))

@pytest.fixture
def cleaned_sales_path():
    cleaning_agent = DataCleaningAgent()
    csv_path = os.path.join(SAMPLE_DIR, "sales_data.csv")
    result = cleaning_agent.run({
        "dataset_id": "dash_test_sales",
        "filepath": csv_path,
        "mode": "auto"
    })
    return result["cleaned_csv_path"]

@pytest.fixture
def cleaned_student_path():
    cleaning_agent = DataCleaningAgent()
    student_path = os.path.join(SAMPLE_DIR, "student_performance.csv")
    result = cleaning_agent.run({
        "dataset_id": "dash_test_student",
        "filepath": student_path,
        "mode": "auto"
    })
    return result["cleaned_csv_path"]

@pytest.fixture
def dashboard_agent():
    return DashboardInsightsAgent()

def test_sales_dashboard_generation(dashboard_agent, cleaned_sales_path):
    input_data = {
        "dataset_id": "dash_test_sales",
        "filepath": cleaned_sales_path
    }

    result = dashboard_agent.run(input_data)

    assert result["status"] == "success"

    # 1. Verify KPI Cards
    kpis = result["kpi_cards"]
    assert len(kpis) >= 3
    card_titles = [k["title"] for k in kpis]
    assert "Total Records Analyzed" in card_titles
    assert "Data Hygiene Score" in card_titles

    # 2. Verify Recharts Configs
    charts = result["charts"]
    assert len(charts) >= 3
    chart_types = [c["type"] for c in charts]
    assert "bar" in chart_types
    assert "donut" in chart_types
    assert "line" in chart_types

    # Inspect bar chart structure
    bar_chart = next(c for c in charts if c["type"] == "bar")
    assert bar_chart["x_axis_key"] == "name"
    assert bar_chart["y_axis_key"] == "value"
    assert len(bar_chart["data"]) > 0
    assert "fill" in bar_chart["data"][0]

    # Inspect donut chart structure
    donut_chart = next(c for c in charts if c["type"] == "donut")
    assert donut_chart["data_key"] == "value"
    assert len(donut_chart["data"]) > 0

    # 3. Verify Business Insights and Supporting Evidence
    insights = result["business_insights"]
    assert len(insights) >= 3
    for ins in insights:
        assert ins["title"] != ""
        assert ins["insight"] != ""
        assert ins["evidence"] != ""
        assert ins["business_interpretation"] != ""
        assert ins["actionable_recommendation"] != ""
        # Evidence must contain actual data reference (percentages, numbers, scores)
        assert any(char.isdigit() for char in ins["evidence"])

def test_student_dashboard_generation(dashboard_agent, cleaned_student_path):
    input_data = {
        "dataset_id": "dash_test_student",
        "filepath": cleaned_student_path
    }

    result = dashboard_agent.run(input_data)

    assert result["status"] == "success"
    assert len(result["kpi_cards"]) >= 2
    assert len(result["charts"]) >= 2
    assert len(result["business_insights"]) >= 2
    assert "BI-AGENT PRO" in result["executive_summary"]
