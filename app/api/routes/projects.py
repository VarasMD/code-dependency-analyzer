from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.api import deps
from app.models import models
from app.schemas import schemas
from app.services.storage import storage_service
from app.services.queue import q # Direct RQ Queue usage for now is simpler

router = APIRouter()

@router.post("/", response_model=schemas.ProjectResponse)
def create_project(
    project_in: schemas.ProjectCreate,
    db: Session = Depends(deps.get_db)
):
    project = models.Project(name=project_in.name)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project

@router.post("/{project_id}/analyses", response_model=schemas.AnalysisResponse)
async def create_analysis(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(deps.get_db)
):
    # 1. Verify project exists
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # 2. Save file
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip files are allowed")
    
    file_path = await storage_service.save_upload(file)

    # 3. Create Analysis record
    analysis = models.Analysis(
        project_id=project_id,
        status=models.AnalysisStatus.QUEUED
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    # 4. Enqueue Job
    # We enqueue the job by string reference to avoid import cycles with worker code
    q.enqueue('app.worker_jobs.analysis_pipeline.run_analysis', analysis.id, file_path)

    return analysis

@router.get("/{project_id}/analyses/{analysis_id}", response_model=schemas.AnalysisResponse)
def get_analysis(
    project_id: str,
    analysis_id: str,
    db: Session = Depends(deps.get_db)
):
    analysis = db.query(models.Analysis).filter(
        models.Analysis.id == analysis_id,
        models.Analysis.project_id == project_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
        
    return analysis

@router.get("/{project_id}/analyses/{analysis_id}/graph", response_model=schemas.GraphResponse)
def get_analysis_graph(
    project_id: str,
    analysis_id: str,
    db: Session = Depends(deps.get_db)
):
    # Verify analysis existence
    analysis = db.query(models.Analysis).filter(
        models.Analysis.id == analysis_id,
        models.Analysis.project_id == project_id
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
        
    nodes = db.query(models.FileNode).filter(models.FileNode.analysis_id == analysis_id).all()
    edges = db.query(models.DependencyEdge).filter(models.DependencyEdge.analysis_id == analysis_id).all()
    
    return schemas.GraphResponse(nodes=nodes, edges=edges)

@router.get("/{project_id}/analyses/{analysis_id}/files", response_model=list[schemas.FileNodeResponse])
def get_analysis_files(
    project_id: str,
    analysis_id: str,
    db: Session = Depends(deps.get_db)
):
    files = db.query(models.FileNode).filter(models.FileNode.analysis_id == analysis_id).all()
    return files

@router.get("/{project_id}/analyses/{analysis_id}/files/{file_id}", response_model=schemas.FileNodeResponse)
def get_analysis_file_detail(
    project_id: str,
    analysis_id: str,
    file_id: int,
    db: Session = Depends(deps.get_db)
):
    file_node = db.query(models.FileNode).filter(
        models.FileNode.id == file_id,
        models.FileNode.analysis_id == analysis_id
    ).first()
    
    if not file_node:
        raise HTTPException(status_code=404, detail="File not found")
        
    return file_node
