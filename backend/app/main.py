import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.config import settings
from app.database import init_db, get_db, DatasetModel, WorkflowModel, AgentLogModel
from app.routers import datasets, agents, workflows, reports

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ensure database tables are created
    init_db()
    yield
    # Shutdown logic (if any)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Multi-Agent Generative AI Data Analytics Platform powered by FastAPI, Pandas, Scikit-learn, and Groq.",
    lifespan=lifespan
)

# CORS Middleware
origins = settings.CORS_ORIGINS if isinstance(settings.CORS_ORIGINS, list) else [settings.CORS_ORIGINS]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(datasets.router, prefix=settings.API_V1_STR)
app.include_router(agents.router, prefix=settings.API_V1_STR)
app.include_router(workflows.router, prefix=settings.API_V1_STR)
app.include_router(reports.router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "app": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "online",
        "docs_url": "/docs",
        "api_prefix": settings.API_V1_STR
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": os.path.basename(settings.BASE_DIR),
        "agents": [
            "Data Import Agent",
            "Data Profiling Agent",
            "Data Cleaning Agent",
            "Data Analysis Agent",
            "Dashboard and Insights Agent",
            "Orchestrator Agent"
        ]
    }

@app.get("/api/overview/stats")
def get_overview_stats(db: Session = Depends(get_db)):
    """
    Overview dashboard aggregate metrics.
    """
    total_datasets = db.query(DatasetModel).count()
    total_records_sum = db.query(func.sum(DatasetModel.rows)).scalar() or 0
    total_workflows = db.query(WorkflowModel).count()
    completed_workflows = db.query(WorkflowModel).filter(WorkflowModel.status == "completed").count()

    total_agent_events = db.query(AgentLogModel).count()

    recent_logs = db.query(AgentLogModel).order_by(AgentLogModel.created_at.desc()).limit(8).all()
    recent_workflows = db.query(WorkflowModel).order_by(WorkflowModel.created_at.desc()).limit(5).all()

    return {
        "total_datasets": total_datasets,
        "total_records_analyzed": int(total_records_sum),
        "total_workflows": total_workflows,
        "completed_workflows": completed_workflows,
        "total_agent_events": total_agent_events,
        "recent_workflows": [
            {
                "workflow_id": w.workflow_id,
                "dataset_id": w.dataset_id,
                "status": w.status,
                "created_at": w.created_at.isoformat() if w.created_at else None
            }
            for w in recent_workflows
        ],
        "recent_agent_activity": [
            {
                "id": l.id,
                "agent_name": l.agent_name,
                "task": l.task,
                "status": l.status,
                "duration_seconds": l.duration_seconds,
                "timestamp": l.created_at.isoformat() if l.created_at else None
            }
            for l in recent_logs
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
