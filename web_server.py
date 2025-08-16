"""
AI Quick Clip Generator - Web Server

A simple web server that provides HTTP interface for the video generator.
"""

import os
import time
import json
import uuid
import asyncio
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
from zhipu_client import ZhipuVideoClient

# Create FastAPI app
app = FastAPI(title="AI Quick Clip Generator")

# Create directories for storing generated videos
VIDEOS_DIR = Path("generated_videos")
VIDEOS_DIR.mkdir(exist_ok=True)

# Initialize Zhipu client
zhipu_client = ZhipuVideoClient()

# Request models
class GenerateRequest(BaseModel):
    prompt: str
    style: str = "photorealistic"

@app.post("/api/generate")
async def api_generate_video(request: GenerateRequest):
    """HTTP endpoint for video generation using Zhipu AI"""
    try:
        if not request.prompt or not request.prompt.strip():
            raise HTTPException(status_code=400, detail="Prompt cannot be empty")
        
        # Validate style
        valid_styles = ["photorealistic", "cinematic", "anime", "claymation"]
        if request.style not in valid_styles:
            request.style = "photorealistic"
        
        # Generate video using Zhipu AI with fallback
        result = await zhipu_client.generate_video_with_fallback(
            request.prompt.strip(), 
            request.style
        )
        
        if result["success"]:
            return {
                "success": True,
                "videoUrl": result["videoUrl"],
                "prompt": result["prompt"],
                "style": result["style"],
                "duration": result.get("duration", 5),
                "timestamp": result.get("timestamp", time.time()),
                "source": result.get("source", "unknown")
            }
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "Video generation failed"))
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video generation failed: {str(e)}")

@app.get("/api/history")
async def api_get_history():
    """HTTP endpoint for getting video history"""
    try:
        videos = []
        for video_file in VIDEOS_DIR.glob("*.mp4"):
            videos.append({
                "filename": video_file.name,
                "url": f"/videos/{video_file.name}",
                "created": video_file.stat().st_mtime
            })
        
        # Sort by creation time (newest first)
        videos.sort(key=lambda x: x["created"], reverse=True)
        
        return {
            "success": True,
            "videos": videos
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get video history: {str(e)}")

# Serve static files
app.mount("/videos", StaticFiles(directory=str(VIDEOS_DIR)), name="videos")

# Serve the main HTML file
@app.get("/")
async def serve_index():
    """Serve the main HTML page"""
    return FileResponse("index.html")

@app.get("/script.js")
async def serve_script():
    """Serve the JavaScript file"""
    return FileResponse("script.js")

if __name__ == "__main__":
    print("Starting AI Quick Clip Generator Web Server...")
    print("Open your browser and go to: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)