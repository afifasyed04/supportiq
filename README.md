@'
# SupportIQ

### Explainable AI-Powered Customer Support Intelligence

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Tests](https://img.shields.io/badge/Tests-72%20Passing-green)
![Coverage](https://img.shields.io/badge/Coverage-77%25-green)
![Benchmark](https://img.shields.io/badge/Benchmark-30%2F30-success)
![Docker](https://img.shields.io/badge/Deployment-Docker-blue)

Developed for the DOTMappers AI Intern Assessment.

## Overview

SupportIQ transforms structured customer support ticket data into actionable business intelligence through natural language analytics, explainable anomaly detection and interactive dashboards.

The application separates LLM-based language understanding from deterministic analytical execution, ensuring numerical results are calculated from the underlying dataset.

## Key Features

- Natural language analytics powered by GPT-OSS 120B through Groq.
- Pydantic-validated structured query plans.
- Parameterized SQL execution using DuckDB.
- Deterministic temporal reasoning.
- Rule-based and statistical anomaly detection.
- Agent performance analytics.
- Data quality monitoring.
- Six interactive Streamlit workspaces.
- FastAPI REST endpoints with Swagger documentation.
- Docker Compose deployment.
- Automated testing and reproducible AI evaluation.

## Engineering Results

| Metric | Result |
|---|---:|
| Tickets analyzed | 500 |
| Anomaly flags detected | 176 |
| Unique affected tickets | 165 |
| Automated tests passing | 72 |
| Backend code coverage | 77% |
| Final AI benchmark | 30/30 |
| Analytical benchmark accuracy | 100% |
| Security benchmark | 5/5 |

## Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Dashboard]
    UI --> API[FastAPI Backend]
    API --> LLM[Groq GPT-OSS 120B]
    LLM --> P[Pydantic Query Plan]
    P --> T[Deterministic Temporal Service]
    T --> R{Intent Router}
    R --> SQL[Parameterized SQL Compiler]
    R --> AQ[Anomaly Query Service]
    R --> REJ[Unsupported Request Rejection]
    SQL --> DB[(DuckDB)]
    AQ --> AE[Hybrid Anomaly Engine]
    AE --> DB
    DS[CSV or Excel Dataset] --> I[Ingestion and Validation]
    I --> DB