import shutil
import os
import uuid
from fastapi import UploadFile
from pathlib import Path

STORAGE_DIR = Path("/app/storage")

class StorageService:
    def __init__(self):
        # Ensure storage directory exists
        if not STORAGE_DIR.exists():
            STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    async def save_upload(self, file: UploadFile) -> str:
        """
        Saves uploaded file to storage and returns the absolute path.
        """
        filename = f"{uuid.uuid4()}_{file.filename}"
        destination = STORAGE_DIR / filename
        
        try:
            with destination.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        finally:
            file.file.close()
            
        return str(destination)

storage_service = StorageService()
