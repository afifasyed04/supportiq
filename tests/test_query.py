import pytest
from pydantic import ValidationError

from app.schemas import QueryPlan

from app.services.query_engine import compile_query


def test_valid_query_plan():

    plan = QueryPlan(
        intent="aggregate",
        metric="count"
    )

    sql, params = compile_query(
        plan,
        "2024-03-30 18:06:00"
    )

    assert "COUNT(*)" in sql


def test_invalid_column_rejected():

    with pytest.raises(ValidationError):

        QueryPlan(
            intent="aggregate",
            column="password"
        )


def test_invalid_operation_rejected():

    with pytest.raises(ValidationError):

        QueryPlan(
            intent="delete"
        )


def test_query_limit():

    with pytest.raises(ValidationError):

        QueryPlan(
            intent="list",
            limit=1000000
        )


def test_filter_values_parameterized():

    malicious_value = "'; DROP TABLE tickets; --"

    plan = QueryPlan(
        intent="list",
        filters=[
            {
                "column": "category",
                "operator": "=",
                "value": malicious_value
            }
        ]
    )

    sql, params = compile_query(
        plan,
        "2024-03-30 18:06:00"
    )

    assert malicious_value not in sql

    assert malicious_value in params