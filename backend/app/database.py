import os
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, DateTime, Text, Float
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class DatasetModel(Base):
    __tablename__ = "datasets"

    dataset_id = Column(String(64), primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_path = Column(String(512), nullable=False)
    processed_path = Column(String(512), nullable=True)
    file_format = Column(String(16), nullable=False)
    selected_sheet = Column(String(128), nullable=True)
    sheets_available = Column(Text, nullable=True)  # JSON string
    rows = Column(Integer, default=0)
    columns = Column(Integer, default=0)
    column_names = Column(Text, nullable=True)  # JSON string
    data_types = Column(Text, nullable=True)  # JSON string
    column_types_summary = Column(Text, nullable=True)  # JSON: numerical, categorical, date counts
    preview_data = Column(Text, nullable=True)  # JSON string of first N rows
    created_at = Column(DateTime, default=datetime.utcnow)

class WorkflowModel(Base):
    __tablename__ = "workflows"

    workflow_id = Column(String(64), primary_key=True, index=True)
    dataset_id = Column(String(64), index=True, nullable=False)
    status = Column(String(32), default="pending")  # pending, running, completed, failed
    current_agent = Column(String(64), nullable=True)
    state_data = Column(Text, nullable=True)  # JSON string of entire shared state
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AgentLogModel(Base):
    __tablename__ = "agent_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workflow_id = Column(String(64), index=True, nullable=True)
    dataset_id = Column(String(64), index=True, nullable=False)
    agent_name = Column(String(64), nullable=False)
    status = Column(String(32), default="running")  # idle, pending, running, completed, failed
    task = Column(String(255), nullable=True)
    duration_seconds = Column(Float, default=0.0)
    input_summary = Column(Text, nullable=True)
    output_summary = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
