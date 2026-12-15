
import pandas as pd
import pytest

from app.schemas import QueryPlan, Filter
from app.services import anomaly_query
from app.services.temporal import apply_temporal_filters


REFERENCE = "2024-03-30 18:06:00"


@pytest.fixture
def sample_anomalies():

    return [
        {
            "ticket_id": "TKT-001",
            "anomaly_type": "OVERDUE_TICKET",
            "severity": "Critical",
            "resolved_at": None,
            "observed_value": 30,
            "category": "Technical"
        },
        {
            "ticket_id": "TKT-002",
            "anomaly_type": "RESOLUTION_OUTLIER",
            "severity": "High",
            "resolved_at": "2024-03-27 12:00:00",
            "observed_value": 100,
            "category": "Technical"
        },
        {
            "ticket_id": "TKT-003",
            "anomaly_type": "DATA_QUALITY",
            "severity": "Medium",
            "resolved_at": "2024-03-20 10:00:00",
            "observed_value": 2,
            "category": "Billing"
        },
        {
            "ticket_id": "TKT-004",
            "anomaly_type": "LOW_CUSTOMER_RATING",
            "severity": "Medium",
            "resolved_at": "2024-03-28 10:00:00",
            "observed_value": 1,
            "category": "General"
        },
        {
            "ticket_id": "TKT-005",
            "anomaly_type": "RESOLUTION_OUTLIER",
            "severity": "High",
            "resolved_at": "2024-03-10 10:00:00",
            "observed_value": 90,
            "category": "Billing"
        }
    ]


@pytest.fixture
def mock_detector(monkeypatch, sample_anomalies):

    monkeypatch.setattr(
        anomaly_query,
        "detect_anomalies",
        lambda reference: sample_anomalies
    )


@pytest.mark.parametrize(
    "anomaly_type,count",
    [
        ("OVERDUE_TICKET", 1),
        ("RESOLUTION_OUTLIER", 2),
        ("DATA_QUALITY", 1),
        ("LOW_CUSTOMER_RATING", 1)
    ]
)
def test_anomaly_classification(
    mock_detector, anomaly_type, count
):

    plan = QueryPlan(
        intent="anomaly",
        anomaly_type=anomaly_type
    )

    result = anomaly_query.query_anomalies(
        plan, REFERENCE
    )

    assert result["total_flags"] == count

    assert all(
        result["data"]["anomaly_type"]
        == anomaly_type
    )


def test_weekly_resolution_anomalies(mock_detector):

    plan = QueryPlan(
        intent="anomaly",
        anomaly_type="RESOLUTION_OUTLIER",
        time_period="this_week",
        date_column="resolved_at"
    )

    plan = apply_temporal_filters(
        plan, REFERENCE
    )

    result = anomaly_query.query_anomalies(
        plan, REFERENCE
    )

    assert result["total_flags"] == 1

    assert result["data"].iloc[0]["ticket_id"] == (
        "TKT-002"
    )


def test_limit_applied_after_filtering(mock_detector):

    plan = QueryPlan(
        intent="anomaly",
        anomaly_type="RESOLUTION_OUTLIER",
        limit=1
    )

    result = anomaly_query.query_anomalies(
        plan, REFERENCE
    )

    assert result["total_flags"] == 2
    assert len(result["data"]) == 1


def test_severity_sorting(mock_detector):

    plan = QueryPlan(
        intent="anomaly",
        limit=1
    )

    result = anomaly_query.query_anomalies(
        plan, REFERENCE
    )

    assert result["data"].iloc[0]["severity"] == (
        "Critical"
    )


def test_empty_anomaly_dataset(monkeypatch):

    monkeypatch.setattr(
        anomaly_query,
        "detect_anomalies",
        lambda reference: []
    )

    result = anomaly_query.query_anomalies(
        QueryPlan(intent="anomaly"),
        REFERENCE
    )

    assert result["total_flags"] == 0
    assert result["unique_tickets"] == 0
    assert result["data"].empty


@pytest.mark.parametrize(
    "operator,value,count",
    [
        ("=", "Technical", 2),
        ("!=", "Technical", 3),
        ("in", ["Technical", "Billing"], 4),
        ("is_not_null", None, 5),
        ("is_null", None, 0)
    ]
)
def test_category_filters(
    sample_anomalies, operator, value, count
):

    df = pd.DataFrame(sample_anomalies)

    filters = [
        Filter(
            column="category",
            operator=operator,
            value=value
        )
    ]

    result = anomaly_query.apply_anomaly_filters(
        df, filters
    )

    assert len(result) == count


@pytest.mark.parametrize(
    "operator,value,count",
    [
        (">", "2024-03-20 10:00:00", 2),
        (">=", "2024-03-20 10:00:00", 3),
        ("<", "2024-03-20 10:00:00", 1),
        ("<=", "2024-03-20 10:00:00", 2)
    ]
)
def test_date_comparisons(
    sample_anomalies, operator, value, count
):

    df = pd.DataFrame(sample_anomalies)

    filters = [
        Filter(
            column="resolved_at",
            operator=operator,
            value=value
        )
    ]

    result = anomaly_query.apply_anomaly_filters(
        df, filters
    )

    assert len(result) == count


def test_unsupported_filter_column(sample_anomalies):

    df = pd.DataFrame(sample_anomalies)

    filters = [
        Filter(
            column="issue_summary",
            operator="=",
            value="Example"
        )
    ]

    with pytest.raises(ValueError):

        anomaly_query.apply_anomaly_filters(
            df, filters
        )


def test_unique_ticket_count(
    monkeypatch, sample_anomalies
):

    records = sample_anomalies + [
        {
            **sample_anomalies[0],
            "anomaly_type": "DATA_QUALITY"
        }
    ]

    monkeypatch.setattr(
        anomaly_query,
        "detect_anomalies",
        lambda reference: records
    )

    result = anomaly_query.query_anomalies(
        QueryPlan(intent="anomaly"),
        REFERENCE
    )

    assert result["total_flags"] == 6
    assert result["unique_tickets"] == 5
