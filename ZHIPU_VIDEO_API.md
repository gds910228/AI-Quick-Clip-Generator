# 智谱视频生成API使用指南

本项目集成了智谱清言的视频生成API，支持基于文本描述生成高质量视频。

## 功能特性

- ✅ 异步视频生成
- ✅ 多种视频风格支持
- ✅ 任务状态轮询
- ✅ 自动视频下载和保存
- ✅ 备用方案支持

## API配置

### 1. 配置API密钥

在 `config.json` 中设置你的智谱API密钥：

```json
{
    "api_keys": {
        "zhipu": "你的智谱API密钥"
    },
    "ai": {
        "video_models": {
            "zhipu": "cogvideox"
        }
    }
}
```

### 2. 支持的视频风格

- `photorealistic`: 写实风格
- `cinematic`: 电影风格  
- `anime`: 动漫风格
- `claymation`: 粘土动画风格

## 使用方法

### 方法1: 完整视频生成流程

```python
from zhipu_client import ZhipuVideoClient
import asyncio

async def generate_video():
    client = ZhipuVideoClient()
    
    result = await client.generate_video(
        prompt="一只可爱的小猫在花园里玩耍",
        style="photorealistic"
    )
    
    if result["success"]:
        print(f"视频生成成功: {result['videoUrl']}")
    else:
        print(f"生成失败: {result['error']}")

asyncio.run(generate_video())
```

### 方法2: 分步骤操作

```python
from zhipu_client import ZhipuVideoClient

client = ZhipuVideoClient()

# 1. 提交视频生成任务
submit_result = client.submit_video_generation("美丽的日落景色")
if submit_result["success"]:
    task_id = submit_result["task_id"]
    
    # 2. 查询任务状态
    status_result = client.get_video_result(task_id)
    print(f"任务状态: {status_result['task_status']}")
```

### 方法3: 使用MCP工具

```python
# 通过MCP服务器调用
from main import generate_video, submit_video_task, get_video_task_result

# 直接生成视频
result = generate_video("一朵红玫瑰在微风中摇摆", "cinematic")

# 或者分步骤操作
task_result = submit_video_task("海浪拍打岸边", "photorealistic")
if task_result["success"]:
    status = get_video_task_result(task_result["task_id"])
```

## API接口说明

### 智谱视频生成API端点

- **提交任务**: `POST /api/paas/v4/videos/generations`
- **查询结果**: `GET /api/paas/v4/async-result/{task_id}`

### 请求格式

```json
{
    "model": "cogvideox",
    "prompt": "视频描述文本"
}
```

### 响应格式

成功提交任务：
```json
{
    "id": "任务ID",
    "status": "submitted"
}
```

任务完成：
```json
{
    "task_status": "SUCCESS",
    "video_result": [
        {
            "url": "视频下载链接"
        }
    ]
}
```

## 错误处理

系统包含完善的错误处理机制：

1. **API调用失败**: 自动使用备用视频生成方案
2. **网络超时**: 支持重试和超时设置
3. **任务失败**: 返回详细错误信息
4. **下载失败**: 提供错误日志和恢复建议

## 测试

运行测试脚本验证功能：

```bash
python test_zhipu_video.py
```

运行使用示例：

```bash
python example_usage.py
```

## 注意事项

1. 视频生成是异步过程，通常需要几分钟时间
2. 确保有足够的磁盘空间存储生成的视频文件
3. API有调用频率限制，请合理使用
4. 生成的视频文件保存在 `generated_videos/` 目录下

## 故障排除

### 常见问题

1. **API密钥无效**
   - 检查 `config.json` 中的密钥是否正确
   - 确认密钥有视频生成权限

2. **任务提交失败**
   - 检查网络连接
   - 验证prompt格式是否正确

3. **视频下载失败**
   - 检查磁盘空间
   - 确认网络稳定性

### 日志查看

系统会输出详细的日志信息，帮助诊断问题：

```python
import logging
logging.basicConfig(level=logging.INFO)
```

## 更新日志

- v1.0.0: 初始版本，支持基础视频生成
- v1.1.0: 添加异步任务支持
- v1.2.0: 集成智谱CogVideoX模型