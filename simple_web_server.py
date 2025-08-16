"""
AI Quick Clip Generator - Simple Web Server

A simple web server without OpenCV dependency for testing.
"""

import os
import time
import json
import uuid
import shutil
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
import asyncio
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

def create_sample_video():
    """Create a simple sample video file for testing"""
    sample_path = VIDEOS_DIR / "sample.mp4"
    # The sample.mp4 file should already exist from our previous command
    return sample_path

# Video generation function using Zhipu AI
async def generate_video_with_ai(prompt: str, style: str) -> dict:
    """
    Generate video using Zhipu AI client
    """
    try:
        # Call Zhipu AI for video generation
        result = await zhipu_client.generate_video(prompt, style)
        return result
    except Exception as e:
        # Fallback to mock generation if AI fails
        return await generate_fallback_video(prompt, style)

async def generate_fallback_video(prompt: str, style: str) -> dict:
    """
    Fallback video generation function
    """
    # Simulate processing time
    await asyncio.sleep(2)
    
    # Ensure sample video exists
    sample_path = VIDEOS_DIR / "sample.mp4"
    if not sample_path.exists():
        # Create a simple test video
        zhipu_client._create_sample_video(sample_path)
    
    # Generate a unique filename
    video_id = str(uuid.uuid4())
    video_filename = f"{video_id}.mp4"
    video_path = VIDEOS_DIR / video_filename
    
    # Copy sample video to new location
    shutil.copy2(sample_path, video_path)
    
    # Create metadata file
    metadata = {
        "prompt": prompt,
        "style": style,
        "created": time.time(),
        "source": "fallback"
    }
    
    metadata_path = VIDEOS_DIR / f"{video_id}.json"
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    
    return {
        "success": True,
        "videoUrl": f"/videos/{video_filename}",
        "prompt": prompt,
        "style": style,
        "duration": 5,
        "timestamp": time.time(),
        "source": "fallback"
    }

@app.post("/api/generate")
async def api_generate_video(request: GenerateRequest):
    """HTTP endpoint for video generation"""
    try:
        if not request.prompt or not request.prompt.strip():
            raise HTTPException(status_code=400, detail="Prompt cannot be empty")
        
        # Validate style
        valid_styles = ["photorealistic", "cinematic", "anime", "claymation"]
        if request.style not in valid_styles:
            request.style = "photorealistic"
        
        # Generate video using AI or fallback
        result = await generate_video_with_ai(request.prompt.strip(), request.style)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video generation failed: {str(e)}")

@app.get("/api/history")
async def api_get_history():
    """HTTP endpoint for getting video history"""
    try:
        videos = []
        for video_file in VIDEOS_DIR.glob("*.mp4"):
            if video_file.name == "sample.mp4":
                continue  # Skip the sample file
                
            metadata_file = VIDEOS_DIR / f"{video_file.stem}.json"
            metadata = {}
            if metadata_file.exists():
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
            
            videos.append({
                "filename": video_file.name,
                "url": f"/videos/{video_file.name}",
                "created": metadata.get("created", video_file.stat().st_mtime),
                "prompt": metadata.get("prompt", "Unknown"),
                "style": metadata.get("style", "photorealistic")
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
    print("Open your browser and go to: http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)