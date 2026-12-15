import requests
import pandas as pd
import plotly.express as px
import streamlit as st


def render_data_quality(api_url):

    st.title("Data Quality Observatory")

    st.caption(
        "Monitor dataset completeness, consistency "
        "and validation results."
    )

    try:

        quality_response = requests.get(
            f"{api_url}/api/v1/data-quality",
            timeout=30
        )

        quality_response.raise_for_status()

        anomaly_response = requests.get(
            f"{api_url}/api/v1/anomalies",
            timeout=30
        )

        anomaly_response.raise_for_status()

        report = quality_response.json()

        anomalies = pd.DataFrame(
            anomaly_response.json()["data"]
        )

    except (requests.RequestException, ValueError, KeyError):

        st.error("Unable to retrieve data quality metrics.")
        return

    total = report["total"]
    flagged = report["inconsistent_records"]
    unflagged = total - flagged

    pass_rate = (
        unflagged / total
        if total else 0
    )

    # QUALITY KPIs

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Records", total)
    c2.metric("Unflagged Records", unflagged)
    c3.metric("Flagged Records", flagged)
    c4.metric("Validation Pass Rate", f"{pass_rate:.1%}")

    st.caption(
        "Pass rate measures records without detected "
        "quality flags. It does not guarantee complete accuracy."
    )

    st.divider()

    # QUALITY VISUALIZATION

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader("Record Validation")

            validation_df = pd.DataFrame({
                "Status": [
                    "Unflagged",
                    "Flagged"
                ],
                "Records": [
                    unflagged,
                    flagged
                ]
            })

            fig = px.pie(
                validation_df,
                names="Status",
                values="Records",
                hole=0.75,
                color="Status",
                color_discrete_map={
                    "Unflagged": "#34D399",
                    "Flagged": "#F59E0B"
                }
            )

            fig.update_layout(
                height=320,
                margin=dict(l=10, r=10, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                legend=dict(orientation="h", y=-0.1)
            )

            fig.add_annotation(
                text=f"<b>{pass_rate:.1%}</b>",
                x=0.5,
                y=0.5,
                showarrow=False,
                font_size=26
            )

            st.plotly_chart(fig, width="stretch")

    with right:

        with st.container(border=True):

            st.subheader("Field Completeness")

            fields = {
                "Customer Rating":
                    report["missing_ratings"],
                "Resolution Duration":
                    report["missing_resolution_times"]
            }

            for label, missing in fields.items():

                available = total - missing

                completeness = (
                    available / total if total else 0
                )

                st.markdown(f"**{label}**")

                st.progress(
                    completeness,
                    text=f"{completeness:.1%} populated"
                )

                st.caption(
                    f"{available} available | {missing} missing"
                )

            st.info(
                "Missing ratings and resolution durations "
                "can be expected for unresolved tickets."
            )

    # DATA VALIDATION RULES

    st.divider()

    st.subheader("Validation Framework")

    checks = pd.DataFrame([
        {
            "Validation Rule": "Required columns",
            "Stage": "Ingestion",
            "Behavior": "Reject invalid schema"
        },
        {
            "Validation Rule": "Unique ticket identifiers",
            "Stage": "Ingestion",
            "Behavior": "Reject duplicate IDs"
        },
        {
            "Validation Rule": "Valid category and status",
            "Stage": "Ingestion",
            "Behavior": "Reject unsupported values"
        },
        {
            "Validation Rule": "Valid creation timestamps",
            "Stage": "Ingestion",
            "Behavior": "Reject invalid timestamps"
        },
        {
            "Validation Rule": "Duration consistency",
            "Stage": "Quality monitoring",
            "Behavior": "Flag inconsistent records"
        },
        {
            "Validation Rule": "Rating range (1–5)",
            "Stage": "Quality monitoring",
            "Behavior": "Flag invalid ratings"
        },
        {
            "Validation Rule": "Missing resolution duration",
            "Stage": "Quality monitoring",
            "Behavior": "Flag if ticket is resolved"
        }
    ])

    st.dataframe(
        checks,
        hide_index=True,
        width="stretch"
    )

    # FLAGGED RECORDS

    st.divider()

    st.subheader("Records Requiring Investigation")

    if (
        not anomalies.empty
        and "anomaly_type" in anomalies.columns
    ):

        issues = anomalies[
            anomalies["anomaly_type"].eq("DATA_QUALITY")
        ].copy()

    else:

        issues = pd.DataFrame()

    if issues.empty:

        st.success("No data-quality anomalies reported.")

    else:

        issues["Recommended Action"] = (
            "Review and validate original ticket record"
        )

        columns = [
            "ticket_id",
            "agent_id",
            "status",
            "response_time_hrs",
            "resolution_time_hrs",
            "customer_rating",
            "reason",
            "Recommended Action"
        ]

        display_df = issues[columns].rename(columns={
            "ticket_id": "Ticket ID",
            "agent_id": "Agent",
            "status": "Status",
            "response_time_hrs": "Response Time (hrs)",
            "resolution_time_hrs": "Resolution Time (hrs)",
            "customer_rating": "Customer Rating",
            "reason": "Quality Issue"
        })

        st.warning(
            f"{issues['ticket_id'].nunique()} records "
            "require data-quality review."
        )

        st.dataframe(
            display_df,
            hide_index=True,
            width="stretch",
            height=420
        )

        st.download_button(
            "Download Data Quality Report",
            data=display_df.to_csv(index=False),
            file_name="supportiq_data_quality.csv",
            mime="text/csv",
            type="primary"
        )

    # DATA GOVERNANCE

    with st.expander("Data Governance and Assumptions"):

        st.markdown("""
        ### Data Handling Principles

        - Original source records are preserved.
        - Missing values are not silently replaced with zero.
        - Derived resolution timestamps are calculated
          from creation timestamps and resolution durations.
        - Inconsistent records are explicitly flagged.
        - Flagged records are excluded from the
          statistical resolution-outlier baseline.
        - The historical reference timestamp is derived
          from the latest ticket creation date.
        - The validation pass rate reflects only the
          implemented validation rules.

        ### Limitations

        The dataset does not contain verified event history,
        confirmed SLA policies or a reliable snapshot timestamp.
        Historical operational metrics should therefore be
        interpreted as demonstration analytics.
        """)