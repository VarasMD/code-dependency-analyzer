from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, ConfigDict
from app.models.models import AnalysisStatus

# --- Projects ---
class ProjectBase(BaseModel):
    name: str

class ProjectCreate(ProjectBase):
    pass

class ProjectResponse(ProjectBase):
    id: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# --- Analysis ---
class AnalysisResponse(BaseModel):
    id: str
    project_id: str
    status: AnalysisStatus
    created_at: datetime
    ended_at: Optional[datetime] = None
    errors: Optional[list[str]] = None
    metrics: Optional[dict[str, Any]] = None
    
    model_config = ConfigDict(from_attributes=True)

# --- Results ---
class FileNodeResponse(BaseModel):
    id: int
    path: str
    file_type: str
    metadata_json: Optional[dict[str, Any]] = None
    
    model_config = ConfigDict(from_attributes=True)

class DependencyEdgeResponse(BaseModel):
    source_file_id: int
    target_file_id: int
    edge_type: str
    
    model_config = ConfigDict(from_attributes=True)

class GraphResponse(BaseModel):
    nodes: list[FileNodeResponse]
    edges: list[DependencyEdgeResponse]

