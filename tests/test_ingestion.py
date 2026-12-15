import pandas as pd
import pytest

from app.core.ingestion import load_tickets


@pytest.fixture
def sample_tickets():

    return pd.DataFrame([
        {
            "ticket_id": "TKT-001",
            "created_at": "2024-03-01 10:00:00",
            "category": "Technical",
            "priority": "High",
            "status": "Resolved",
            "response_time_hrs": 1.0,
            "resolution_time_hrs": 5.0,
            "agent_id": "AGT-01",
            "customer_rating": 4,
            "issue_summary": "API timeout"
        },
        {
            "ticket_id": "TKT-002",
            "created_at": "2024-03-02 10:00:00",
            "category": "Billing",
            "priority": "Critical",
            "status": "Open",
            "response_time_hrs": 2.0,
            "resolution_time_hrs": None,
            "agent_id": "AGT-02",
            "customer_rating": None,
            "issue_summary": "Payment failed"
        }
    ])


def save_dataset(df, tmp_path):

    path = tmp_path / "tickets.csv"
    df.to_csv(path, index=False)

    return path


def test_csv_ingestion(sample_tickets, tmp_path):

    path = save_dataset(sample_tickets, tmp_path)

    result = load_tickets(path)

    assert len(result) == 2


def test_excel_ingestion(sample_tickets, tmp_path):

    path = tmp_path / "tickets.xlsx"

    sample_tickets.to_excel(path, index=False)

    result = load_tickets(path)

    assert len(result) == 2


def test_missing_file(tmp_path):

    with pytest.raises(FileNotFoundError):

        load_tickets(tmp_path / "missing.csv")


def test_missing_required_column(sample_tickets, tmp_path):

    df = sample_tickets.drop(columns=["ticket_id"])

    path = save_dataset(df, tmp_path)

    with pytest.raises(ValueError):

        load_tickets(path)


def test_duplicate_ticket_ids(sample_tickets, tmp_path):

    sample_tickets.loc[1, "ticket_id"] = "TKT-001"

    path = save_dataset(sample_tickets, tmp_path)

    with pytest.raises(ValueError):

        load_tickets(path)


def test_invalid_status(sample_tickets, tmp_path):

    sample_tickets.loc[0, "status"] = "Unknown"

    path = save_dataset(sample_tickets, tmp_path)

    with pytest.raises(ValueError):

        load_tickets(path)


def test_preserves_missing_ratings(sample_tickets, tmp_path):

    path = save_dataset(sample_tickets, tmp_path)

    result = load_tickets(path)

    assert pd.isna(result.iloc[1]["customer_rating"])


def test_preserves_missing_resolution(sample_tickets, tmp_path):

    path = save_dataset(sample_tickets, tmp_path)

    result = load_tickets(path)

    assert pd.isna(result.iloc[1]["resolution_time_hrs"])


def test_derived_resolution_timestamp(
    sample_tickets, tmp_path
):

    path = save_dataset(sample_tickets, tmp_path)

    result = load_tickets(path)

    expected = pd.Timestamp("2024-03-01 15:00:00")

    assert result.iloc[0]["resolved_at"] == expected


def test_unresolved_flag(sample_tickets, tmp_path):

    path = save_dataset(sample_tickets, tmp_path)

    result = load_tickets(path)

    assert not bool(result.iloc[0]["is_unresolved"])
    assert bool(result.iloc[1]["is_unresolved"])


def test_inconsistent_duration_flag(
    sample_tickets, tmp_path
):

    sample_tickets.loc[0, "response_time_hrs"] = 10

    sample_tickets.loc[0, "resolution_time_hrs"] = 2

    path = save_dataset(sample_tickets, tmp_path)

    result = load_tickets(path)

    assert bool(result.iloc[0]["data_quality_flag"])


def test_invalid_rating_flag(sample_tickets, tmp_path):

    sample_tickets.loc[0, "customer_rating"] = 8

    path = save_dataset(sample_tickets, tmp_path)

    result = load_tickets(path)

    assert bool(result.iloc[0]["data_quality_flag"])


def test_category_normalization(sample_tickets, tmp_path):

    sample_tickets.loc[0, "category"] = " technical "

    path = save_dataset(sample_tickets, tmp_path)

    result = load_tickets(path)

    assert result.iloc[0]["category"] == "Technical"