
import streamlit as st
import pandas as pd


def render_about():

    # ==================================================
    # HERO SECTION
    # ==================================================

    st.html("""
    <div style="
        text-align: center;
        padding: 40px 20px;
        background: linear-gradient(
            135deg, #141E2C, #102B2B
        );
        border: 1px solid #263449;
        border-radius: 16px;
    ">
        <div style="
            color: #5EEAD4;
            font-size: 13px;
            letter-spacing: 3px;
            font-weight: 600;
        ">
            CUSTOMER SUPPORT INTELLIGENCE
        </div>

        <h1 style="
            font-size: 56px;
            margin: 15px 0;
            color: #E2E8F0;
        ">
            SupportIQ
        </h1>

        <p style="
            color: #94A3B8;
            font-size: 18px;
            margin-bottom: 24px;
        ">
            Explainable AI. Reliable Analytics.
            Actionable Insights.
        </p>

        <span style="
            background: #164E4A;
            color: #5EEAD4;
            padding: 7px 18px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
        ">
            VERSION 1.0.0
        </span>
    </div>
    """)

    st.write("")

    # ==================================================
    # PROJECT OVERVIEW
    # ==================================================

    st.subheader("Project Overview")

    st.markdown("""
    SupportIQ is an AI-powered customer support intelligence
    platform designed to transform structured ticket data into
    reliable, explainable and actionable business insights.

    The platform enables support teams to explore data using
    natural language, detect operational anomalies, monitor
    agent performance and investigate data-quality issues.

    By separating probabilistic language understanding from
    deterministic analytical execution, SupportIQ improves
    transparency, reproducibility and control over AI-generated
    analytical results.

    Developed for the **DOTMappers AI Intern Assessment**.
    """)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Workspaces", "6")
    c2.metric("Anomaly Rules", "4")
    c3.metric("LLM Providers", "1")
    c4.metric("Deployment", "Docker")

    # ==================================================
    # CORE CAPABILITIES
    # ==================================================

    st.divider()

    st.subheader("Platform Capabilities")

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.markdown("#### Natural Language Analytics")

            st.write(
                "Ask analytical questions in plain English "
                "without manually writing SQL queries."
            )

        with st.container(border=True):

            st.markdown("#### Hybrid Anomaly Detection")

            st.write(
                "Identify overdue tickets, unusual resolution "
                "times, low customer ratings and inconsistent "
                "data using explainable detection rules."
            )

        with st.container(border=True):

            st.markdown("#### Agent Performance Intelligence")

            st.write(
                "Explore agent workload, customer satisfaction, "
                "resolution efficiency and operational risks."
            )

    with right:

        with st.container(border=True):

            st.markdown("#### Query Transparency")

            st.write(
                "Inspect generated SQL, bound parameters, "
                "structured query plans and execution metadata."
            )

        with st.container(border=True):

            st.markdown("#### Data Quality Monitoring")

            st.write(
                "Monitor dataset completeness, validation "
                "results and records requiring investigation."
            )

        with st.container(border=True):

            st.markdown("#### Exportable Business Reports")

            st.write(
                "Download analytical results, anomaly reports "
                "and agent performance scorecards as CSV files."
            )

    # ==================================================
    # SYSTEM ARCHITECTURE
    # ==================================================

    st.divider()

    st.subheader("System Architecture")

    st.caption(
        "A modular architecture separating data ingestion, "
        "language understanding, analytical execution "
        "and presentation."
    )

    with st.container(border=True):

        st.graphviz_chart(
            """
            digraph SupportIQ {

                graph [
                    bgcolor="transparent",
                    rankdir=TB,
                    pad=0.4,
                    nodesep=0.45,
                    ranksep=0.65
                ];

                node [
                    shape=box,
                    style="rounded,filled",
                    fontname="Arial",
                    fontsize=12,
                    fontcolor="#E2E8F0",
                    color="#334155",
                    fillcolor="#141E2C",
                    margin="0.25,0.18",
                    penwidth=1.5
                ];

                edge [
                    color="#64748B",
                    arrowsize=0.8,
                    penwidth=1.3
                ];

                User [
                    label="Business User"
                ];

                UI [
                    label="Streamlit Dashboard",
                    color="#14B8A6",
                    fillcolor="#12332F"
                ];

                API [
                    label="FastAPI REST API",
                    color="#60A5FA"
                ];

                LLM [
                    label="Groq LLM\\nNatural Language Understanding",
                    color="#A78BFA"
                ];

                Validation [
                    label="Pydantic Validation\\nStructured Query Plan",
                    color="#A78BFA"
                ];

                Compiler [
                    label="SQL Compiler\\nParameterized Queries",
                    color="#14B8A6"
                ];

                Anomaly [
                    label="Anomaly Detection\\nBusiness Rules + IQR",
                    color="#F59E0B"
                ];

                Analytics [
                    label="Deterministic Analytics\\nMetrics and Agent Performance",
                    color="#60A5FA"
                ];

                DB [
                    label="DuckDB\\nAnalytical Database",
                    color="#60A5FA",
                    fillcolor="#172A40"
                ];

                Ingestion [
                    label="Data Ingestion\\nSchema and Quality Validation",
                    color="#34D399"
                ];

                Dataset [
                    label="CSV / XLSX\\nSupport Ticket Dataset",
                    color="#94A3B8"
                ];

                User -> UI [dir=both];

                UI -> API [dir=both];

                API -> LLM [dir=both];

                LLM -> Validation;

                Validation -> Compiler;

                Compiler -> DB [dir=both];

                API -> Anomaly [dir=both];

                Anomaly -> DB [dir=both];

                API -> Analytics [dir=both];

                Analytics -> DB [dir=both];

                Dataset -> Ingestion;

                Ingestion -> DB;

                {
                    rank=same;
                    LLM;
                    Anomaly;
                    Analytics;
                }

            }
            """,
            width="stretch"
        )

    st.caption(
        "Logical component architecture. The frontend "
        "communicates with the REST API rather than accessing "
        "the database or LLM directly."
    )

    # ==================================================
    # AI EXECUTION PIPELINE
    # ==================================================

    st.divider()

    st.subheader("How the AI Query Engine Works")

    pipeline = [
        (
            "01",
            "Natural Language Input",
            "The user submits a question about support data."
        ),
        (
            "02",
            "LLM Intent Understanding",
            "The language model identifies the metric, "
            "filters, grouping and analytical intent."
        ),
        (
            "03",
            "Structured Output Validation",
            "Pydantic validates the generated query plan "
            "against predefined operations and columns."
        ),
        (
            "04",
            "Deterministic SQL Compilation",
            "The backend converts the validated plan into "
            "parameterized analytical SQL."
        ),
        (
            "05",
            "Database Execution",
            "DuckDB calculates the actual result using "
            "the support ticket dataset."
        ),
        (
            "06",
            "Explainable Response",
            "The application returns results with SQL, "
            "supporting records and available metadata."
        )
    ]

    for number, title, description in pipeline:

        st.html(f"""
        <div style="
            display: flex;
            align-items: center;
            gap: 18px;
            background: #141E2C;
            border: 1px solid #263449;
            border-radius: 10px;
            padding: 18px;
            margin-bottom: 10px;
        ">
            <div style="
                background: #164E4A;
                color: #5EEAD4;
                min-width: 44px;
                height: 44px;
                display: flex;
                justify-content: center;
                align-items: center;
                border-radius: 10px;
                font-size: 16px;
                font-weight: 700;
            ">
                {number}
            </div>
            <div>
                <div style="
                    color: #E2E8F0;
                    font-size: 16px;
                    font-weight: 600;
                    margin-bottom: 5px;
                ">
                    {title}
                </div>
                <div style="
                    color: #94A3B8;
                    font-size: 14px;
                ">
                    {description}
                </div>
            </div>
        </div>
        """)

    st.info(
        "The LLM interprets the question. "
        "The database calculates the answer."
    )

    # ==================================================
    # ENGINEERING PRINCIPLES
    # ==================================================

    st.divider()

    st.subheader("Engineering Principles")

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.markdown("#### Grounded Intelligence")

            st.write(
                "Numerical results are computed directly "
                "from the dataset rather than generated "
                "from the language model's internal knowledge."
            )

        with st.container(border=True):

            st.markdown("#### Explainability")

            st.write(
                "Analytical results include supporting data, "
                "query plans and execution evidence so users "
                "can understand and verify the output."
            )

        with st.container(border=True):

            st.markdown("#### Separation of Concerns")

            st.write(
                "Data ingestion, query planning, anomaly "
                "detection, API services and presentation "
                "are organized into independent modules."
            )

    with right:

        with st.container(border=True):

            st.markdown("#### Secure Query Execution")

            st.write(
                "Validated query plans, allowlisted operations, "
                "parameterized filters and read-only database "
                "connections reduce query execution risks."
            )

        with st.container(border=True):

            st.markdown("#### Reproducible Deployment")

            st.write(
                "Docker Compose packages the application "
                "services with automated backend health checks "
                "and single-command startup."
            )

        with st.container(border=True):

            st.markdown("#### Cost Efficiency")

            st.write(
                "The system uses open-source analytical tools "
                "and free-tier LLM inference without requiring "
                "paid infrastructure."
            )

    # ==================================================
    # TECHNOLOGY STACK
    # ==================================================

    st.divider()

    st.subheader("Technology Stack")

    stack = pd.DataFrame([
        {
            "Technology": "Python 3.14",
            "Layer": "Core",
            "Purpose": "Application development"
        },
        {
            "Technology": "FastAPI",
            "Layer": "Backend",
            "Purpose": "REST API and OpenAPI documentation"
        },
        {
            "Technology": "Streamlit",
            "Layer": "Frontend",
            "Purpose": "Interactive analytics dashboard"
        },
        {
            "Technology": "DuckDB",
            "Layer": "Database",
            "Purpose": "Embedded analytical SQL engine"
        },
        {
            "Technology": "Groq",
            "Layer": "AI",
            "Purpose": "LLM inference"
        },
        {
            "Technology": "GPT-OSS 120B",
            "Layer": "AI Model",
            "Purpose": "Natural language query planning"
        },
        {
            "Technology": "Pydantic",
            "Layer": "Validation",
            "Purpose": "Structured output validation"
        },
        {
            "Technology": "Pandas",
            "Layer": "Data Processing",
            "Purpose": "Ingestion and anomaly analysis"
        },
        {
            "Technology": "Plotly",
            "Layer": "Visualization",
            "Purpose": "Interactive analytical charts"
        },
        {
            "Technology": "Graphviz",
            "Layer": "Documentation",
            "Purpose": "Architecture visualization"
        },
        {
            "Technology": "Docker Compose",
            "Layer": "Deployment",
            "Purpose": "Containerized application services"
        }
    ])

    st.dataframe(
        stack,
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "GPT-OSS 120B is the model used during the current "
        "assessment implementation. The model can be "
        "changed through environment configuration."
    )

    # ==================================================
    # ARCHITECTURAL DECISIONS
    # ==================================================

    st.divider()

    st.subheader("Architecture Decisions")

    st.caption(
        "Technology selection based on workload requirements, "
        "maintainability and engineering trade-offs."
    )

    with st.expander("Why DuckDB instead of PostgreSQL?"):

        st.markdown("""
        DuckDB is an embedded analytical database suitable
        for structured datasets and aggregation-heavy workloads.

        **Benefits:**

        - No separate database server required.
        - Efficient analytical SQL execution.
        - Low infrastructure overhead.
        - Simple local and containerized deployment.

        **Trade-off:**

        PostgreSQL may be more appropriate for large-scale
        transactional workloads with many concurrent writers.
        """)

    with st.expander(
        "Why structured query plans instead of raw LLM SQL?"
    ):

        st.markdown("""
        Allowing an LLM to generate arbitrary SQL introduces
        additional security and reliability concerns.

        SupportIQ constrains the model to a structured
        analytical query plan.

        **Benefits:**

        - Explicitly supported analytical operations.
        - Schema validation before execution.
        - Parameterized filter values.
        - More predictable SQL compilation.
        - Easier unit testing.

        **Trade-off:**

        Highly complex analytical questions may require
        additional query-plan capabilities.
        """)

    with st.expander(
        "Why not use RAG or a vector database?"
    ):

        st.markdown("""
        The primary workload involves exact counts,
        aggregations, filters, rankings and numerical
        calculations over structured data.

        SQL is more suitable for these operations than
        similarity-based document retrieval.

        RAG could be introduced later for semantic search
        across ticket descriptions, knowledge-base articles
        and unstructured support documents.
        """)

    with st.expander(
        "Why IQR instead of complex anomaly detection models?"
    ):

        st.markdown("""
        The Interquartile Range method provides an
        interpretable statistical baseline.

        **Upper threshold:**

        Q3 + 1.5 × (Q3 − Q1)

        Resolution times above this threshold are flagged
        as statistical outliers.

        **Benefits:**

        - No labelled training dataset required.
        - Transparent thresholds.
        - Low computational overhead.
        - Easy explanation during operational investigations.

        **Trade-off:**

        A global threshold may not fully account for
        differences in category or ticket complexity.
        """)

    with st.expander("Why FastAPI and Streamlit?"):

        st.markdown("""
        FastAPI provides an independent analytical backend
        with REST endpoints, request validation and
        interactive API documentation.

        Streamlit enables rapid development of an
        interactive Python-based analytical interface.

        Separating the services allows the backend to
        support other clients without requiring changes
        to the core intelligence engine.
        """)

    with st.expander("Why Docker Compose?"):

        st.markdown("""
        Docker Compose provides a consistent application
        environment and simplifies multi-service startup.

        The backend and frontend run in separate containers,
        communicate through an internal network and use
        backend health checks to coordinate startup.

        This reduces environment-related setup problems
        for evaluators.
        """)

    # ==================================================
    # ANOMALY METHODOLOGY
    # ==================================================

    st.divider()

    st.subheader("Anomaly Detection Methodology")

    rules = pd.DataFrame([
        {
            "Detection": "Overdue Critical Ticket",
            "Method": "Business Rule",
            "Condition": "Unresolved for more than 12 hours"
        },
        {
            "Detection": "Overdue High-Priority Ticket",
            "Method": "Business Rule",
            "Condition": "Unresolved for more than 24 hours"
        },
        {
            "Detection": "Resolution Time Outlier",
            "Method": "Statistical IQR",
            "Condition": "Resolution duration above IQR bound"
        },
        {
            "Detection": "Low Customer Rating",
            "Method": "Business Rule",
            "Condition": "Customer rating of 2 or below"
        },
        {
            "Detection": "Data Quality Issue",
            "Method": "Validation Rule",
            "Condition": "Inconsistent or invalid record values"
        }
    ])

    st.dataframe(
        rules,
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "The overdue rule has priority-specific thresholds. "
        "Thresholds represent demonstration policies, not "
        "confirmed organizational SLAs. Tickets may trigger "
        "multiple anomaly rules."
    )

    # ==================================================
    # SECURITY AND RELIABILITY
    # ==================================================

    st.divider()

    st.subheader("Security and Reliability")

    security = [
        "Environment-based credential configuration",
        "Structured LLM output validation",
        "Allowlisted analytical operations",
        "Parameterized SQL filter values",
        "Read-only analytical database connections",
        "Bounded query result sizes",
        "External database access restrictions",
        "Independent anomaly detection pipeline",
        "Backend health checks",
        "Separate frontend and backend services"
    ]

    left, right = st.columns(2)

    for index, item in enumerate(security):

        column = left if index % 2 == 0 else right

        with column:

            st.markdown(f"✓ {item}")

    st.caption(
        "These controls reduce common application risks. "
        "They do not constitute a complete production "
        "security or reliability certification."
    )

    # ==================================================
    # KNOWN LIMITATIONS
    # ==================================================

    st.divider()

    st.subheader("Known Limitations")

    st.markdown("""
    - **LLM interpretation:** Ambiguous or complex questions
      may result in incorrect analytical query plans.

    - **Query coverage:** Supported questions are limited
      by the analytical operations defined in the schema.

    - **Conversational context:** Chat history is retained
      within the UI session, but analytical questions
      are processed independently.

    - **Historical data:** The dataset does not provide
      a verified snapshot timestamp. The latest creation
      timestamp is used as the demonstration reference.

    - **Anomaly thresholds:** Configured thresholds are
      demonstration policies rather than confirmed
      organizational service-level agreements.

    - **Provider availability:** Free-tier inference may
      be affected by rate limits and model availability.

    - **Agent comparisons:** Descriptive rankings do not
      establish causal differences in employee performance.

    - **Production readiness:** Authentication, role-based
      access control and production monitoring are outside
      the current assessment scope.
    """)

    # ==================================================
    # FUTURE ENHANCEMENTS
    # ==================================================

    st.divider()

    st.subheader("Future Enhancements")

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.markdown("#### AI Intelligence")

            st.markdown("""
            - Context-aware conversational analytics
            - Expanded analytical query capabilities
            - Local LLM provider support
            - Semantic ticket search
            """)

        with st.container(border=True):

            st.markdown("#### Advanced Analytics")

            st.markdown("""
            - Category-specific anomaly thresholds
            - Ticket volume forecasting
            - Emerging support issue detection
            - Configurable SLA policies
            """)

    with right:

        with st.container(border=True):

            st.markdown("#### Production Engineering")

            st.markdown("""
            - Role-based access control
            - Authentication and authorization
            - Query caching
            - Centralized application monitoring
            """)

        with st.container(border=True):

            st.markdown("#### Data Integration")

            st.markdown("""
            - Automated support data ingestion
            - Incremental dataset updates
            - External ticketing system integration
            - Real-time operational analytics
            """)

    # ==================================================
    # FOOTER
    # ==================================================

    st.divider()

    st.html("""
    <div style="
        text-align: center;
        padding: 25px 15px;
        background: #141E2C;
        border: 1px solid #263449;
        border-radius: 12px;
    ">
        <div style="
            color: #5EEAD4;
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 8px;
        ">
            SupportIQ
        </div>

        <div style="
            color: #94A3B8;
            font-size: 14px;
            margin-bottom: 8px;
        ">
            End-to-End AI Engineering Assessment
        </div>

        <div style="
            color: #64748B;
            font-size: 12px;
        ">
            DOTMappers AI Intern Assessment
            &nbsp; | &nbsp;
            Version 1.0.0
        </div>
    </div>
    """)
