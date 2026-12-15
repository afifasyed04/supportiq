from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


Column = Literal[
    "ticket_id",
    "created_at",
    "resolved_at",
    "category",
    "priority",
    "status",
    "agent_id",
    "customer_rating",
    "response_time_hrs",
    "resolution_time_hrs",
    "issue_summary",
    "data_quality_flag",
    "age_hours",
    "breach_duration_hours"
]


class Filter(BaseModel):

    model_config = ConfigDict(extra="forbid")

    column: Column

    operator: Literal[
        "=",
        "!=",
        ">",
        "<",
        ">=",
        "<=",
        "in",
        "is_null",
        "is_not_null"
    ]

    value: str | float | bool | list[str] | None = None


class QueryPlan(BaseModel):

    model_config = ConfigDict(extra="forbid")

    intent: Literal[
        "aggregate",
        "list",
        "anomaly",
        "unsupported"
    ]

    metric: Literal[
        "count",
        "avg",
        "sum",
        "min",
        "max"
    ] = "count"

    column: Column = "ticket_id"

    group_by: list[Column] = Field(
        default_factory=list,
        max_length=3
    )

    filters: list[Filter] = Field(
        default_factory=list,
        max_length=12
    )

    order: Literal["ASC", "DESC"] = "DESC"

    limit: int = Field(
        default=100,
        ge=1,
        le=500
    )

    anomaly_type: Literal[
        "OVERDUE_TICKET",
        "RESOLUTION_OUTLIER",
        "DATA_QUALITY",
        "LOW_CUSTOMER_RATING"
    ] | None = None

    time_period: Literal[
        "this_week",
        "this_month",
        "specific_month",
        "last_month",
        "last_week"
    ] | None = None

    date_column: Literal[
        "created_at",
        "resolved_at"
    ] | None = None

    year: int | None = Field(
        default=None,
        ge=1900,
        le=2100
    )

    month: int | None = Field(
        default=None,
        ge=1,
        le=12
    )


class QueryRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=1000
    )

    time_mode: Literal[
        "dataset",
        "current"
    ] = "dataset"