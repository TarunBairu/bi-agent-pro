# BI-AGENT PRO – Multi-Agent Generative AI Data Analytics Platform

An enterprise-grade, autonomous multi-agent data analytics and business intelligence platform powered by **FastAPI, Pandas, NumPy, Scikit-learn, Groq SDK, React.js, and Recharts**.

**BI-AGENT PRO** eliminates dependency on proprietary BI software by providing our own Python-engineered analytical engine that automates the complete data lifecycle: from raw dataset ingestion and statistical quality auditing to deduplication, predictive anomaly detection, interactive visualizations, and downloadable reports.

---

## 🏛 Multi-Agent System Architecture

The platform coordinates **six specialized autonomous agents** communicating through validated Pydantic schemas and shared workflow states persisted in SQLite.

```
USER
 │
 ▼
[Orchestrator Agent] ─── Coordinates State & Logs Events to SQLite
 │
 ├──► [Data Import Agent]           (File Ingestion, Schema & Dimension Discovery)
 │
 ├──► [Data Profiling Agent]        (Descriptive Stats, IQR Outlier Detection, Hygiene Scoring)
 │
 ├──► [Data Cleaning Agent]         (Imputation, Deduplication, IQR Capping, Immutability)
 │
 ├──► [Data Analysis Agent]         (KPI Derivations, IsolationForest, Linear Regression)
 │
 └──► [Dashboard & Insights Agent]  (Recharts Specifications & Grounded Strategic Insights)
 │
 ▼
[Report Center] (Executive PDF & Multi-Tab Excel Exports)
```

### Strict Mathematical & AI Separation
- **Deterministic Analytics**: All sums, averages, quartiles, IQR boundaries, Pearson correlations, IsolationForest anomaly scores, and linear regression coefficients are calculated **strictly using Pandas, NumPy, and Scikit-learn**.
- **Generative AI Integration**: The **Groq LLM** (via `llama-3.3-70b-versatile`) is used exclusively for natural-language explanations, domain context, and strategic business recommendations. **The LLM never calculates raw mathematical operations and is never permitted to invent numbers.**
- **Resilient Fallback**: If `GROQ_API_KEY` is not provided or offline, the platform operates transparently using rule-grounded executive synthesis.

---

## 🚀 Technology Stack

### Backend
- **Python 3.11**
- **FastAPI**: Asynchronous high-performance REST APIs.
- **Pandas & NumPy**: High-efficiency array and tabular data processing.
- **Scikit-learn**: `StandardScaler`, `IsolationForest` (multivariate anomaly detection), `LinearRegression` (trend & relationship modeling).
- **SQLAlchemy & SQLite**: Persistence of datasets, workflow states, and fine-grained agent audit event logs.
- **OpenPyXL**: Multi-sheet Excel workbook parsing and multi-tab export.
- **ReportLab**: Executive PDF document generation with styled tables and headers.
- **Groq SDK**: High-throughput generative AI inference with parameter validation.
- **Pytest & TestClient**: 28 unit and integration tests.

### Frontend
- **React.js 19**
- **Vite 8**
- **JavaScript Only** (No TypeScript)
- **Tailwind CSS v4**
- **Recharts**: Responsive interactive Bar, Line, Donut, Scatter, and Histogram visualizations.
- **Lucide React**: Modern iconography.
- **React Router v7**: Client-side single-page routing across 8 dedicated pages.
- **Axios**: HTTP client with global interceptors.

---

## 💻 Frontend Application Pages (8 Pages)

