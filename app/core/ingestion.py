import pandas as pd
from pathlib import Path

REQUIRED_COLUMNS = {
    "ticket_id",
    "created_at",
    "category",
    "priority",
    "status",
    "response_time_hrs",
    "resolution_time_hrs",
    "agent_id",
    "customer_rating",
    "issue_summary"
}


def load_tickets(file_path: Path) -> pd.DataFrame:

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    if file_path.suffix.lower() == ".xlsx":
        df = pd.read_excel(file_path)

    elif file_path.suffix.lower() == ".csv":
        df = pd.read_csv(file_path)

    else:
        raise ValueError("Unsupported file format")

    df.columns = df.columns.str.strip().str.lower()

    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df[list(sorted(REQUIRED_COLUMNS))].copy()

    df["created_at"] = pd.to_datetime(
        df["created_at"],
        errors="raise"
    )

    if df["created_at"].isna().any():
        raise ValueError("Missing creation timestamps")

    for column in ["status", "priority", "category"]:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.title()
        )

    for column in ["ticket_id", "agent_id"]:
        df[column] = (
            df[column].astype("string").str.strip()
        )

        if df[column].isna().any() or df[column].eq("").any():
            raise ValueError(f"Missing {column}")

    numeric_columns = [
        "response_time_hrs",
        "resolution_time_hrs",
        "customer_rating"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

    if df["ticket_id"].duplicated().any():
        raise ValueError("Duplicate ticket IDs detected")

    allowed_values = {
        "status": ["Open", "Resolved", "Escalated"],
        "priority": ["Low", "Medium", "High", "Critical"],
        "category": ["Billing", "Technical", "General"]
    }

    for column, allowed in allowed_values.items():
        if not df[column].isin(allowed).all():
            raise ValueError(f"Invalid values in {column}")

    df["resolved_at"] = (
        df["created_at"]
        + pd.to_timedelta(
            df["resolution_time_hrs"],
            unit="h"
        )
    ).where(df["status"].eq("Resolved"))

    df["is_unresolved"] = df["status"].ne("Resolved")

    df["data_quality_flag"] = (
        (
            df["resolution_time_hrs"]
            < df["response_time_hrs"]
        )
        | df["response_time_hrs"].lt(0)
        | df["resolution_time_hrs"].lt(0)
        | (
            df["customer_rating"].notna()
            & ~df["customer_rating"].isin([1, 2, 3, 4, 5])
        )
        | (
            df["status"].eq("Resolved")
            & df["resolution_time_hrs"].isna()
        )
    )

    return df