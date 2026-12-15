from app.core.database import execute_query
from app.schemas import QueryPlan

NUMERIC_COLUMNS = {
    "customer_rating",
    "response_time_hrs",
    "resolution_time_hrs",
    "age_hours",
    "breach_duration_hours"
}


def compile_filters(filters):

    conditions = []
    params = []

    for f in filters:

        if f.operator == "in":

            if not isinstance(f.value, list) or not f.value:
                raise ValueError("IN requires a non-empty list")

            placeholders = ",".join(
                ["?"] * len(f.value)
            )

            conditions.append(
                f"{f.column} IN ({placeholders})"
            )

            params.extend(f.value)

        elif f.operator == "is_null":
            conditions.append(f"{f.column} IS NULL")

        elif f.operator == "is_not_null":
            conditions.append(f"{f.column} IS NOT NULL")

        else:

            if f.value is None or isinstance(f.value, list):
                raise ValueError("Invalid filter value")

            conditions.append(
                f"{f.column} {f.operator} ?"
            )

            params.append(f.value)

    return conditions, params


def compile_query(plan: QueryPlan, reference_date):

    if plan.intent not in ["aggregate", "list"]:
        raise ValueError("Unsupported query intent")

    base = """
        WITH ticket_data AS (
            SELECT *,
                CASE WHEN is_unresolved THEN
                    EPOCH(
                        CAST(? AS TIMESTAMP) - created_at
                    ) / 3600.0
                END AS age_hours,

                CASE WHEN is_unresolved THEN
                    EPOCH(
                        CAST(? AS TIMESTAMP) - created_at
                    ) / 3600.0
                ELSE resolution_time_hrs
                END AS breach_duration_hours

            FROM tickets
        )
    """

    params = [str(reference_date), str(reference_date)]

    conditions, filter_params = compile_filters(
        plan.filters
    )

    params.extend(filter_params)

    where = ""

    if conditions:
        where = " WHERE " + " AND ".join(conditions)

    if plan.intent == "list":

        sql = (
            "SELECT * FROM ticket_data"
            + where
            + " ORDER BY ticket_id"
            + f" LIMIT {plan.limit}"
        )

        return base + sql, params

    if (
        plan.metric != "count"
        and plan.column not in NUMERIC_COLUMNS
    ):
        raise ValueError(
            "Aggregation requires a numeric column"
        )

    expression = (
        "COUNT(*)"
        if plan.metric == "count"
        and plan.column == "ticket_id"
        else f"{plan.metric.upper()}({plan.column})"
    )

    groups = list(dict.fromkeys(plan.group_by))

    group_columns = ", ".join(groups)

    select_groups = (
        group_columns + ", "
        if groups else ""
    )

    sql = (
        f"SELECT {select_groups}"
        f"{expression} AS result "
        "FROM ticket_data"
        + where
    )

    if groups:
        sql += (
            f" GROUP BY {group_columns}"
            f" HAVING {expression} IS NOT NULL"
            f" ORDER BY result {plan.order}, "
            f"{group_columns}"
        )

    sql += f" LIMIT {plan.limit}"

    return base + sql, params


def run_query(plan, reference_date):

    sql, params = compile_query(
        plan,
        reference_date
    )

    data = execute_query(sql, params)

    return {
        "sql": sql,
        "parameters": params,
        "data": data,
        "rows_returned": len(data)
    }