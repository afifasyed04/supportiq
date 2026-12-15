from app.core.database import execute_query
import pandas as pd


def detect_anomalies(reference_date):

    df = execute_query("SELECT * FROM tickets")

    df["age_hours"] = (
        pd.Timestamp(reference_date)
        - pd.to_datetime(df["created_at"])
    ).dt.total_seconds() / 3600

    resolved = df[
        df["status"].eq("Resolved")
        & ~df["data_quality_flag"]
    ]

    durations = resolved[
        "resolution_time_hrs"
    ].dropna()

    threshold = None

    if len(durations) >= 4:

        q1 = durations.quantile(0.25)
        q3 = durations.quantile(0.75)

        iqr = q3 - q1

        threshold = float(q3 + 1.5 * iqr)

    anomalies = []

    for _, row in df.iterrows():

        def add_anomaly(kind, severity, value, limit, reason):

            anomalies.append({
                "ticket_id": row["ticket_id"],
                "agent_id": row["agent_id"],
                "priority": row["priority"],
                "category": row["category"],
                "status": row["status"],
                "created_at": row["created_at"],
                "resolved_at": row["resolved_at"],
                "customer_rating": row["customer_rating"],
                "response_time_hrs": row["response_time_hrs"],
                "resolution_time_hrs": row["resolution_time_hrs"],
                "age_hours": row["age_hours"],
                "breach_duration_hours": (
                    row["age_hours"]
                    if row["is_unresolved"]
                    else row["resolution_time_hrs"]
                ),
                "data_quality_flag": row["data_quality_flag"],
                "issue_summary": row["issue_summary"],
                "anomaly_type": kind,
                "severity": severity,
                "observed_value": value,
                "threshold": limit,
                "reason": reason
            })

        unresolved = row["status"] != "Resolved"

        limit = (
            12 if row["priority"] == "Critical"
            else 24
        )

        if (
            unresolved
            and row["priority"] in ["High", "Critical"]
            and row["age_hours"] > limit
        ):

            add_anomaly(
                "OVERDUE_TICKET",
                "Critical" if limit == 12 else "High",
                float(row["age_hours"]),
                limit,
                "Unresolved ticket exceeds configured threshold"
            )

        if (
            row["status"] == "Resolved"
            and not row["data_quality_flag"]
            and threshold is not None
            and pd.notna(row["resolution_time_hrs"])
            and row["resolution_time_hrs"] > threshold
        ):

            add_anomaly(
                "RESOLUTION_OUTLIER",
                "High",
                float(row["resolution_time_hrs"]),
                threshold,
                "Resolution time exceeds IQR upper bound"
            )

        if row["data_quality_flag"]:

            add_anomaly(
                "DATA_QUALITY",
                "Medium",
                None,
                None,
                "Ticket contains inconsistent duration or rating data"
            )

        if pd.notna(row["customer_rating"]):

            if row["customer_rating"] <= 2:

                add_anomaly(
                    "LOW_CUSTOMER_RATING",
                    "Medium",
                    float(row["customer_rating"]),
                    2,
                    "Customer satisfaction requires review"
                )

    return anomalies