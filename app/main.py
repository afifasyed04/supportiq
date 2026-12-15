
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from time import perf_counter
import json
import logging

import pandas as pd

from fastapi import FastAPI, HTTPException
from groq import APIError

from app.config import GROQ_API_KEY, GROQ_MODEL

from app.core.database import (
    initialize_database,
    execute_query,
    get_reference_date
)

from app.schemas import QueryRequest

from app.services.llm import generate_query_plan
from app.services.query_engine import run_query
from app.services.anomaly_engine import detect_anomalies
from app.services.temporal import apply_temporal_filters
from app.services.anomaly_query import query_anomalies


logger = logging.getLogger(__name__)


# ==================================================
# APPLICATION INITIALIZATION
# ==================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    initialize_database()

    yield


app = FastAPI(
    title="SupportIQ API",
    description=(
        "Explainable AI-powered customer support analytics, "
        "anomaly detection and operational intelligence."
    ),
    version="1.1.0",
    lifespan=lifespan
)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def serialize(df):

    return json.loads(
        df.to_json(
            orient="records",
            date_format="iso"
        )
    )


def reference_for(mode):

    if mode == "current":

        return datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

    return get_reference_date()


def format_result(value, column, metric):

    if value is None:
        return "unavailable"

    if metric == "count":
        return f"{int(value):,}"

    if isinstance(value, (int, float)):

        if column == "customer_rating":
            return f"{value:.2f} out of 5"

        if (
            column.endswith("_hrs")
            or column.endswith("_hours")
        ):
            return f"{value:.2f} hours"

        return f"{value:,.2f}"

    return str(value)


def generate_answer(plan, rows):

    if not rows:

        return "No matching records were found."

    if plan.intent == "list":

        return (
            f"Showing {len(rows)} tickets "
            "matching your criteria."
        )

    metric_labels = {
        "count": "number of",
        "avg": "average",
        "sum": "total",
        "min": "minimum",
        "max": "maximum"
    }

    column_labels = {
        "ticket_id": "tickets",
        "customer_rating": "customer rating",
        "resolution_time_hrs": "resolution time",
        "response_time_hrs": "response time",
        "age_hours": "ticket age",
        "breach_duration_hours": "ticket duration",
        "agent_id": "agents"
    }

    metric = metric_labels.get(
        plan.metric,
        plan.metric
    )

    column = column_labels.get(
        plan.column,
        plan.column.replace("_", " ")
    )

    first = rows[0]

    raw_value = first.get("result")

    if raw_value is None:

        return (
            "No available values matched "
            "the requested calculation."
        )

    value = format_result(
        raw_value,
        plan.column,
        plan.metric
    )

    if plan.group_by and plan.limit == 1:

        rank = (
            "lowest"
            if plan.order == "ASC"
            else "highest"
        )

        group_label = ", ".join(
            f"{group.replace('_', ' ')}: "
            f"{first.get(group)}"
            for group in plan.group_by
        )

        if plan.group_by == ["agent_id"]:

            group_label = (
                f"Agent {first.get('agent_id')}"
            )

        answer = (
            f"{group_label} has the {rank} "
            f"{metric} {column}: {value}."
        )

    elif plan.group_by:

        answer = (
            f"The {metric} {column} was calculated "
            f"across {len(rows)} returned groups."
        )

    else:

        answer = (
            f"The {metric} {column} is {value}."
        )

    if plan.filters:

        descriptions = []

        for f in plan.filters:

            label = f.column.replace("_", " ")

            if f.operator == "is_null":

                descriptions.append(
                    f"{label} is missing"
                )

            elif f.operator == "is_not_null":

                descriptions.append(
                    f"{label} is available"
                )

            else:

                descriptions.append(
                    f"{label} {f.operator} {f.value}"
                )

        answer += (
            " Applied filters: "
            + "; ".join(descriptions)
            + "."
        )

    return answer


def build_metadata(
    reference,
    time_mode,
    rows_returned,
    started
):

    return {
        "model": GROQ_MODEL,
        "reference_date": str(reference),
        "time_mode": time_mode,
        "rows_returned": rows_returned,
        "latency_ms": round(
            (perf_counter() - started) * 1000,
            2
        )
    }


