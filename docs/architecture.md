
# SupportIQ - System Architecture

## Architecture Overview

```mermaid
flowchart TD
    U[Business User] --> UI[Streamlit Dashboard]
    UI --> API[FastAPI Backend]
    API --> LLM[Groq GPT-OSS 120B]
    LLM --> P[Pydantic Validation]
    P --> T[Temporal Reasoning Service]
    T --> R{Intent Router}

    R -->|Analytics| SQL[Parameterized SQL Compiler]
    R -->|Anomalies| AQ[Anomaly Query Service]
    R -->|Unsupported| REJ[Controlled Rejection]

    SQL --> DB[(DuckDB)]
    AQ --> AE[Hybrid Anomaly Engine]
    AE --> DB

    DS[CSV / Excel Dataset] --> ING[Data Ingestion]
    ING --> DB
```

## Architectural Components

| Component | Responsibility |
|---|---|
| Streamlit | Interactive analytical dashboard |
| FastAPI | REST API and request routing |
| Groq GPT-OSS 120B | Natural language interpretation |
| Pydantic | Structured query validation |
| Temporal Service | Deterministic calendar boundaries |
| Query Compiler | Parameterized SQL generation |
| Anomaly Engine | Business rules and IQR detection |
| DuckDB | Analytical database |
| Docker Compose | Reproducible deployment |

## Engineering Decisions

- Structured query plans instead of arbitrary LLM-generated SQL.
- Deterministic calculations instead of LLM-generated numerical answers.
- DuckDB for lightweight analytical workloads.
- Hybrid anomaly detection using business rules and statistical IQR.
- Independent frontend and backend services.
- Environment-based credential management.

## Deployment Architecture

```mermaid
flowchart LR
    B[Browser] --> F[Streamlit :8501]
    F --> A[FastAPI :8000]
    A --> D[(DuckDB)]
    A --> G[Groq API]
    S[Support Ticket Dataset] --> D
```

## Testing and Evaluation

- 72 passing automated tests.
- 77% backend statement coverage.
- 30-question live AI evaluation benchmark.
- Overall benchmark improvement from 76.67% to 100%.
- Analytical accuracy improvement from 72% to 100%.

## Known Limitations

- LLM interpretation may fail on unseen questions.
- Free-tier inference is subject to provider limits.
- Historical reference dates are based on dataset assumptions.
- Production authentication is outside the assessment scope.
- Benchmark accuracy does not guarantee generalization.
