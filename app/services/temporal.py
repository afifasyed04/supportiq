import pandas as pd

from app.schemas import QueryPlan, Filter


def apply_temporal_filters(
    plan: QueryPlan,
    reference_date
) -> QueryPlan:

    if plan.time_period is None:
        return plan

    reference = pd.Timestamp(reference_date)

    period = plan.time_period

    date_column = plan.date_column

    if date_column is None:

        if plan.anomaly_type == "RESOLUTION_OUTLIER":
            date_column = "resolved_at"
        else:
            date_column = "created_at"

    month_start = (
        reference.normalize().replace(day=1)
    )

    week_start = (
        reference.normalize()
        - pd.Timedelta(days=reference.weekday())
    )

    inclusive_end = False

    if period == "this_week":

        start = week_start
        end = reference
        inclusive_end = True

    elif period == "this_month":

        start = month_start
        end = reference
        inclusive_end = True

    elif period == "last_week":

        start = week_start - pd.Timedelta(days=7)
        end = week_start

    elif period == "last_month":

        start = month_start - pd.DateOffset(months=1)
        end = month_start

    elif period == "specific_month":

        if plan.year is None or plan.month is None:

            raise ValueError(
                "A specific month requires year and month."
            )

        start = pd.Timestamp(
            year=plan.year,
            month=plan.month,
            day=1
        )

        end = start + pd.DateOffset(months=1)

    else:

        raise ValueError("Unsupported time period")

    # Replace model-generated date filters on the
    # selected date column with deterministic boundaries.

    filters = [
        f for f in plan.filters
        if f.column != date_column
    ]

    filters.extend([
        Filter(
            column=date_column,
            operator=">=",
            value=start.isoformat(sep=" ")
        ),
        Filter(
            column=date_column,
            operator="<=" if inclusive_end else "<",
            value=end.isoformat(sep=" ")
        )
    ])

    updated = plan.model_dump()

    updated["filters"] = [
        f.model_dump() for f in filters
    ]

    updated["date_column"] = date_column

    return QueryPlan.model_validate(updated)