# ==================================================
# HEALTH CHECK
# ==================================================

@app.get(
    "/api/v1/health",
    tags=["System"]
)
def health():

    result = execute_query(
        "SELECT 1 AS ok"
    )

    return {
        "status": "healthy",
        "database": bool(
            result.iloc[0]["ok"]
        ),
        "llm_configured": bool(GROQ_API_KEY),
        "model": GROQ_MODEL,
        "version": "1.1.0"
    }


# ==================================================
# EXECUTIVE METRICS
# ==================================================

@app.get(
    "/api/v1/metrics",
    tags=["Analytics"]
)
def metrics():

    df = execute_query("""
        SELECT

            COUNT(*) AS total_tickets,

            COUNT(*) FILTER (
                WHERE status = 'Resolved'
            ) AS resolved,

            COUNT(*) FILTER (
                WHERE status = 'Open'
            ) AS open,

            COUNT(*) FILTER (
                WHERE status = 'Escalated'
            ) AS escalated,

            ROUND(
                AVG(customer_rating), 2
            ) AS avg_rating,

            ROUND(
                AVG(resolution_time_hrs), 2
            ) AS avg_resolution,

            COUNT(*) FILTER (
                WHERE status != 'Resolved'
                AND priority = 'Critical'
            ) AS unresolved_critical

        FROM tickets
    """)

    return serialize(df)[0]


# ==================================================
# ANOMALY DETECTION ENDPOINT
# ==================================================

@app.get(
    "/api/v1/anomalies",
    tags=["Anomalies"]
)
def anomalies():

    records = detect_anomalies(
        get_reference_date()
    )

    return {
        "count": len(records),
        "data": serialize(
            pd.DataFrame(records)
        )
    }


# ==================================================
# DATA QUALITY ENDPOINT
# ==================================================

@app.get(
    "/api/v1/data-quality",
    tags=["Data Quality"]
)
def data_quality():

    df = execute_query("""
        SELECT

            COUNT(*) AS total,

            COUNT(*) FILTER (
                WHERE data_quality_flag
            ) AS inconsistent_records,

            COUNT(*) FILTER (
                WHERE customer_rating IS NULL
            ) AS missing_ratings,

            COUNT(*) FILTER (
                WHERE resolution_time_hrs IS NULL
            ) AS missing_resolution_times

        FROM tickets
    """)

    return serialize(df)[0]


# ==================================================
# AGENT PERFORMANCE ENDPOINT
# ==================================================

@app.get(
    "/api/v1/agents",
    tags=["Analytics"],
    summary="Get agent performance analytics"
)
def agent_performance():

    df = execute_query("""
        SELECT

            agent_id,

            COUNT(*) AS total_tickets,

            COUNT(*) FILTER (
                WHERE status = 'Resolved'
            ) AS resolved_tickets,

            COUNT(*) FILTER (
                WHERE status != 'Resolved'
            ) AS unresolved_tickets,

            COUNT(*) FILTER (
                WHERE priority = 'Critical'
                AND status != 'Resolved'
            ) AS critical_unresolved,

            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE status = 'Resolved'
                ) / COUNT(*),
                2
            ) AS resolution_rate,

            ROUND(
                AVG(customer_rating), 2
            ) AS avg_rating,

            COUNT(customer_rating) AS rated_tickets,

            ROUND(
                AVG(response_time_hrs), 2
            ) AS avg_response_time,

            ROUND(
                AVG(resolution_time_hrs) FILTER (
                    WHERE status = 'Resolved'
                    AND NOT data_quality_flag
                ),
                2
            ) AS avg_resolution_time

        FROM tickets

        GROUP BY agent_id

        ORDER BY total_tickets DESC, agent_id
    """)

    return {
        "count": len(df),
        "data": serialize(df)
    }


# ==================================================
# NATURAL LANGUAGE QUERY ENDPOINT
# ==================================================

