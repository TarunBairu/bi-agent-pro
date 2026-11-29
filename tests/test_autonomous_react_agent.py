import pytest
import pandas as pd
from app.agents.autonomous_react_agent import autonomous_react_agent
from app.tools.agent_tools import AgentToolDispatcher, TOOL_DEFINITIONS

def test_tool_definitions_registry():
    assert len(TOOL_DEFINITIONS) >= 7
    tool_names = [t["function"]["name"] for t in TOOL_DEFINITIONS]
    assert "get_schema_and_preview" in tool_names
    assert "compute_kpis" in tool_names
    assert "detect_outliers" in tool_names
    assert "run_group_breakdown" in tool_names
    assert "run_anomaly_detection" in tool_names
    assert "fit_predictive_regression" in tool_names

def test_tool_dispatcher_execution():
    df = pd.DataFrame({
        "City": ["Vijayawada", "Guntur", "Vijayawada", "Nellore", "Tirupati"],
        "Revenue": [5000.0, 2500.0, 7500.0, 1200.0, 3100.0]
    })

    # Test get_schema_and_preview
    res_schema = AgentToolDispatcher.execute("get_schema_and_preview", {}, df)
    assert res_schema["status"] == "success"
    assert res_schema["total_rows"] == 5
    assert "City" in res_schema["categorical_columns"]
    assert "Revenue" in res_schema["numerical_columns"]

    # Test compute_kpis
    res_kpis = AgentToolDispatcher.execute("compute_kpis", {"columns": ["Revenue"]}, df)
    assert res_kpis["status"] == "success"
    assert len(res_kpis["kpis"]) == 1
    assert res_kpis["kpis"][0]["total"] == 19300.0

    # Test run_group_breakdown
    res_bd = AgentToolDispatcher.execute("run_group_breakdown", {"dimension": "City", "metric": "Revenue"}, df)
    assert res_bd["status"] == "success"
    assert res_bd["breakdown"]["top_performer"] == "Vijayawada"

    # Test detect_outliers
    res_outliers = AgentToolDispatcher.execute("detect_outliers", {"column": "Revenue"}, df)
    assert res_outliers["status"] == "success"
    assert "outlier_count" in res_outliers["outliers"]

def test_autonomous_react_agent_loop():
    df = pd.DataFrame({
        "Region": ["North", "South", "East", "West", "North", "South"],
        "Sales": [1000.0, 2000.0, 1500.0, 3000.0, 4500.0, 2200.0]
    })
    goal = "Find the top sales region and check if there are outliers."
    result = autonomous_react_agent.run_goal(df, goal, dataset_id="test_sales_df", max_steps=4)

    assert result["status"] == "completed"
    assert result["goal"] == goal
    assert len(result["steps"]) > 0
    assert len(result["tools_used"]) > 0
    assert result["final_answer"] is not None
    assert len(result["final_answer"]) > 20
    assert "duration_seconds" in result
