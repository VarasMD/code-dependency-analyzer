import uuid
from datetime import datetime
from enum import Enum
from typing import Optional, List, Any
from sqlalchemy import String, ForeignKey, Integer, DateTime, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base

class AnalysisStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class Project(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    analyses: Mapped[List["Analysis"]] = relationship(back_populates="project", cascade="all, delete-orphan")

class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"))
    status: Mapped[str] = mapped_column(String, default=AnalysisStatus.QUEUED.value)
    
    # Store aggregated metrics or result summaries here
    metrics: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    errors: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    project: Mapped["Project"] = relationship(back_populates="analyses")
    file_nodes: Mapped[List["FileNode"]] = relationship(back_populates="analysis", cascade="all, delete-orphan")
    edges: Mapped[List["DependencyEdge"]] = relationship(back_populates="analysis", cascade="all, delete-orphan")

class FileNode(Base):
    __tablename__ = "file_nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("analyses.id"))
    path: Mapped[str] = mapped_column(String)
    file_type: Mapped[str] = mapped_column(String, default="unknown")
    
    # Metrics specific to the file (loc, fan_in, fan_out, complexity, etc.)
    metadata_json: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    analysis: Mapped["Analysis"] = relationship(back_populates="file_nodes")

class DependencyEdge(Base):
    __tablename__ = "dependency_edges"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("analyses.id"))
    
    source_file_id: Mapped[int] = mapped_column(ForeignKey("file_nodes.id"))
    target_file_id: Mapped[int] = mapped_column(ForeignKey("file_nodes.id"))
    
    edge_type: Mapped[str] = mapped_column(String, default="import") # import, inherit, implementation

    analysis: Mapped["Analysis"] = relationship(back_populates="edges")
