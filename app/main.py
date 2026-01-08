from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import logging
import os
import subprocess
import json
from app.core.scanner import scan_directory
from app.core.analyzer import analyzer
from app.core.organizer import Organizer

from app.core.organizer import Organizer
from app.core.database import init_db

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SmartPhotoOrganizer")

app = FastAPI(title="Smart Photo Organizer")

@app.on_event("startup")
def on_startup():
    init_db()

# Mount static files usually, but we need to ensure directory exists
# app.mount("/static", StaticFiles(directory="app/static"), name="static")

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
    
    # scan first to get total (optional, or just stream)
    # For progress bar, we might want to count first or just update as we go.
    # Let's count first for better UX? Or just stream for speed.
    # We will just stream.
    
    try:
        status_storage["status"] = "scanning"
        files = []
        for file_path in scan_directory(req.source_dir):
            files.append(file_path)
            status_storage["total_found"] = len(files)
        
        status_storage["status"] = "running"
        
        for file_path in files:
            status_storage["current_file"] = os.path.basename(file_path)
            
            # Analyze
            category = analyzer.analyze_image(file_path)
            
            # Organize
            organizer.organize_file(file_path, category, req.destination_dir)
            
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

@app.get("/")
async def read_root():
    # Serve the index.html
    # In a real app we'd use templates or static mount.
    # We will assume app/static/index.html exists.
    try:
        with open("app/static/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Dashboard not found</h1><p>Please build the frontend.</p>")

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
            
        # Running in a separate thread to not block the async event loop
        # although for a local single-user app it's fine.
        path = show_dialog()
        
        return {"path": path if path else ""}
    except Exception as e:
        logger.error(f"Error opening dialog: {e}")
        return {"path": "", "error": str(e)}
