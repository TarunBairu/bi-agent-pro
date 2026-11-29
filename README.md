# BI-AGENT PRO – Autonomous Multi-Agent Generative BI & Analytics Platform
*(Powered by MygoMinds • Train Your Brain)*

An enterprise-grade, autonomous multi-agent data analytics and business intelligence platform powered by **FastAPI, Pandas, NumPy, Scikit-learn, Groq Cloud LPU inference, React.js, and Recharts**.

**BI-AGENT PRO** eliminates dependency on proprietary, rigid BI software by providing our own Python-engineered analytical engine that automates the complete data lifecycle: from raw dataset ingestion and statistical quality auditing to automated deduplication, predictive anomaly detection, interactive visualizations, autonomous ReAct tool loops, and downloadable executive reports.

---

## 🏛 Multi-Agent System Architecture

The platform coordinates **specialized autonomous agents** communicating through validated Pydantic schemas, shared workflow states persisted in SQLite, and dynamic tool-calling feedback loops.

```
                                  ┌─────────────────────────────┐
                                  │            USER             │
                                  └──────────────┬──────────────┘
                                                 │
                                                 ▼
             ┌────────────────────────────────────────────────────────────────────────┐
             │            👑 MASTER LLM SUPERVISOR (Orchestrator Agent)               │
             │     Dynamic Agent Planning • Selective Execution • Executive Synthesis │
             └──────┬────────────────────┬────────────────────┬─────────────────┬─────┘
                    │                    │                    │                 │
                    ▼                    ▼                    ▼                 ▼
          ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
          │   Data Import    │ │  Data Profiling  │ │  Data Cleaning   │ │  Data Analysis   │
          │      Agent       │ │      Agent       │ │      Agent       │ │      Agent       │
          │  Schema Discovery│ │ Hygiene & Audits │ │ Imputation/Dedupe│ │ ML & Regressions │
          └──────────────────┘ └──────────────────┘ └──────────────────┘ └────────┬─────────┘
                                                                                │
                                                                                ▼
                                                                  ┌──────────────────────────┐
                                                                  │ Dashboard & Insights Agt │
                                                                  │ Recharts & Strategic Recs│
                                                                  └─────────────┬────────────┘
                                                                                │
                                                                                ▼
                                                                  ┌──────────────────────────┐
                                                                  │      Report Center       │
                                                                  │ PDF & Multi-Tab Excel    │
                                                                  └──────────────────────────┘
```

### 🤖 Autonomous ReAct (Reasoning + Acting) Agent Loop
In addition to macro-orchestration, **BI-AGENT PRO** features an autonomous ReAct loop where the LLM reasons over a user's strategic goal and dynamically invokes tools against Pandas and Scikit-learn in a feedback loop:

```
[User Goal] ➔ [LLM Thought] ➔ [Tool Selection] ➔ [Python Execution] ➔ [Calculated Observation] ➔ [Loop / Final Synthesis]
```

### Strict Mathematical & AI Separation: "Zero Math Hallucination"
- **Deterministic Analytics**: 100% of sums, averages, quartiles, IQR boundaries, Pearson correlations, IsolationForest anomaly scores, and linear regression coefficients are calculated **strictly in Python using Pandas, NumPy, and Scikit-learn**.
- **Generative AI Integration**: The **Groq LLM** (via `openai/gpt-oss-120b` and `openai/gpt-oss-20b`) provides natural-language reasoning, task planning, and executive business narratives. **The LLM never calculates raw mathematical operations and is never permitted to invent numbers.**
- **Resilient Fallback**: If Groq API keys are unset or network limits occur, the platform operates transparently via grounded rule-based planners and synthesizers.

---

## 🛠 Available Agent Tools (OpenAI-Compatible Tool Registry)

The Autonomous ReAct Agent utilizes a standardized tool dispatcher:

| Tool Name | Engine | Description |
| :--- | :--- | :--- |
| `get_schema_and_preview` | Pandas | Inspects column types, row counts, sample data, and null distributions. |
| `compute_kpis` | NumPy / Pandas | Computes mean, sum, min, max, median, and std dev on any numeric metric. |
| `detect_outliers` | IQR Engine | Flags extreme records violating statistical bounds across numerical features. |
| `run_group_breakdown` | Pandas Aggregation | Aggregates target metrics across categorical dimensions and computes share %. |
| `run_trend_analysis` | Time-Series Delta | Calculates period-over-period percentage changes and longitudinal momentum. |
| `run_anomaly_detection` | Scikit-learn `IsolationForest` | Flags multivariate outlier records using tree-based isolation clustering. |
| `fit_predictive_regression` | Scikit-learn `LinearRegression` | Fits OLS regression ($y = mx + b$) to evaluate slopes, intercepts, and $R^2$. |
| `calculate_correlations` | Pearson Matrix | Evaluates linear dependencies across all continuous numeric variables. |

