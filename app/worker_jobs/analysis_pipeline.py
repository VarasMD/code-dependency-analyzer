import os
import shutil
import json
from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models import models
from app.services.archive import archive_service
from app.parsers.manager import ParserManager
from app.core.graph import GraphBuilder

def run_analysis(analysis_id: str, zip_path: str):
    """
    Main job function executed by the worker.
    """
    db: Session = SessionLocal()
    analysis = db.query(models.Analysis).filter(models.Analysis.id == analysis_id).first()
    
    if not analysis:
        # Should not happen if enqueueing logic is correct
        return

    work_dir = Path("/app/temp_work") / analysis_id
    
    print(f"[AnalysisJob] Starting analysis {analysis_id}. Work dir: {work_dir}")
    
    try:
        # 1. Update status -> RUNNING
        analysis.status = models.AnalysisStatus.RUNNING
        db.commit()

        # 2. Extract
        if not work_dir.exists():
            work_dir.mkdir(parents=True, exist_ok=True)
            
        valid_files = archive_service.extract_and_filter(zip_path, str(work_dir))
        print(f"[AnalysisJob] Found {len(valid_files)} valid files: {valid_files}")
        
        # Map absolute path -> strict relative path for graph
        # Relative path will be our "Node ID" for simplicity
        path_map = {} # abs_path -> relative_path
        
        # 3. Create FileNodes
        graph_builder = GraphBuilder()
        
        file_node_map = {} # relative_path -> db_model
        
        for abs_path in valid_files:
            rel_path = os.path.relpath(abs_path, str(work_dir)).replace("\\", "/") # Ensure forward slashes
            path_map[abs_path] = rel_path
            
            # Create DB node
            file_node = models.FileNode(
                analysis_id=analysis_id,
                path=rel_path,
                file_type=Path(rel_path).suffix,
                metadata_json={}
            )
            db.add(file_node)
            file_node_map[rel_path] = file_node
            
            # Add to graph
            graph_builder.add_node(rel_path)

        db.commit() # Commit nodes to get IDs (though we might not need them strictly if we query by path, but cleaner)
        
        # 4. Parse dependencies & Build Edges
        # Simple resolution logic: 
        # If import starts with '.', resolve relative to current file.
        # If not, try to match exactly a known file (e.g. 'utils' -> 'src/utils.js' ? Too complex for MVP.
        # MVP Rule: match filename match. Or strict relative only.
        # Let's do: Strict relative (starts with .) AND "Approximate filename match" for others if unique.
        
        dependency_edges = []
        
        for abs_path in valid_files:
            rel_path = path_map[abs_path]
            parser = ParserManager.get_parser(abs_path)
            
            if parser:
                with open(abs_path, 'rb') as f:
                    content = f.read()
                
                try:
                    imports = parser.parse(content)
                    
                    for imp in imports:
                        target_rel = None
                        
                        # Resolution Logic
                        if imp.module.startswith('.'):
                            # Resolve relative path
                            source_dir = os.path.dirname(rel_path)
                            # join and simple normalize
                            candidate = os.path.normpath(os.path.join(source_dir, imp.module)).replace("\\", "/")
                            
                            # Try extensions
                            possible_candidates = [candidate]
                            # Add common extensions
                            for ext in ['.js', '.ts', '.jsx', '.tsx', '/index.js', '/index.ts']:
                                possible_candidates.append(candidate + ext)
                                
                            for cand in possible_candidates:
                                if cand in file_node_map:
                                    target_rel = cand
                                    break
                        else:
                            # Non-relative import. 
                            # MVP: Ignore 'react', 'fs' etc.
                            # Advanced: Try to find if it matches a file alias? Skipping for MVP simplicity.
                            pass

                        if target_rel:
                            # Add Edge to Graph
                            graph_builder.add_edge(rel_path, target_rel)
                            
                            # Add Edge to DB
                            edge = models.DependencyEdge(
                                analysis_id=analysis_id,
                                source_file_id=file_node_map[rel_path].id, # We need to refresh/flush to get IDs? 
                                # Actually we committed above, but `file_node` object in loop might be detached or generic.
                                # Let's assume sessions tracking works or flush.
                                # To be safe, we can use the object directly if session is active.
                                target_file_id=file_node_map[target_rel].id,
                                edge_type="import"
                            )
                            dependency_edges.append(edge)
                            
                except Exception as e:
                    print(f"Error parsing {rel_path}: {e}")

        db.add_all(dependency_edges)
        
        # 5. Calculate Metrics
        global_metrics = graph_builder.calculate_metrics()
        
        # Update File Metrics
        for rel_path, node in file_node_map.items():
            f_metrics = graph_builder.get_file_metrics(rel_path)
            node.metadata_json = f_metrics
            
        analysis.metrics = global_metrics
        analysis.status = models.AnalysisStatus.COMPLETED
        analysis.ended_at = datetime.utcnow()
        
        db.commit()

    except Exception as e:
        db.rollback()
        analysis.status = models.AnalysisStatus.FAILED
        analysis.errors = [str(e)]
        analysis.ended_at = datetime.utcnow()
        db.commit()
        print(f"Analysis Failed: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        db.close()
        # Cleanup temp dir
        if work_dir.exists():
            shutil.rmtree(work_dir)
