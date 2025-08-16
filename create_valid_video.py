"""
创建有效的测试视频文件
"""

import subprocess
import sys
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_test_video(output_path: str, duration: int = 5):
    """使用ffmpeg创建测试视频"""
    try:
        # 检查ffmpeg是否可用
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        
        # 创建测试视频
        cmd = [
            'ffmpeg', '-y',  # 覆盖输出文件
            '-f', 'lavfi',   # 使用lavfi输入格式
            '-i', f'testsrc=duration={duration}:size=1280x720:rate=30',  # 测试源
            '-c:v', 'libx264',  # H.264编码器
            '-pix_fmt', 'yuv420p',  # 像素格式
            '-preset', 'ultrafast',  # 快速编码
            '-crf', '23',  # 质量设置
            output_path
        ]
        
        logger.info(f"Creating test video: {output_path}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info(f"✅ Test video created successfully: {output_path}")
            # 检查文件大小
            file_size = Path(output_path).stat().st_size
            logger.info(f"📁 File size: {file_size} bytes ({file_size/1024:.1f} KB)")
            return True
        else:
            logger.error(f"❌ ffmpeg failed: {result.stderr}")
            return False
            
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        logger.error(f"❌ ffmpeg not available or failed: {e}")
        return False

def create_color_video(output_path: str, color: str = "blue", duration: int = 5):
    """创建纯色背景的测试视频"""
    try:
        cmd = [
            'ffmpeg', '-y',
            '-f', 'lavfi',
            '-i', f'color=c={color}:size=1280x720:duration={duration}:rate=30',
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-preset', 'ultrafast',
            output_path
        ]
        
        logger.info(f"Creating {color} color video: {output_path}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info(f"✅ Color video created: {output_path}")
            return True
        else:
            logger.error(f"❌ Failed to create color video: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error creating color video: {e}")
        return False

def main():
    """主函数"""
    videos_dir = Path("generated_videos")
    videos_dir.mkdir(exist_ok=True)
    
    # 创建不同类型的测试视频
    test_videos = [
        ("sample.mp4", "testsrc", 5),
        ("blue_sample.mp4", "color", 3),
        ("red_sample.mp4", "color", 3)
    ]
    
    for filename, video_type, duration in test_videos:
        output_path = videos_dir / filename
        
        if video_type == "testsrc":
            success = create_test_video(str(output_path), duration)
        elif video_type == "color":
            color = "blue" if "blue" in filename else "red"
            success = create_color_video(str(output_path), color, duration)
        
        if success:
            print(f"✅ Created: {output_path}")
        else:
            print(f"❌ Failed to create: {output_path}")

if __name__ == "__main__":
    main()