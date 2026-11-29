import os
import sys
import pytest
from fastapi.testclient import TestClient

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.main import app

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

def test_api_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert len(data["agents"]) == 6

def test_api_overview_stats(client):
    response = client.get("/api/overview/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_datasets" in data
    assert "total_records_analyzed" in data

def test_load_sample_dataset_and_preview(client):
    # 1. Load sample dataset
    res_load = client.post("/api/datasets/load-sample/student")
    assert res_load.status_code == 200
    load_data = res_load.json()
    assert load_data["status"] == "success"
    ds_info = load_data["dataset"]
    dataset_id = ds_info["dataset_id"]

    # 2. List datasets
    res_list = client.get("/api/datasets")
    assert res_list.status_code == 200
    list_data = res_list.json()
    assert any(d["dataset_id"] == dataset_id for d in list_data["datasets"])

    # 3. Get single dataset
    res_get = client.get(f"/api/datasets/{dataset_id}")
    assert res_get.status_code == 200
    assert res_get.json()["rows"] == 350

    # 4. Preview dataset
    res_prev = client.get(f"/api/datasets/{dataset_id}/preview?limit=5")
    assert res_prev.status_code == 200
    prev_data = res_prev.json()
    assert len(prev_data["rows"]) == 5

def test_end_to_end_workflow_api(client):
    # Load sales sample
    res_load = client.post("/api/datasets/load-sample/sales")
    assert res_load.status_code == 200
    dataset_id = res_load.json()["dataset"]["dataset_id"]

    # Start full workflow
    res_wf = client.post(f"/api/workflow/start/{dataset_id}", json={"cleaning_mode": "auto"})
    assert res_wf.status_code == 200
    wf_data = res_wf.json()
    assert wf_data["status"] == "success"
    assert wf_data["workflow_status"] == "completed"
    workflow_id = wf_data["workflow_id"]

    # Check status endpoint
    res_status = client.get(f"/api/workflow/{workflow_id}/status")
    assert res_status.status_code == 200
    status_data = res_status.json()
    assert status_data["workflow_status"] == "completed"

    # Check logs endpoint
    res_logs = client.get(f"/api/workflow/{workflow_id}/logs")
    assert res_logs.status_code == 200
    logs_data = res_logs.json()
    assert logs_data["total_logs"] >= 5

    # Check PDF report download endpoint
    res_pdf = client.get(f"/api/reports/{dataset_id}/pdf")
    assert res_pdf.status_code == 200
    assert res_pdf.headers["content-type"] == "application/pdf"
    assert len(res_pdf.content) > 1000

    # Check Excel report download endpoint
    res_excel = client.get(f"/api/reports/{dataset_id}/excel")
    assert res_excel.status_code == 200
    assert "spreadsheetml" in res_excel.headers["content-type"]
    assert len(res_excel.content) > 1000

def test_autonomous_agent_api(client):
    res_load = client.post("/api/datasets/load-sample/sales")
    assert res_load.status_code == 200
    dataset_id = res_load.json()["dataset"]["dataset_id"]

    # Test both URL paths
    res1 = client.post(
        f"/api/datasets/{dataset_id}/autonomous-agent",
        json={"goal": "Find key KPIs", "max_steps": 3}
    )
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["status"] in ["completed", "success"]
    assert "steps" in data1
    assert "final_answer" in data1

    res2 = client.post(
        f"/api/agents/datasets/{dataset_id}/autonomous-agent",
        json={"goal": "Detect outliers", "max_steps": 3}
    )
    assert res2.status_code == 200
    assert res2.json()["status"] in ["completed", "success"]
