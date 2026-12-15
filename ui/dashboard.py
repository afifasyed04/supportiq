import os
import requests
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from styles import apply_styles
from copilot import render_copilot
from agents import render_agents
from data_quality import render_data_quality
from about import render_about
load_dotenv()

API = os.getenv(
    "API_URL",
    "http://localhost:8000"
)

st.set_page_config(
    page_title="SupportIQ",
    page_icon="📊",
    layout="wide"
)
apply_styles()

def get_data(endpoint):

    try:

        response = requests.get(
            f"{API}/api/v1/{endpoint}",
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException:

        st.error("Cannot connect to SupportIQ API.")
        st.stop()


st.sidebar.title("SupportIQ")

st.sidebar.caption(
    "AI Support Intelligence Platform"
)

page = st.sidebar.radio(
    "Workspace",
    [
        "Overview",
        "AI Copilot",
        "Anomaly Center",
        "Agent Performance",
        "Data Quality",
        "About"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("**System Status**")

try:

    health_response = requests.get(
        f"{API}/api/v1/health",
        timeout=5
    )

    health_response.raise_for_status()

    health = health_response.json()

    if health.get("status") == "healthy":

        st.sidebar.success("Backend operational")

        if health.get("llm_configured"):
            st.sidebar.caption("LLM credentials configured")
        else:
            st.sidebar.warning("LLM key not configured")

    else:
        st.sidebar.warning("Backend status unknown")

except (requests.RequestException, ValueError):

    st.sidebar.error("Backend unavailable")

st.sidebar.divider()

st.sidebar.caption("SupportIQ v1.0.0")
st.sidebar.caption("DOTMappers AI Intern Assessment")


if page == "Overview":

    st.title("Operations Overview")

    st.caption(
        "Customer support performance, operational risks "
        "and actionable business intelligence."
    )

    metrics = get_data("metrics")
    anomaly_response = get_data("anomalies")

    anomaly_df = pd.DataFrame(
        anomaly_response["data"]
    )

    total = metrics["total_tickets"]
    resolved = metrics["resolved"]
    opened = metrics["open"]
    escalated = metrics["escalated"]

    unresolved = opened + escalated

    resolution_rate = (
        resolved / total if total else 0
    )

    affected = (
        anomaly_df["ticket_id"].nunique()
        if not anomaly_df.empty else 0
    )

    affected_rate = (
        affected / total if total else 0
    )

    # HISTORICAL DATA NOTICE

    st.caption(
        "Historical dataset: January - March 2024 | "
        "Anomaly reference: March 30, 2024, 18:06"
    )

    # KPI CARDS

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Tickets",
        f"{total:,}",
        help="Total records in the support dataset"
    )

    c2.metric(
        "Resolution Rate",
        f"{resolution_rate:.1%}",
        help="Resolved tickets divided by total tickets"
    )

    c3.metric(
        "Unresolved Tickets",
        unresolved,
        help="Open and escalated tickets"
    )

    c4, c5, c6 = st.columns(3)

    c4.metric(
        "Average Resolution",
        f"{metrics['avg_resolution']:.2f} hrs"
        if metrics["avg_resolution"] is not None
        else "N/A"
    )

    c5.metric(
        "Customer Satisfaction",
        f"{metrics['avg_rating']:.2f} / 5"
        if metrics["avg_rating"] is not None
        else "N/A"
    )

    c6.metric(
        "Critical Backlog",
        metrics["unresolved_critical"],
        help="Unresolved critical-priority tickets"
    )

    st.divider()

    # MAIN ANALYTICS CHARTS

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader("Ticket Status Distribution")

            st.caption(
                "Current ticket status within the dataset"
            )

            status_df = pd.DataFrame({
                "Status": [
                    "Resolved",
                    "Open",
                    "Escalated"
                ],
                "Tickets": [
                    resolved,
                    opened,
                    escalated
                ]
            })

            fig = px.pie(
                status_df,
                names="Status",
                values="Tickets",
                color="Status",
                hole=0.72,
                color_discrete_map={
                    "Resolved": "#34D399",
                    "Open": "#F59E0B",
                    "Escalated": "#FB7185"
                }
            )

            fig.update_layout(
                height=340,
                margin=dict(
                    l=10, r=10, t=15, b=10
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(
                    orientation="h",
                    y=-0.1
                )
            )

            fig.add_annotation(
                text=f"<b>{total}</b><br>Tickets",
                x=0.5,
                y=0.5,
                font_size=22,
                showarrow=False
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

    with right:

        with st.container(border=True):

            st.subheader("Operational Risk Overview")

            st.caption(
                "Distribution of detected anomaly flags"
            )

            if not anomaly_df.empty:

                labels = {
                    "OVERDUE_TICKET": "Overdue Tickets",
                    "LOW_CUSTOMER_RATING":
                        "Low Customer Ratings",
                    "DATA_QUALITY": "Data Quality",
                    "RESOLUTION_OUTLIER":
                        "Resolution Outliers"
                }

                risk_df = (
                    anomaly_df.groupby("anomaly_type")
                    .size()
                    .reset_index(name="Count")
                )

                risk_df["Anomaly"] = (
                    risk_df["anomaly_type"].map(labels)
                )

                risk_df = risk_df.sort_values("Count")

                fig = px.bar(
                    risk_df,
                    x="Count",
                    y="Anomaly",
                    orientation="h",
                    color="Anomaly",
                    text="Count",
                    color_discrete_map={
                        "Overdue Tickets": "#FB7185",
                        "Low Customer Ratings": "#F59E0B",
                        "Data Quality": "#60A5FA",
                        "Resolution Outliers": "#A78BFA"
                    }
                )

                fig.update_layout(
                    height=340,
                    showlegend=False,
                    xaxis_title=None,
                    yaxis_title=None,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(
                        l=10, r=35, t=15, b=10
                    )
                )

                fig.update_traces(
                    textposition="outside",
                    cliponaxis=False
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:
                st.success("No anomaly flags detected.")

    # ADDITIONAL BUSINESS METRICS

    st.divider()

    st.subheader("Operational Health")

    h1, h2, h3 = st.columns(3)

    h1.metric(
        "Total Anomaly Flags",
        len(anomaly_df)
    )

    h2.metric(
        "Affected Tickets",
        affected
    )

    h3.metric(
        "Affected Ticket Rate",
        f"{affected_rate:.1%}"
    )

    st.caption(
        "Tickets may trigger multiple anomaly rules."
    )

    # RESOLUTION PROGRESS

    with st.container(border=True):

        st.subheader("Resolution Progress")

        st.progress(
            resolution_rate,
            text=f"{resolved} of {total} tickets resolved"
        )

        st.caption(
            f"{unresolved} tickets remain unresolved."
        )

    # EXECUTIVE INSIGHTS

    st.divider()

    st.subheader("Executive Insights")

    overdue_count = 0
    critical_count = 0

    if not anomaly_df.empty:

        overdue_count = int(
            anomaly_df["anomaly_type"]
            .eq("OVERDUE_TICKET")
            .sum()
        )

        critical_count = int(
            anomaly_df["severity"]
            .eq("Critical")
            .sum()
        )

    i1, i2 = st.columns(2)

    with i1:

        with st.container(border=True):

            st.markdown("#### Priority Attention")

            if critical_count:

                st.error(
                    f"{critical_count} critical anomaly "
                    "flags require priority review."
                )

            else:
                st.success("No critical anomaly flags.")

            st.write(
                f"{overdue_count} overdue ticket flags "
                "were identified under the configured rules."
            )

            st.caption(
                "Recommended action: Review the "
                "Anomaly Center and prioritize overdue tickets."
            )

    with i2:

        with st.container(border=True):

            st.markdown("#### Operational Performance")

            st.info(
                f"{resolution_rate:.1%} of all tickets "
                "have been resolved."
            )

            st.write(
                f"{affected_rate:.1%} of tickets have "
                "at least one detected anomaly."
            )

            st.caption(
                "Recommended action: Investigate recurring "
                "support issues and resolution delays."
            )

    # DATA TRANSPARENCY

    with st.expander("About these insights"):

        st.markdown("""
        - All metrics are calculated from the actual dataset.
        - No KPI values are generated by the LLM.
        - Missing ratings are excluded from rating averages.
        - Anomaly flags may overlap across tickets.
        - Historical dates use the configured dataset reference.
        - Operational thresholds are demonstration policies.
        """)

elif page == "AI Copilot":

    render_copilot(API)


elif page == "Anomaly Center":

    st.title("Anomaly Intelligence Center")

    st.caption(
        "Identify operational risks, investigate unusual "
        "ticket behavior and prioritize corrective actions."
    )

    result = get_data("anomalies")
    metrics = get_data("metrics")

    df = pd.DataFrame(result["data"])

    if df.empty:
        st.success("No anomalies detected.")

    else:

        total_tickets = metrics["total_tickets"]
        affected = df["ticket_id"].nunique()
        critical = df["severity"].eq("Critical").sum()

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Anomaly Flags", len(df))
        c2.metric("Affected Tickets", affected)
        c3.metric("Critical Alerts", int(critical))
        c4.metric(
            "Affected Ticket Rate",
            f"{affected / total_tickets:.1%}"
            if total_tickets else "N/A"
        )

        labels = {
            "OVERDUE_TICKET": "Overdue Tickets",
            "LOW_CUSTOMER_RATING": "Low Customer Ratings",
            "DATA_QUALITY": "Data Quality Issues",
            "RESOLUTION_OUTLIER": "Resolution Outliers"
        }

        actions = {
            "OVERDUE_TICKET": "Escalate for immediate review",
            "LOW_CUSTOMER_RATING": "Review customer feedback",
            "DATA_QUALITY": "Validate source record",
            "RESOLUTION_OUTLIER": "Investigate resolution delay"
        }

        colors = {
            "Overdue Tickets": "#FB7185",
            "Low Customer Ratings": "#F59E0B",
            "Data Quality Issues": "#60A5FA",
            "Resolution Outliers": "#A78BFA"
        }

        df["Anomaly"] = df["anomaly_type"].map(labels)
        df["Recommended Action"] = df["anomaly_type"].map(actions)

        st.divider()

        # FILTERS

        st.subheader("Filter Anomalies")

        f1, f2, f3 = st.columns(3)

        severity = f1.multiselect(
            "Severity",
            ["Critical", "High", "Medium"],
            default=["Critical", "High", "Medium"]
        )

        anomaly_type = f2.multiselect(
            "Anomaly Type",
            sorted(df["Anomaly"].unique()),
            default=sorted(df["Anomaly"].unique())
        )

        category = f3.multiselect(
            "Category",
            sorted(df["category"].unique()),
            default=sorted(df["category"].unique())
        )

        filtered = df[
            df["severity"].isin(severity)
            & df["Anomaly"].isin(anomaly_type)
            & df["category"].isin(category)
        ].copy()

        # CHARTS

        left, right = st.columns([1.5, 1])

        with left:

            with st.container(border=True):

                st.subheader("Operational Risk Breakdown")

                breakdown = (
                    filtered.groupby("Anomaly")
                    .size()
                    .reset_index(name="Count")
                    .sort_values("Count")
                )

                fig = px.bar(
                    breakdown,
                    x="Count",
                    y="Anomaly",
                    orientation="h",
                    color="Anomaly",
                    color_discrete_map=colors,
                    text="Count"
                )

                fig.update_layout(
                    showlegend=False,
                    height=330,
                    margin=dict(l=10, r=30, t=10, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    xaxis_title=None,
                    yaxis_title=None
                )

                fig.update_traces(
                    textposition="outside",
                    cliponaxis=False
                )

                st.plotly_chart(fig, width="stretch")

        with right:

            with st.container(border=True):

                st.subheader("Severity Distribution")

                severity_data = (
                    filtered.groupby("severity")
                    .size()
                    .reset_index(name="Count")
                )

                fig = px.pie(
                    severity_data,
                    names="severity",
                    values="Count",
                    hole=0.70,
                    color="severity",
                    color_discrete_map={
                        "Critical": "#FB7185",
                        "High": "#F59E0B",
                        "Medium": "#60A5FA"
                    }
                )

                fig.update_layout(
                    height=330,
                    margin=dict(l=10, r=10, t=10, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                    legend=dict(
                        orientation="h",
                        y=-0.1
                    )
                )

                fig.add_annotation(
                    text=f"<b>{len(filtered)}</b>",
                    x=0.5,
                    y=0.5,
                    font_size=26,
                    showarrow=False
                )

                st.plotly_chart(fig, width="stretch")

        # PRIORITIZED ACTION QUEUE

        st.divider()

        st.subheader("Priority Action Queue")

        st.caption(
            "Anomalies ranked by severity with "
            "recommended corrective actions."
        )

        severity_order = {
            "Critical": 0,
            "High": 1,
            "Medium": 2
        }

        filtered["severity_rank"] = (
            filtered["severity"].map(severity_order)
        )

        filtered = filtered.sort_values(
            ["severity_rank", "ticket_id"]
        )

        display_columns = [
            "ticket_id",
            "severity",
            "Anomaly",
            "category",
            "agent_id",
            "observed_value",
            "threshold",
            "reason",
            "Recommended Action"
        ]

        display_df = filtered[display_columns].rename(
            columns={
                "ticket_id": "Ticket ID",
                "severity": "Severity",
                "category": "Category",
                "agent_id": "Agent",
                "observed_value": "Observed",
                "threshold": "Threshold",
                "reason": "Explanation"
            }
        )

        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True,
            height=420,
            column_config={
                "Observed": st.column_config.NumberColumn(
                    format="%.2f"
                ),
                "Threshold": st.column_config.NumberColumn(
                    format="%.2f"
                )
            }
        )

        st.caption(
            f"Showing {len(filtered)} anomaly flags "
            f"across {filtered['ticket_id'].nunique()} "
            "unique tickets. KPI cards show the full dataset."
        )

        st.download_button(
            label="Download Anomaly Report",
            data=display_df.to_csv(index=False),
            file_name="supportiq_anomaly_report.csv",
            mime="text/csv",
            type="primary"
        )

        with st.expander("Detection Methodology"):

            st.markdown("""
            **Business Rules**

            - Critical unresolved tickets older than 12 hours.
            - High-priority unresolved tickets older than 24 hours.
            - Customer ratings of 2 or below.

            **Statistical Detection**

            - Interquartile Range (IQR) method.
            - Upper bound = Q3 + 1.5 × IQR.
            - Excludes records with detected data-quality issues.

            **Data Quality**

            - Inconsistent response and resolution durations.
            - Invalid durations or ratings.

            Thresholds are demonstration policies.
            A ticket may trigger multiple anomaly rules.
            """)

elif page == "Agent Performance":

    render_agents(API)


elif page == "Data Quality":

    render_data_quality(API)


elif page == "About":

    render_about()