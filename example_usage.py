"""
智谱视频生成使用示例
"""

import asyncio
from zhipu_client import ZhipuVideoClient

async def main():
    """主函数"""
    # 初始化客户端
    client = ZhipuVideoClient()
    
    # 示例1: 快速生成视频
    print("示例1: 生成一个简单的视频")
    result = await client.generate_video(
        prompt="一只橙色的小猫在阳光下睡觉",
        style="photorealistic"
    )
    
    if result["success"]:
        print(f"✅ 视频生成成功!")
        print(f"   视频路径: {result['videoUrl']}")
        print(f"   任务ID: {result.get('task_id', 'N/A')}")
        print(f"   时长: {result['duration']}秒")
    else:
        print(f"❌ 视频生成失败: {result['error']}")
    
    print("\n" + "="*50 + "\n")
    
    # 示例2: 分步骤生成视频
    print("示例2: 分步骤生成视频")
    
    # 步骤1: 提交任务
    submit_result = client.submit_video_generation("一朵红色玫瑰花在微风中摇摆")
    
    if submit_result["success"]:
        task_id = submit_result["task_id"]
        print(f"✅ 任务提交成功，任务ID: {task_id}")
        
        # 步骤2: 查询任务状态
        print("正在查询任务状态...")
        status_result = client.get_video_result(task_id)
        
        if status_result["success"]:
            print(f"📊 任务状态: {status_result['task_status']}")
        else:
            print(f"❌ 查询失败: {status_result['error']}")
    else:
        print(f"❌ 任务提交失败: {submit_result['error']}")

if __name__ == "__main__":
    asyncio.run(main())