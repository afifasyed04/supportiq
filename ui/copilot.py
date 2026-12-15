import json
import requests
import pandas as pd
import plotly.express as px
import streamlit as st


SUGGESTED_QUESTIONS = [
    (
        "Agent Performance",
        "Which agent has the lowest average customer rating?"
    ),
    (
        "Operational Risks",
        "How many critical tickets are unresolved?"
    ),
    (
        "Customer Experience",
        "What is the average customer rating for Technical tickets?"
    ),
    (
        "Ticket Analytics",
        "Show the number of tickets by category."
    )
]


COLUMN_LABELS = {
    "agent_id": "Agent",
    "ticket_id": "Ticket ID",
    "customer_rating": "Customer Rating",
    "category": "Category",
    "priority": "Priority",
    "status": "Status",
    "resolution_time_hrs": "Resolution Time (hrs)",
    "response_time_hrs": "Response Time (hrs)",
    "result": "Result"
}


def render_chart(df, plan):

    if plan.get("intent") != "aggregate":
        return

    if len(df) < 2 or len(df) > 30:
        return

    groups = plan.get("group_by", [])

    if len(groups) != 1:
        return

    group = groups[0]

    if group not in df.columns or "result" not in df.columns:
        return

    if not pd.api.types.is_numeric_dtype(df["result"]):
        return

    if df["result"].dropna().empty:
        return

    metric = plan.get("metric", "count")
    column = plan.get("column", "ticket_id")

    metric_labels = {
        "avg": "Average",
        "count": "Count",
        "sum": "Total",
        "min": "Minimum",
        "max": "Maximum"
    }

    result_label = (
        f"{metric_labels.get(metric, metric)} "
        f"{COLUMN_LABELS.get(column, column)}"
    )

    chart_df = df.sort_values(
        "result",
        ascending=True
    )

    fig = px.bar(
        chart_df,
        x="result",
        y=group,
        orientation="h",
        text_auto=".3g",
        color="result",
        color_continuous_scale=[
            "#134E4A",
            "#14B8A6",
            "#5EEAD4"
        ],
        labels={
            group: COLUMN_LABELS.get(group, group),
            "result": result_label
        }
    )

    fig.update_layout(
        height=max(300, len(chart_df) * 35),
        margin=dict(l=10, r=40, t=15, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False,
        yaxis_title=None
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


def render_response(result, message_id):

    st.markdown(result.get("answer", "No answer returned."))

    metadata = result.get("metadata") or {}
    plan = result.get("query_plan") or {}

    records = result.get("data") or []

    if records:

        df = pd.DataFrame(records)

        # Single-result metric cards

        if (
            len(df) == 1
            and plan.get("intent") == "aggregate"
        ):

            columns = st.columns(len(df.columns))

            for index, column in enumerate(df.columns):

                value = df.iloc[0][column]

                if pd.isna(value):
                    value = "N/A"

                elif isinstance(value, float):
                    value = f"{value:,.2f}"

                label = COLUMN_LABELS.get(
                    column,
                    column.replace("_", " ").title()
                )

                columns[index].metric(label, value)

        else:

            st.dataframe(
                df.rename(columns=COLUMN_LABELS),
                width="stretch",
                hide_index=True,
                height=min(420, 80 + len(df) * 35)
            )

            render_chart(df, plan)

        st.download_button(
            "Download Results",
            data=df.to_csv(index=False),
            file_name=f"supportiq_query_{message_id}.csv",
            mime="text/csv",
            key=f"download_{message_id}"
        )

    # RESPONSE METADATA

    latency = metadata.get("latency_ms")
    model = metadata.get("model")

    details = []

    if plan.get("intent") in ["aggregate", "list"]:
        details.append("Database-grounded result")

    if latency is not None:
        details.append(f"{latency / 1000:.2f}s execution")

    if model:
        details.append(model)

    if details:
        st.caption("  |  ".join(details))

    # QUERY TRANSPARENCY

    with st.expander("Inspect Query Execution"):

        st.caption(
            "Understand how the AI interpreted your "
            "question and retrieved the answer."
        )

        sql_tab, plan_tab, meta_tab = st.tabs([
            "Generated SQL",
            "Query Plan",
            "Execution Details"
        ])

        with sql_tab:

            sql = result.get("sql")

            if sql:

                st.code(sql.strip(), language="sql")

                st.markdown("**Bound Parameters**")

                st.json(
                    result.get("parameters", [])
                )

            else:

                st.info(
                    "This response did not require SQL execution."
                )

        with plan_tab:

            if plan:
                st.json(plan)
            else:
                st.info("No analytical query plan returned.")

        with meta_tab:

            if metadata:
                st.json(metadata)
            else:
                st.info("No execution metadata available.")

        st.markdown("""
        **Execution pipeline**

        Natural language → LLM query plan →
        Schema validation → Deterministic execution →
        Grounded response
        """)


def execute_question(api_url, question, time_mode):

    try:

        response = requests.post(
            f"{api_url}/api/v1/query",
            json={
                "question": question,
                "time_mode": time_mode
            },
            timeout=90
        )

        if not response.ok:

            try:
                detail = response.json().get("detail")
            except ValueError:
                detail = None

            return {
                "answer": (
                    f"Unable to complete the query: "
                    f"{detail or response.status_code}"
                ),
                "data": [],
                "error": True
            }

        return response.json()

    except requests.Timeout:

        return {
            "answer": (
                "The AI service took too long to respond. "
                "Please retry your question."
            ),
            "data": [],
            "error": True
        }

    except requests.RequestException:

        return {
            "answer": (
                "Unable to connect to the SupportIQ API. "
                "Verify that the backend is running."
            ),
            "data": [],
            "error": True
        }


def render_copilot(api_url):

    # INITIALIZE CHAT HISTORY

    if "copilot_messages" not in st.session_state:
        st.session_state.copilot_messages = []

    # PAGE HEADER

    left, right = st.columns([4, 1])

    with left:

        st.title("SupportIQ Copilot")

        st.caption(
            "Ask natural language questions and discover "
            "explainable insights from your support data."
        )

    with right:

        st.write("")

        if st.button(
            "Clear Chat",
            width="stretch"
        ):

            st.session_state.copilot_messages = []
            st.rerun()

    # SYSTEM INFORMATION

    try:

        health_response = requests.get(
            f"{api_url}/api/v1/health",
            timeout=5
        )

        health_response.raise_for_status()
        health = health_response.json()

    except (requests.RequestException, ValueError):

        health = {}

    with st.container(border=True):

        c1, c2, c3 = st.columns(3)

        with c1:

            st.caption("Intelligence Engine")

            model = health.get("model", "Unavailable")

            st.markdown(f"**{model}**")

        with c2:

            st.caption("Data Source")

            st.markdown("**Customer Support Tickets**")

        with c3:

            st.caption("AI Configuration")

            if (
                health.get("status") == "healthy"
                and health.get("llm_configured")
            ):

                st.success("Configured")

            else:

                st.warning("Check Configuration")

    # ANALYSIS MODE

    time_mode = st.selectbox(
        "Analysis Reference",
        ["dataset", "current"],
        format_func=lambda mode: (
            "Historical Dataset"
            if mode == "dataset"
            else "Current Calendar Time"
        ),
        help=(
            "Historical mode uses the latest dataset "
            "creation timestamp for relative time queries."
        )
    )

    if time_mode == "dataset":

        st.caption(
            "Historical reference mode is active. "
            "The dataset reference is not a verified snapshot."
        )

    st.divider()

    # SUGGESTED QUESTIONS

    selected_question = None

    if not st.session_state.copilot_messages:

        st.subheader("Explore Your Support Data")

        st.caption(
            "Choose a suggested question or ask your own."
        )

        columns = st.columns(2)

        for index, (title, question) in enumerate(
            SUGGESTED_QUESTIONS
        ):

            with columns[index % 2]:

                with st.container(border=True):

                    st.markdown(f"**{title}**")

                    st.write(question)

                    if st.button(
                        "Analyze",
                        key=f"suggestion_{index}",
                        width="stretch"
                    ):

                        selected_question = question

    # RENDER EXISTING CONVERSATION

    for index, message in enumerate(
        st.session_state.copilot_messages
    ):

        with st.chat_message(message["role"]):

            if message["role"] == "user":

                st.write(message["content"])

            else:

                render_response(
                    message["content"],
                    index
                )

    # CHAT INPUT

    user_question = st.chat_input(
        "Ask anything about your support tickets..."
    )

    question = user_question or selected_question

    # EXECUTE NEW QUERY

    if question:

        st.session_state.copilot_messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Understanding your question and analyzing data..."
            ):

                result = execute_question(
                    api_url,
                    question,
                    time_mode
                )

            st.session_state.copilot_messages.append({
                "role": "assistant",
                "content": result
            })

            render_response(
                result,
                len(st.session_state.copilot_messages) - 1
            )

        st.rerun()