import requests
import pandas as pd
import plotly.express as px
import streamlit as st


def render_agents(api_url):

    st.title("Agent Performance Intelligence")

    st.caption(
        "Analyze agent workload, resolution efficiency "
        "and customer experience."
    )

    try:

        response = requests.get(
            f"{api_url}/api/v1/agents",
            timeout=30
        )

        response.raise_for_status()

        df = pd.DataFrame(
            response.json()["data"]
        )

    except (requests.RequestException, ValueError, KeyError):

        st.error("Unable to retrieve agent performance data.")
        return

    if df.empty:

        st.info("No agent records available.")
        return

    # OVERALL KPIs

    total = int(df["total_tickets"].sum())
    resolved = int(df["resolved_tickets"].sum())

    weighted_rating = (
        (
            df["avg_rating"].fillna(0)
            * df["rated_tickets"]
        ).sum()
        / df["rated_tickets"].sum()
        if df["rated_tickets"].sum() else None
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Support Agents", df["agent_id"].nunique())
    c2.metric("Tickets Assigned", total)

    c3.metric(
        "Resolution Rate",
        f"{resolved / total:.1%}" if total else "N/A"
    )

    c4.metric(
        "Customer Satisfaction",
        f"{weighted_rating:.2f} / 5"
        if weighted_rating is not None else "N/A"
    )

    st.caption(
        "Overall satisfaction is estimated from rounded "
        "agent averages, weighted by rating sample size."
    )

    st.divider()

    # AGENT FILTER

    agents = st.multiselect(
        "Select Agents",
        options=sorted(df["agent_id"].unique()),
        default=sorted(df["agent_id"].unique())
    )

    filtered = df[
        df["agent_id"].isin(agents)
    ].copy()

    if filtered.empty:

        st.warning("Select at least one agent.")
        return

    # WORKLOAD DISTRIBUTION

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader("Agent Workload")

            workload = filtered.sort_values(
                "total_tickets"
            )

            fig = px.bar(
                workload,
                x=[
                    "resolved_tickets",
                    "unresolved_tickets"
                ],
                y="agent_id",
                orientation="h",
                labels={
                    "value": "Tickets",
                    "agent_id": "Agent",
                    "variable": "Status"
                },
                color_discrete_sequence=[
                    "#34D399",
                    "#FB7185"
                ],
                barmode="stack"
            )

            fig.for_each_trace(
                lambda trace: trace.update(
                    name={
                        "resolved_tickets": "Resolved",
                        "unresolved_tickets": "Unresolved"
                    }.get(trace.name, trace.name)
                )
            )

            fig.update_layout(
                height=420,
                yaxis_title=None,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(orientation="h", y=-0.15)
            )

            st.plotly_chart(fig, width="stretch")

    with right:

        with st.container(border=True):

            st.subheader("Customer Satisfaction")

            ratings = (
                filtered.dropna(subset=["avg_rating"])
                .sort_values("avg_rating")
            )

            fig = px.bar(
                ratings,
                x="avg_rating",
                y="agent_id",
                orientation="h",
                text_auto=".2f",
                color="avg_rating",
                color_continuous_scale=[
                    "#F59E0B",
                    "#14B8A6",
                    "#34D399"
                ],
                range_color=[1, 5],
                hover_data=["rated_tickets"],
                labels={
                    "avg_rating": "Average Rating",
                    "agent_id": "Agent"
                }
            )

            fig.update_layout(
                height=420,
                coloraxis_showscale=False,
                yaxis_title=None,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=25, t=10, b=10)
            )

            fig.update_xaxes(range=[0, 5.5])

            fig.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            st.plotly_chart(fig, width="stretch")

    # PERFORMANCE MATRIX

    st.subheader("Agent Performance Matrix")

    st.caption(
        "Compare resolution effectiveness and "
        "customer satisfaction. Bubble size represents workload."
    )

    scatter_df = filtered.dropna(
        subset=["avg_rating", "resolution_rate"]
    )

    if not scatter_df.empty:

        fig = px.scatter(
            scatter_df,
            x="resolution_rate",
            y="avg_rating",
            size="total_tickets",
            color="agent_id",
            hover_name="agent_id",
            hover_data=[
                "rated_tickets",
                "avg_resolution_time",
                "critical_unresolved"
            ],
            labels={
                "resolution_rate": "Resolution Rate (%)",
                "avg_rating": "Customer Rating",
                "total_tickets": "Assigned Tickets"
            },
            size_max=30
        )

        fig.add_vline(
            x=resolved / total * 100 if total else 0,
            line_dash="dash",
            line_color="#64748B"
        )

        if weighted_rating is not None:

            fig.add_hline(
                y=weighted_rating,
                line_dash="dash",
                line_color="#64748B"
            )

        fig.update_layout(
            height=420,
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, width="stretch")

    # COACHING OPPORTUNITIES

    st.divider()

    st.subheader("Coaching Opportunities")

    # Avoid drawing conclusions from tiny rating samples.

    eligible = filtered[
        (filtered["rated_tickets"] >= 5)
        & filtered["avg_rating"].notna()
    ]

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.markdown("#### Highest Customer Rating")

            if not eligible.empty:

                best = eligible.sort_values(
                    ["avg_rating", "agent_id"],
                    ascending=[False, True]
                ).iloc[0]

                st.metric(
                    best["agent_id"],
                    f"{best['avg_rating']:.2f} / 5"
                )

                st.caption(
                    f"Based on {best['rated_tickets']} ratings."
                )

                st.success(
                    "Review successful support practices "
                    "for team-wide knowledge sharing."
                )

            else:

                st.info("Insufficient rating samples.")

    with right:

        with st.container(border=True):

            st.markdown("#### Lowest Customer Rating")

            if not eligible.empty:

                lowest = eligible.sort_values(
                    ["avg_rating", "agent_id"]
                ).iloc[0]

                st.metric(
                    lowest["agent_id"],
                    f"{lowest['avg_rating']:.2f} / 5"
                )

                st.caption(
                    f"Based on {lowest['rated_tickets']} ratings."
                )

                st.warning(
                    "Review ticket complexity, customer "
                    "feedback and potential training needs."
                )

            else:

                st.info("Insufficient rating samples.")

    st.caption(
        "Agent comparisons are descriptive, not causal. "
        "Workload complexity and ticket priority may affect results."
    )

    # SCORECARD

    st.divider()

    st.subheader("Agent Performance Scorecard")

    display_df = filtered.sort_values(
        "resolution_rate",
        ascending=False
    ).rename(columns={
        "agent_id": "Agent",
        "total_tickets": "Assigned",
        "resolved_tickets": "Resolved",
        "unresolved_tickets": "Unresolved",
        "critical_unresolved": "Critical Backlog",
        "resolution_rate": "Resolution Rate",
        "avg_rating": "Customer Rating",
        "rated_tickets": "Rating Samples",
        "avg_response_time": "Response Time (hrs)",
        "avg_resolution_time": "Resolution Time (hrs)"
    })

    st.dataframe(
        display_df,
        hide_index=True,
        width="stretch",
        column_config={
            "Resolution Rate": st.column_config.ProgressColumn(
                min_value=0,
                max_value=100,
                format="%.1f%%"
            ),
            "Customer Rating": st.column_config.NumberColumn(
                format="%.2f"
            ),
            "Response Time (hrs)": st.column_config.NumberColumn(
                format="%.2f"
            ),
            "Resolution Time (hrs)": st.column_config.NumberColumn(
                format="%.2f"
            )
        }
    )

    st.download_button(
        "Download Agent Performance Report",
        data=display_df.to_csv(index=False),
        file_name="supportiq_agent_performance.csv",
        mime="text/csv",
        type="primary"
    )

    with st.expander("Performance Methodology"):

        st.markdown("""
        - Resolution rate = resolved tickets / assigned tickets.
        - Customer satisfaction excludes missing ratings.
        - Rating comparisons require at least five ratings.
        - Resolution-time averages exclude flagged records.
        - Agent rankings are descriptive indicators, not
          definitive employee performance evaluations.
        """)