"""
AI Quick Clip Generator - MCP Server

A FastMCP server that provides video generation capabilities using Zhipu AI.
"""

import os
import time
import json
import uuid
import asyncio
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from zhipu_client import ZhipuVideoClient

# Create an MCP server
mcp = FastMCP("AI Quick Clip Generator")

# Create directories for storing generated videos
VIDEOS_DIR = Path("generated_videos")
VIDEOS_DIR.mkdir(exist_ok=True)

# Initialize Zhipu client
zhipu_client = ZhipuVideoClient()

@mcp.tool()
def generate_video(prompt: str, style: str = "photorealistic") -> dict:
    """
    Generate a video clip based on text prompt and style using Zhipu AI.
    
    Args:
        prompt: Text description of the desired video content
        style: Visual style (photorealistic, cinematic, anime, claymation)
    
    Returns:
        Dictionary with success status and video URL or error message
    """
    try:
        if not prompt or not prompt.strip():
            return {
                "success": False,
                "error": "Prompt cannot be empty"
            }
        
        # Validate style
        valid_styles = ["photorealistic", "cinematic", "anime", "claymation"]
        if style not in valid_styles:
            style = "photorealistic"
        
        # Generate video using Zhipu AI with fallback
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                zhipu_client.generate_video_with_fallback(prompt.strip(), style)
            )
            return result
        finally:
            loop.close()
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Video generation failed: {str(e)}"
        }

@mcp.tool()
def submit_video_task(prompt: str, style: str = "photorealistic") -> dict:
    """
    Submit a video generation task to Zhipu AI (async).
    
    Args:
        prompt: Text description of the desired video content
        style: Visual style (photorealistic, cinematic, anime, claymation)
    
    Returns:
        Dictionary with task ID for later retrieval
    """
    try:
        if not prompt or not prompt.strip():
            return {
                "success": False,
                "error": "Prompt cannot be empty"
            }
        
        # Validate style
        valid_styles = ["photorealistic", "cinematic", "anime", "claymation"]
        if style not in valid_styles:
            style = "photorealistic"
        
        # Optimize prompt based on style
        optimized_prompt = zhipu_client._optimize_prompt(prompt.strip(), style)
        
        # Submit task to Zhipu AI
        result = zhipu_client.submit_video_generation(optimized_prompt)
        
        if result["success"]:
            result.update({
                "original_prompt": prompt.strip(),
                "style": style,
                "optimized_prompt": optimized_prompt
            })
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Task submission failed: {str(e)}"
        }

@mcp.tool()
def get_video_task_result(task_id: str) -> dict:
    """
    Get the result of a video generation task.
    
    Args:
        task_id: The task ID returned from submit_video_task
    
    Returns:
        Dictionary with task status and result
    """
    try:
        if not task_id or not task_id.strip():
            return {
                "success": False,
                "error": "Task ID cannot be empty"
            }
        
        result = zhipu_client.get_video_result(task_id.strip())
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get task result: {str(e)}"
        }

@mcp.tool()
def get_video_history() -> dict:
    """
    Get list of previously generated videos.
    
    Returns:
        Dictionary with list of video metadata
    """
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
        return {
            "success": False,
            "error": f"Failed to get video history: {str(e)}"
        }

if __name__ == "__main__":
    # Start the server
    mcp.run(transport="sse")