---

## 🚀 Technology Stack

### Backend
- **Python 3.11**
- **FastAPI**: Asynchronous high-performance REST APIs with automatic OpenAPI docs.
- **Pandas & NumPy**: High-efficiency array and tabular data processing.
- **Scikit-learn**: `StandardScaler`, `IsolationForest` (multivariate anomaly detection), `LinearRegression` (trend & relationship modeling).
- **SQLAlchemy & SQLite**: Persistence of datasets, workflow states, and fine-grained agent audit event logs.
- **OpenPyXL**: Multi-sheet Excel workbook parsing and multi-tab export.
- **ReportLab**: Executive PDF document generation with styled tables and charts.
- **Groq SDK**: Ultra-fast LPU inference (`openai/gpt-oss-120b` & `20b`) supporting function-calling schemas.
- **Pytest & TestClient**: Complete 37-test automated verification suite.

### Frontend
- **React.js 19** & **Vite 8**
- **JavaScript Only** (No TypeScript)
- **Tailwind CSS v4**
- **Recharts**: Responsive interactive Bar, Line, Donut, Scatter, and Histogram visualizations.
- **Lucide React**: Iconography.
- **React Router v7**: Client-side single-page routing across 8 dedicated views.
- **Axios**: HTTP client with standardized backend interceptors.
- **Branding**: Official MGM (MygoMinds) high-resolution insignia integration.

---

## 💻 Frontend Application Pages (8 Pages)

| Page | Route | Description |
| :--- | :--- | :--- |
| **Overview** | `/` | High-level KPI summary, multi-agent status grid, 1-click sample dataset loaders, and recent agent execution stream. |
| **Data Import** | `/import` | Drag-and-drop file upload (CSV, XLSX, XLS), worksheet selector, schema type classification, and raw dataset preview. |
| **Data Profiling** | `/profiling` | Data Quality score gauge (0-100), missing value matrices, duplicate counts, IQR outlier bounds, descriptive statistics, and correlation grid. |
| **Data Cleaning** | `/cleaning` | Dual cleaning modes (Mode A: Automatic profile-driven; Mode B: Manual operations), before-and-after audit comparison, and CSV/Excel downloads. |
| **Data Analysis** | `/analysis` | Statistical KPIs, primary & secondary group breakdowns, time-series trends, IsolationForest anomaly samples, and linear regression parameters. |
| **BI Dashboard** | `/dashboard` | Interactive KPI cards, dynamic Recharts, verified recommendations, and interactive AI Copilot with Fast Q&A vs. Autonomous ReAct switcher. |
| **Agent Monitor** | `/agents` | Real-time swarm control room featuring **Autonomous ReAct Agent Console**, **Master LLM Supervisor Mission Launcher**, and SQLite audit event logs. |
| **Report Center** | `/reports` | Downloadable executive PDF briefs and multi-tab Excel workbooks. |

---

## 📂 Project Directory Structure

