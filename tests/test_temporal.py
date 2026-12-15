
import pytest

from app.schemas import QueryPlan
from app.services.temporal import apply_temporal_filters


REFERENCE = "2024-03-30 18:06:00"


@pytest.mark.parametrize(
    "period,year,month,start,end,end_operator",
    [
        (
            "this_week", None, None,
            "2024-03-25 00:00:00",
            "2024-03-30 18:06:00", "<="
        ),
        (
            "this_month", None, None,
            "2024-03-01 00:00:00",
            "2024-03-30 18:06:00", "<="
        ),
        (
            "last_week", None, None,
            "2024-03-18 00:00:00",
            "2024-03-25 00:00:00", "<"
        ),
        (
            "last_month", None, None,
            "2024-02-01 00:00:00",
            "2024-03-01 00:00:00", "<"
        ),
        (
            "specific_month", 2024, 2,
            "2024-02-01 00:00:00",
            "2024-03-01 00:00:00", "<"
        ),
        (
            "specific_month", 2023, 2,
            "2023-02-01 00:00:00",
            "2023-03-01 00:00:00", "<"
        ),
        (
            "specific_month", 2024, 12,
            "2024-12-01 00:00:00",
            "2025-01-01 00:00:00", "<"
        )
    ]
)
def test_calendar_periods(
    period, year, month,
    start, end, end_operator
):

    plan = QueryPlan(
        intent="aggregate",
        time_period=period,
        date_column="created_at",
        year=year,
        month=month
    )

    result = apply_temporal_filters(
        plan, REFERENCE
    )

    assert len(result.filters) == 2
    assert result.filters[0].value == start
    assert result.filters[0].operator == ">="
    assert result.filters[1].value == end
    assert result.filters[1].operator == end_operator


def test_no_period():

    plan = QueryPlan(intent="aggregate")

    assert apply_temporal_filters(
        plan, REFERENCE
    ) == plan


def test_missing_month_parameters():

    plan = QueryPlan(
        intent="aggregate",
        time_period="specific_month"
    )

    with pytest.raises(ValueError):

        apply_temporal_filters(
            plan, REFERENCE
        )


def test_resolution_outlier_date_column():

    plan = QueryPlan(
        intent="anomaly",
        anomaly_type="RESOLUTION_OUTLIER",
        time_period="this_week"
    )

    result = apply_temporal_filters(
        plan, REFERENCE
    )

    assert result.date_column == "resolved_at"

    assert all(
        f.column == "resolved_at"
        for f in result.filters
    )


def test_default_creation_date():

    plan = QueryPlan(
        intent="aggregate",
        time_period="this_month"
    )

    result = apply_temporal_filters(
        plan, REFERENCE
    )

    assert result.date_column == "created_at"


def test_preserves_non_date_filters():

    plan = QueryPlan(
        intent="aggregate",
        time_period="this_month",
        filters=[
            {
                "column": "status",
                "operator": "=",
                "value": "Resolved"
            }
        ]
    )

    result = apply_temporal_filters(
        plan, REFERENCE
    )

    assert len(result.filters) == 3
    assert result.filters[0].column == "status"
    assert result.filters[0].value == "Resolved"


def test_replaces_old_date_boundaries():

    plan = QueryPlan(
        intent="aggregate",
        time_period="specific_month",
        date_column="created_at",
        year=2024,
        month=2,
        filters=[
            {
                "column": "created_at",
                "operator": "<=",
                "value": "2024-02-29"
            }
        ]
    )

    result = apply_temporal_filters(
        plan, REFERENCE
    )

    assert len(result.filters) == 2

    assert result.filters[1].value == (
        "2024-03-01 00:00:00"
    )

    assert result.filters[1].operator == "<"
