
import pandas as pd

from app.schemas import QueryPlan
from app.services.anomaly_engine import detect_anomalies


def apply_anomaly_filters(df, filters):

    if df.empty:
        return df

    for f in filters:

        if f.column not in df.columns:
            raise ValueError(
                f"Unsupported anomaly filter: {f.column}"
            )

        series = df[f.column]
        value = f.value

        if f.column in ["created_at", "resolved_at"]:

            series = pd.to_datetime(series)

            if value is not None:

                if isinstance(value, list):
                    value = pd.to_datetime(value)
                else:
                    value = pd.Timestamp(value)

        if f.operator == "=":
            mask = series.eq(value)

        elif f.operator == "!=":
            mask = series.notna() & series.ne(value)

        elif f.operator == ">":
            mask = series.gt(value)

        elif f.operator == "<":
            mask = series.lt(value)

        elif f.operator == ">=":
            mask = series.ge(value)

        elif f.operator == "<=":
            mask = series.le(value)

        elif f.operator == "in":

            if not isinstance(
                value, (list, pd.DatetimeIndex)
            ):
                raise ValueError("IN requires a list")

            mask = series.isin(value)

        elif f.operator == "is_null":
            mask = series.isna()

        elif f.operator == "is_not_null":
            mask = series.notna()

        else:
            raise ValueError("Invalid anomaly filter")

        df = df[mask.fillna(False)]

    return df


def query_anomalies(
    plan: QueryPlan,
    reference_date
):

    records = detect_anomalies(reference_date)

    df = pd.DataFrame(records)

    if df.empty:

        return {
            "total_flags": 0,
            "unique_tickets": 0,
            "data": df,
            "anomaly_type": plan.anomaly_type
        }

    # Filter by anomaly classification.

    if plan.anomaly_type:

        df = df[
            df["anomaly_type"].eq(
                plan.anomaly_type
            )
        ].copy()

    # Apply analytical and temporal filters.

    df = apply_anomaly_filters(
        df,
        plan.filters
    )

    # Prioritize critical alerts.

    severity_order = {
        "Critical": 0,
        "High": 1,
        "Medium": 2
    }

    if not df.empty:

        df = df.assign(
            severity_rank=df["severity"].map(
                severity_order
            )
        ).sort_values([
            "severity_rank",
            "ticket_id"
        ])

        df = df.drop(
            columns=["severity_rank"]
        )

    total_flags = len(df)

    unique_tickets = (
        df["ticket_id"].nunique()
        if not df.empty else 0
    )

    return {
        "total_flags": total_flags,
        "unique_tickets": int(unique_tickets),
        "data": df.head(plan.limit),
        "anomaly_type": plan.anomaly_type
    }
