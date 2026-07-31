from __future__ import annotations

from fastapi.testclient import TestClient

from calendar_meeting_scheduling_agent.api import create_app


def test_health_endpoint_lists_calendar_tools() -> None:
    client = TestClient(create_app())
    response = client.get("/health")
    assert response.status_code == 200
    assert "solve_availability" in response.json()["tools"]


def test_run_endpoint_solves_availability() -> None:
    client = TestClient(create_app())
    response = client.post("/v1/agent/run", json={"prompt": "find slots for team-sync"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"
    assert "candidate slot" in payload["final_answer"]