@app.post(
    "/api/v1/query",
    tags=["AI Analytics"],
    summary="Query support tickets using natural language",
    description=(
        "Converts natural language into a validated "
        "query plan, applies deterministic calendar "
        "boundaries and executes grounded analytics."
    )
)
def query(request: QueryRequest):

    started = perf_counter()

    try:

        reference = reference_for(
            request.time_mode
        )

        # ----------------------------------------------
        # STEP 1: GENERATE STRUCTURED QUERY PLAN
        # ----------------------------------------------

        plan = generate_query_plan(
            request.question,
            reference
        )

        logger.info(
            "Generated intent: %s",
            plan.intent
        )

        # ----------------------------------------------
        # STEP 2: REJECT UNSUPPORTED REQUESTS
        # ----------------------------------------------

        if plan.intent == "unsupported":

            return {
                "answer": (
                    "This request is outside the "
                    "supported analytical capabilities "
                    "of SupportIQ."
                ),
                "data": [],
                "intent": "unsupported",
                "query_plan": plan.model_dump(),
                "metadata": build_metadata(
                    reference,
                    request.time_mode,
                    0,
                    started
                )
            }

        # ----------------------------------------------
        # STEP 3: APPLY DETERMINISTIC TEMPORAL FILTERS
        # ----------------------------------------------

        plan = apply_temporal_filters(
            plan,
            reference
        )

        # ----------------------------------------------
        # STEP 4: ROUTE ANOMALY QUERIES
        # ----------------------------------------------

        if plan.intent == "anomaly":

            anomaly_result = query_anomalies(
                plan,
                reference
            )

            rows = serialize(
                anomaly_result["data"]
            )

            labels = {
                "OVERDUE_TICKET": "overdue ticket",
                "RESOLUTION_OUTLIER":
                    "resolution time outlier",
                "DATA_QUALITY": "data quality",
                "LOW_CUSTOMER_RATING":
                    "low customer rating"
            }

            label = labels.get(
                plan.anomaly_type,
                "detected"
            )

            total_flags = anomaly_result[
                "total_flags"
            ]

            unique_tickets = anomaly_result[
                "unique_tickets"
            ]

            if total_flags == 0:

                answer = (
                    "No matching anomaly flags "
                    "were found for the requested criteria."
                )

            else:

                answer = (
                    f"Found {total_flags} {label} "
                    f"anomaly flags across "
                    f"{unique_tickets} unique tickets."
                )

            if len(rows) < total_flags:

                answer += (
                    f" Showing {len(rows)} records "
                    "within the configured result limit."
                )

            return {
                "answer": answer,
                "data": rows,
                "intent": "anomaly",
                "query_plan": plan.model_dump(),
                "reference_date": str(reference),
                "total_flags": total_flags,
                "unique_tickets": unique_tickets,
                "metadata": build_metadata(
                    reference,
                    request.time_mode,
                    len(rows),
                    started
                )
            }

        # ----------------------------------------------
        # STEP 5: EXECUTE STANDARD ANALYTICAL QUERIES
        # ----------------------------------------------

        result = run_query(
            plan,
            reference
        )

        rows = serialize(
            result["data"]
        )

        # ----------------------------------------------
        # STEP 6: GENERATE GROUNDED ANSWER
        # ----------------------------------------------

        answer = generate_answer(
            plan,
            rows
        )

        return {
            "answer": answer,
            "data": rows,
            "intent": plan.intent,
            "sql": result["sql"],
            "parameters": result["parameters"],
            "query_plan": plan.model_dump(),
            "metadata": build_metadata(
                reference,
                request.time_mode,
                len(rows),
                started
            )
        }

    # ==================================================
    # ERROR HANDLING
    # ==================================================

    except APIError:

        logger.exception(
            "External LLM provider request failed"
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "The AI provider is temporarily unavailable. "
                "Please retry your request."
            )
        )

    except ValueError:

        logger.exception(
            "Query validation failed"
        )

        raise HTTPException(
            status_code=422,
            detail=(
                "Unable to interpret or validate "
                "the analytical query."
            )
        )

    except Exception:

        logger.exception(
            "Unexpected query processing error"
        )

        raise HTTPException(
            status_code=500,
            detail="Query processing failed."
        )
