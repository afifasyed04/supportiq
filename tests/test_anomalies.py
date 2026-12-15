import pandas as pd
import pytest

from app.services import anomaly_engine


REFERENCE_DATE = pd.Timestamp("2024-03-30 18:06:00")


def make_ticket(
    ticket_id,
    priority="Medium",
    status="Open",
    age_hours=48,
    resolution_time=None,
    rating=None,
    quality_flag=False
):

    created_at = (
        REFERENCE_DATE
        - pd.Timedelta(hours=age_hours)
    )

    resolved_at = (
        created_at + pd.Timedelta(hours=resolution_time)
        if resolution_time is not None
        and status == "Resolved"
        else pd.NaT
    )

    return {
        "ticket_id": ticket_id,
        "agent_id": "AGT-01",
        "priority": priority,
        "category": "Technical",
        "status": status,
        "created_at": created_at,
        "resolved_at": resolved_at,
        "customer_rating": rating,
        "response_time_hrs": 1.0,
        "resolution_time_hrs": resolution_time,
        "is_unresolved": status != "Resolved",
        "data_quality_flag": quality_flag,
        "issue_summary": "Synthetic test ticket"
    }


def run_detector(monkeypatch, tickets):

    df = pd.DataFrame(tickets)

    monkeypatch.setattr(
        anomaly_engine,
        "execute_query",
        lambda *args, **kwargs: df.copy()
    )

    return anomaly_engine.detect_anomalies(
        REFERENCE_DATE
    )


def test_critical_overdue(monkeypatch):

    tickets = [
        make_ticket(
            "TKT-001",
            priority="Critical",
            age_hours=13
        )
    ]

    results = run_detector(monkeypatch, tickets)

    assert any(
        x["anomaly_type"] == "OVERDUE_TICKET"
        and x["severity"] == "Critical"
        for x in results
    )


def test_high_priority_overdue(monkeypatch):

    tickets = [
        make_ticket(
            "TKT-001",
            priority="High",
            age_hours=25
        )
    ]

    results = run_detector(monkeypatch, tickets)

    assert any(
        x["anomaly_type"] == "OVERDUE_TICKET"
        and x["severity"] == "High"
        for x in results
    )


@pytest.mark.parametrize(
    "priority,age",
    [
        ("Critical", 12),
        ("High", 24)
    ]
)
def test_exact_threshold_not_overdue(
    monkeypatch, priority, age
):

    tickets = [
        make_ticket(
            "TKT-001",
            priority=priority,
            age_hours=age
        )
    ]

    results = run_detector(monkeypatch, tickets)

    assert not any(
        x["anomaly_type"] == "OVERDUE_TICKET"
        for x in results
    )


def test_resolved_ticket_not_overdue(monkeypatch):

    tickets = [
        make_ticket(
            "TKT-001",
            priority="Critical",
            status="Resolved",
            age_hours=100,
            resolution_time=5,
            rating=5
        )
    ]

    results = run_detector(monkeypatch, tickets)

    assert not any(
        x["anomaly_type"] == "OVERDUE_TICKET"
        for x in results
    )


def test_low_priority_not_overdue(monkeypatch):

    tickets = [
        make_ticket(
            "TKT-001",
            priority="Low",
            age_hours=100
        )
    ]

    results = run_detector(monkeypatch, tickets)

    assert not any(
        x["anomaly_type"] == "OVERDUE_TICKET"
        for x in results
    )


def test_low_customer_rating(monkeypatch):

    tickets = [
        make_ticket(
            "TKT-001",
            status="Resolved",
            resolution_time=5,
            rating=2
        )
    ]

    results = run_detector(monkeypatch, tickets)

    assert any(
        x["anomaly_type"] == "LOW_CUSTOMER_RATING"
        for x in results
    )


def test_missing_rating_not_flagged(monkeypatch):

    tickets = [
        make_ticket(
            "TKT-001",
            rating=None
        )
    ]

    results = run_detector(monkeypatch, tickets)

    assert not any(
        x["anomaly_type"] == "LOW_CUSTOMER_RATING"
        for x in results
    )


def test_data_quality_anomaly(monkeypatch):

    tickets = [
        make_ticket(
            "TKT-001",
            status="Resolved",
            resolution_time=0.5,
            quality_flag=True
        )
    ]

    results = run_detector(monkeypatch, tickets)

    assert any(
        x["anomaly_type"] == "DATA_QUALITY"
        for x in results
    )


def test_resolution_outlier(monkeypatch):

    durations = [4, 5, 5, 6, 6, 7, 100]

    tickets = [
        make_ticket(
            f"TKT-{index:03}",
            status="Resolved",
            age_hours=200,
            resolution_time=duration,
            rating=4
        )
        for index, duration in enumerate(durations)
    ]

    results = run_detector(monkeypatch, tickets)

    outliers = [
        x for x in results
        if x["anomaly_type"] == "RESOLUTION_OUTLIER"
    ]

    assert len(outliers) == 1

    assert outliers[0]["observed_value"] == 100


def test_multiple_flags_per_ticket(monkeypatch):

    tickets = [
        make_ticket(
            "TKT-001",
            status="Resolved",
            resolution_time=0.5,
            rating=1,
            quality_flag=True
        )
    ]

    results = run_detector(monkeypatch, tickets)

    anomaly_types = {
        x["anomaly_type"]
        for x in results
    }

    assert "DATA_QUALITY" in anomaly_types
    assert "LOW_CUSTOMER_RATING" in anomaly_types


def test_escalated_ticket_is_unresolved(monkeypatch):

    tickets = [
        make_ticket(
            "TKT-001",
            priority="Critical",
            status="Escalated",
            age_hours=48
        )
    ]

    results = run_detector(monkeypatch, tickets)

    assert any(
        x["anomaly_type"] == "OVERDUE_TICKET"
        for x in results
    )