| Page | Route | Description |
| :--- | :--- | :--- |
| **Overview** | `/` | High-level KPI summary, multi-agent status grid, 1-click sample dataset loaders, and recent agent execution stream. |
| **Data Import** | `/import` | Drag-and-drop file upload (CSV, XLSX, XLS), worksheet selector, schema type classification, and raw dataset preview. |
| **Data Profiling** | `/profiling` | Data Quality score gauge (0-100), missing value matrices, duplicate counts, IQR outlier bounds, descriptive statistics, and correlation grid. |
| **Data Cleaning** | `/cleaning` | Dual cleaning modes (Mode A: Automatic profile-driven; Mode B: Manual operations), before-and-after audit comparison, and CSV/Excel downloads. |
| **Data Analysis** | `/analysis` | Statistical KPIs, primary & secondary group breakdowns, time-series trends, IsolationForest anomaly samples, and linear regression parameters. |
| **BI Dashboard** | `/dashboard` | Interactive KPI cards, dynamic Recharts (Bar, Line, Donut, Scatter, Histogram), and verified business recommendations with mathematical evidence. |
| **Agent Monitor** | `/agents` | Real-time swarm control room displaying all 6 agents, task states, durations, input/output summaries, and live SQLite audit event logs. |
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
│   │   │   ├── data_import_agent.py    # Agent 1
│   │   │   ├── data_profiling_agent.py # Agent 2
│   │   │   ├── data_cleaning_agent.py  # Agent 3
│   │   │   ├── data_analysis_agent.py  # Agent 4
│   │   │   ├── dashboard_insights_agent.py # Agent 5
│   │   │   └── orchestrator_agent.py   # Agent 6
│   │   ├── tools/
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
│   ├── src/
│   │   ├── context/DatasetContext.jsx  # Global state manager
│   │   ├── layouts/DashboardLayout.jsx # Enterprise sidebar & header
│   │   ├── pages/                      # 8 dedicated React pages
│   │   ├── services/api.js             # Axios client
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
│   ├── test_data_import_agent.py       # Agent 1 unit tests
│   ├── test_data_profiling_agent.py    # Agent 2 unit tests
│   ├── test_data_cleaning_agent.py     # Agent 3 unit tests
│   ├── test_data_analysis_agent.py     # Agent 4 unit tests
│   ├── test_dashboard_insights_agent.py# Agent 5 unit tests
│   ├── test_orchestrator_agent.py      # Agent 6 integration tests
│   └── test_api_endpoints.py           # REST API endpoint tests
└── README.md
```

---

## ⚡ Quickstart Guide

### 1. Backend Setup
```bash
# Navigate to backend directory
cd d:/DataAnalysisAgents/bi-agent-pro/backend

# (Optional) Configure environment variables
# Edit .env and insert your GROQ_API_KEY if desired:
# GROQ_API_KEY=your_key_here
# GROQ_MODEL=llama-3.3-70b-versatile

# Launch FastAPI development server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
* Interactive API Documentation will be available at: `http://127.0.0.1:8000/docs`

### 2. Frontend Setup
```bash
# In a new terminal, navigate to frontend directory
cd d:/DataAnalysisAgents/bi-agent-pro/frontend

# Launch Vite development server
cmd.exe /c npm run dev
```
* Open your browser at: `http://localhost:5173`

---

## 🧪 Running Automated Tests

Run the comprehensive 28-test verification suite using pytest:

```bash
# Run all agent and API unit/integration tests
cd d:/DataAnalysisAgents/bi-agent-pro
python -m pytest tests/ -v
```

---

## 📄 REST API Endpoint Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/datasets/upload` | Ingest CSV or Excel files with sheet selection. |
| `GET` | `/api/datasets` | List all registered datasets and metadata. |
| `GET` | `/api/datasets/{id}/preview` | Paginated row preview (raw or cleaned). |
| `POST` | `/api/datasets/load-sample/{name}` | 1-click sample loader (`sales`, `student`, `employee`). |
| `POST` | `/api/agents/profiling/{id}` | Execute Data Profiling Agent. |
| `POST` | `/api/agents/cleaning/{id}` | Execute Data Cleaning Agent (auto or manual). |
| `GET` | `/api/datasets/{id}/download` | Download cleaned dataset (CSV or Excel). |
| `POST` | `/api/agents/analysis/{id}` | Execute Data Analysis Agent. |
| `POST` | `/api/agents/dashboard/{id}` | Execute Dashboard & Insights Agent. |
| `POST` | `/api/workflow/start/{id}` | Orchestrate complete 5-agent pipeline. |
| `GET` | `/api/workflow/{id}/status` | Poll workflow status and structured state. |
| `GET` | `/api/workflow/{id}/logs` | Retrieve real-time SQLite agent execution event logs. |
| `GET` | `/api/reports/{id}/pdf` | Download executive PDF analytics report. |
| `GET` | `/api/reports/{id}/excel` | Download multi-tab Excel analytics workbook. |
| `GET` | `/api/overview/stats` | Aggregated dashboard operational statistics. |
| `GET` | `/api/health` | Service health check and active agent registry. |

---

## 🛡 Security & Reliability Guarantees
1. **Source Immutability**: Uploaded files in `uploads/` are never overwritten or deleted by automated cleaning tasks.
2. **Deterministic Calculations**: No hallucinated statistics. All metrics reflect actual data arrays.
3. **Data Privacy**: Raw row records are never dispatched to external LLM services; only high-level statistical summaries and metadata are shared with Groq.
4. **Persistent Auditing**: Every agent event and execution duration is recorded in SQLite for institutional traceability.
