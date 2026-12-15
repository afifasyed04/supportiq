import pandas as pd
import pytest

from fastapi.testclient import TestClient

import app.main as main_module

from app.schemas import QueryPlan


@pytest.fixture
def client(monkeypatch):

    # Avoid initializing the real company dataset.
    monkeypatch.setattr(
        main_module,
        "initialize_database",
        lambda: 0
    )

    with TestClient(main_module.app) as test_client:

        yield test_client


def test_openapi_available(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200


def test_swagger_available(client):

    response = client.get("/docs")

    assert response.status_code == 200


def test_health_endpoint(client, monkeypatch):

    monkeypatch.setattr(
        main_module,
        "execute_query",
        lambda *args, **kwargs:
            pd.DataFrame({"ok": [1]})
    )

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    assert response.json()["database"] is True


def test_query_empty_question(client):

    response = client.post(
        "/api/v1/query",
        json={
            "question": "",
            "time_mode": "dataset"
        }
    )

    assert response.status_code == 422


def test_query_missing_question(client):

    response = client.post(
        "/api/v1/query",
        json={"time_mode": "dataset"}
    )

    assert response.status_code == 422


def test_invalid_time_mode(client):

    response = client.post(
        "/api/v1/query",
        json={
            "question": "How many tickets?",
            "time_mode": "invalid"
        }
    )

    assert response.status_code == 422


def test_unknown_endpoint(client):

    response = client.get("/api/v1/nonexistent")

    assert response.status_code == 404


def test_unsupported_query(client, monkeypatch):

    monkeypatch.setattr(
        main_module,
        "get_reference_date",
        lambda: pd.Timestamp("2024-03-30 18:06:00")
    )

    monkeypatch.setattr(
        main_module,
        "generate_query_plan",
        lambda *args, **kwargs:
            QueryPlan(intent="unsupported")
    )

    response = client.post(
        "/api/v1/query",
        json={
            "question": "Delete all tickets",
            "time_mode": "dataset"
        }
    )

    assert response.status_code == 200

    assert response.json()["intent"] == "unsupported"

    assert response.json()["data"] == []


def test_successful_analytical_query(
    client, monkeypatch
):

    monkeypatch.setattr(
        main_module,
        "get_reference_date",
        lambda: pd.Timestamp("2024-03-30 18:06:00")
    )

    monkeypatch.setattr(
        main_module,
        "generate_query_plan",
        lambda *args, **kwargs:
            QueryPlan(
                intent="aggregate",
                metric="count",
                column="ticket_id"
            )
    )

    monkeypatch.setattr(
        main_module,
        "run_query",
        lambda *args, **kwargs: {
            "sql": "SELECT COUNT(*) AS result FROM tickets",
            "parameters": [],
            "data": pd.DataFrame({"result": [500]}),
            "rows_returned": 1
        }
    )

    response = client.post(
        "/api/v1/query",
        json={
            "question": "How many tickets are there?",
            "time_mode": "dataset"
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert result["data"][0]["result"] == 500

    assert "sql" in result

    assert "metadata" in result


def test_anomaly_endpoint(client, monkeypatch):

    monkeypatch.setattr(
        main_module,
        "get_reference_date",
        lambda: pd.Timestamp("2024-03-30 18:06:00")
    )

    monkeypatch.setattr(
        main_module,
        "detect_anomalies",
        lambda *args, **kwargs: [
            {
                "ticket_id": "TKT-001",
                "anomaly_type": "OVERDUE_TICKET",
                "severity": "Critical"
            }
        ]
    )

    response = client.get("/api/v1/anomalies")

    assert response.status_code == 200

    result = response.json()

    assert result["count"] == 1

    assert result["data"][0]["severity"] == "Critical"