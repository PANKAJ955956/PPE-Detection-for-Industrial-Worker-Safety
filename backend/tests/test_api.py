import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_api_root_endpoint():
    """
    Verifies that the root endpoint responds with online system status details.
    """
    response = client.get("/")
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["status"] == "online"
    assert "version" in json_data

def test_api_prometheus_metrics_endpoint():
    """
    Verifies that the /metrics endpoint displays data for Prometheus scrapers.
    """
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
