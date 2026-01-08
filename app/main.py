from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import logging
import os
import subprocess
import json
import numpy as np
from app.core.scanner import scan_directory
from app.core.analyzer import analyzer
from app.core.organizer import Organizer

from app.core.organizer import Organizer
from app.core.database import init_db, get_all_embeddings

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SmartPhotoOrganizer")

app = FastAPI(title="Smart Photo Organizer")

@app.on_event("startup")
def on_startup():
    init_db()

class OrganizeRequest(BaseModel):
    source_dir: str
    destination_dir: str
    dry_run: bool = False

status_storage = {
    "status": "idle",
    "processed_count": 0,
    "total_found": 0,
    "current_file": ""
}

def process_photos(req: OrganizeRequest):
    status_storage["status"] = "running"
    status_storage["processed_count"] = 0
    status_storage["total_found"] = 0
    
    organizer = Organizer(dry_run=req.dry_run)
    
    try:
        status_storage["status"] = "scanning"
        files = []
        for file_path in scan_directory(req.source_dir):
            files.append(file_path)
            status_storage["total_found"] = len(files)
        
        status_storage["status"] = "running"
        
        for file_path in files:
            status_storage["current_file"] = os.path.basename(file_path)
            
            # Analyze (Returns dict now)
            result = analyzer.analyze_image(file_path)
            category = result["category"]
            ocr_text = result["ocr_text"]
            embedding = result["embedding"]
            
            # Organize (Pass extra metadata for logging)
            organizer.organize_file(file_path, category, req.destination_dir, ocr_text=ocr_text, embedding=embedding)
            
            status_storage["processed_count"] += 1
            
    except Exception as e:
        logger.error(f"Error in background task: {e}")
        status_storage["status"] = "error"
    else:
        status_storage["status"] = "completed"

@app.post("/api/start")
async def start_organization(req: OrganizeRequest, background_tasks: BackgroundTasks):
    if status_storage["status"] == "running":
        raise HTTPException(status_code=400, detail="Process already running")
    
    background_tasks.add_task(process_photos, req)
    return {"message": "Started organization task"}

@app.get("/api/status")
async def get_status():
    return status_storage

@app.get("/api/search")
async def search_photos(q: str):
    """
    Semantic search using CLIP embeddings.
    """
    if not q:
        return []
        
    try:
        # 1. Get embedding for query text
        query_embed = analyzer.get_text_embedding(q)
        
        # 2. Get all image embeddings from DB
        images = get_all_embeddings()
        
        if not images:
            return []
            
        # 3. Calculate Cosine Similarity
        results = []
        query_vec = np.array(query_embed)
        
        for img in images:
            img_vec = np.array(img["embedding"])
            # Cosine similarity for normalized vectors is just dot product
            score = float(np.dot(query_vec, img_vec))
            
            if score > 0.2: # Threshold
                results.append({
                    "path": img["path"],
                    "category": img["category"],
                    "score": score,
                    "ocr_text": img["ocr_text"]
                })
        
        # Sort by score desc
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:50] # Top 50
        
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/history")
async def get_history():
    from app.core.database import get_recent_logs
    return get_recent_logs()

@app.get("/api/image")
async def serve_image(path: str):
    """
    Serve a local image file. 
    WARNING: In production, strictly validate 'path' to prevent directory traversal.
    For this local tool, we assume 'path' is safe-ish.
    """
    if os.path.exists(path) and os.path.isfile(path):
        from fastapi.responses import FileResponse
        return FileResponse(path)
    return HTTPException(status_code=404, detail="Image not found")

@app.post("/api/browse")
async def browse_folder():
    """
    Opens a system folder dialog using Tkinter.
    """
    import tkinter as tk
    from tkinter import filedialog
    
    try:
        # We need to run this in a thread executor because Tkinter blocks
        def show_dialog():
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            path = filedialog.askdirectory()
            root.destroy()
            return path
            
        path = show_dialog()
        
        return {"path": path if path else ""}
    except Exception as e:
        logger.error(f"Error opening dialog: {e}")
        return {"path": "", "error": str(e)}
