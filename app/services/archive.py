import zipfile
import os
from pathlib import Path
from typing import List

IGNORED_DIRS = {
    'node_modules', 'dist', 'build', '.git', 'coverage', 
    '__pycache__', '.idea', '.vscode', 'venv', '.env'
}

IGNORED_EXTS = {
    '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', 
    '.zip', '.tar', '.gz', '.pdf', '.exe', '.dll', 
    '.pyc', '.class', '.o', '.so'
}

class ArchiveService:
    def extract_and_filter(self, zip_path: str, extract_dir: str) -> List[str]:
        """
        Extracts zip and returns list of relevant file paths (absolute).
        """
        valid_files = []
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
            
        for root, dirs, files in os.walk(extract_dir):
            # Modify dirs in-place to skip ignored directories
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            
            for file in files:
                file_path = Path(root) / file
                if file_path.suffix.lower() not in IGNORED_EXTS:
                    valid_files.append(str(file_path.absolute()))
                    
        return valid_files

archive_service = ArchiveService()