```
bi-agent-pro/
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI application & lifespan setup
│   │   ├── config.py                   # Pydantic v2 configuration & env variables
│   │   ├── database.py                 # SQLite ORM models (Dataset, Workflow, AgentLog)
│   │   ├── agents/
│   │   │   ├── base_agent.py           # Standardized BaseAgent contract
│   │   │   ├── data_import_agent.py    # Agent 1 (Schema Discovery)
│   │   │   ├── data_profiling_agent.py # Agent 2 (Health & Quality Scoring)
│   │   │   ├── data_cleaning_agent.py  # Agent 3 (Automated & Manual Remediation)
│   │   │   ├── data_analysis_agent.py  # Agent 4 (KPIs, Anomalies & Forecasting)
│   │   │   ├── dashboard_insights_agent.py # Agent 5 (Recharts & Strategic Synthesis)
│   │   │   ├── orchestrator_agent.py   # Agent 6 (Master LLM Supervisor)
│   │   │   └── autonomous_react_agent.py # Autonomous ReAct Tool-Calling Agent
│   │   ├── tools/
│   │   │   ├── agent_tools.py          # OpenAI-compatible Tool Registry & Dispatcher
│   │   │   ├── import_tools.py
│   │   │   ├── profiling_tools.py
│   │   │   ├── cleaning_tools.py
│   │   │   ├── analysis_tools.py
│   │   │   └── visualization_tools.py
│   │   ├── services/
│   │   │   ├── llm_service.py          # Groq SDK integration & grounded fallback
│   │   │   ├── workflow_service.py     # SQLite persistence & audit logging
│   │   │   └── report_service.py       # PDF & Excel export generator
│   │   ├── schemas/                    # Pydantic input/output validation models
│   │   └── routers/                    # REST API endpoints
│   ├── uploads/                        # Immutable raw user uploads
│   ├── processed/                      # Cleaned analysis-ready datasets
│   ├── reports/                        # Exported PDF and Excel reports
│   ├── requirements.txt
│   ├── .env
│   └── .env.example
├── frontend/
│   ├── public/
│   │   └── mgm-logo.png                # MGM branding asset
│   ├── src/
│   │   ├── assets/                     # Packaged UI assets
│   │   ├── context/DatasetContext.jsx  # Global state manager
│   │   ├── layouts/DashboardLayout.jsx # Enterprise sidebar & header with MGM logo
│   │   ├── pages/                      # 8 dedicated React pages
│   │   ├── services/api.js             # Axios client with dual route support
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
├── sample_data/
│   ├── generate_samples.py             # Reproducible sample generator
│   ├── sales_data.csv                  # 500 rows sales transactions
│   ├── sales_data.xlsx                 # Multi-sheet Excel workbook
│   ├── student_performance.csv         # 350 rows academic metrics
│   └── employee_analytics.csv          # 400 rows HR metrics
├── tests/
│   ├── test_autonomous_react_agent.py  # ReAct tool-calling loop unit tests
│   ├── test_data_import_agent.py       # Agent 1 unit tests
│   ├── test_data_profiling_agent.py    # Agent 2 unit tests
│   ├── test_data_cleaning_agent.py     # Agent 3 unit tests
│   ├── test_data_analysis_agent.py     # Agent 4 unit tests
│   ├── test_dashboard_insights_agent.py# Agent 5 unit tests
│   ├── test_orchestrator_agent.py      # Master Supervisor & orchestration tests
│   └── test_api_endpoints.py           # REST API endpoint tests (including ReAct routes)
└── README.md
```

---

## ⚡ Quickstart Guide

### 1. Backend Setup
```bash
# Navigate to backend directory
cd backend

# (Optional) Configure environment variables in .env:
# GROQ_API_KEY=your_groq_api_key
# GROQ_MODEL=openai/gpt-oss-120b

# Launch FastAPI development server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
* Interactive Swagger API Documentation: `http://127.0.0.1:8000/docs`

### 2. Frontend Setup
```bash
# In a new terminal, navigate to frontend directory
cd frontend

# Launch Vite development server
npm run dev
```
* Open your browser at: `http://localhost:5173`

---

## 🧪 Running Automated Tests

Run the comprehensive 37-test verification suite using pytest:

```bash
cd bi-agent-pro
python -m pytest tests/ -v
```

All 37 unit and integration tests validate tool execution, agent coordination, and API endpoints with 100% pass rates.

---

## 📄 Key REST API Endpoint Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/datasets/upload` | Ingest CSV or Excel files with sheet selection. |
| `GET` | `/api/datasets` | List all registered datasets and metadata. |
| `GET` | `/api/datasets/{id}/preview` | Paginated row preview (raw or cleaned). |
| `POST` | `/api/datasets/load-sample/{name}` | 1-click sample loader (`sales`, `student`, `employee`). |
| `POST` | `/api/datasets/{id}/autonomous-agent` | **Autonomous ReAct Agent Loop**: Runs multi-turn tool calling to resolve custom goals. |
| `POST` | `/api/workflow/supervised/{id}` | **Master LLM Supervisor**: Plans, selectively executes, and synthesizes multi-agent workflows. |
| `POST` | `/api/datasets/{id}/chat` | Natural-language AI Copilot query endpoint. |
| `POST` | `/api/workflow/start/{id}` | Deterministic standard 5-agent pipeline execution. |
| `GET` | `/api/workflow/{id}/status` | Poll workflow status and structured state. |
| `GET` | `/api/workflow/{id}/logs` | Retrieve real-time SQLite agent execution event logs. |
| `GET` | `/api/reports/{id}/pdf` | Download executive PDF analytics report. |
| `GET` | `/api/reports/{id}/excel` | Download multi-tab Excel analytics workbook. |
| `GET` | `/api/health` | Service health check and active agent registry. |

---

## 🛡 Security & Reliability Guarantees
1. **Source Immutability**: Uploaded files in `uploads/` are never overwritten or deleted by automated cleaning tasks.
2. **Deterministic Calculations**: No hallucinated statistics. All metrics reflect actual data arrays calculated by Pandas and NumPy.
3. **Data Privacy**: Raw row records are never dispatched to external LLM services; only high-level statistical summaries and schema metadata are shared with Groq.
4. **Persistent Auditing**: Every agent event and execution duration is recorded in SQLite for institutional traceability.
