# AI Quick Clip Generator - MCP Server

基于智谱清言API的视频生成MCP服务器，支持文本到视频的生成功能。

## 🚀 功能特性

- ✅ 智谱CogVideoX-3视频生成
- ✅ 异步任务处理
- ✅ 多种视频风格支持
- ✅ 智能备用方案
- ✅ MCP服务器集成
- ✅ Web界面支持

## 📁 项目结构

```
├── main.py                 # MCP服务器主文件
├── zhipu_client.py         # 智谱API客户端
├── config.json             # 配置文件
├── web_server.py           # Web服务器
├── index.html              # Web界面
├── script.js               # 前端脚本
├── example_usage.py        # 使用示例
├── create_valid_video.py   # 视频生成工具
├── ZHIPU_VIDEO_API.md      # API使用文档
└── generated_videos/       # 生成的视频文件
```

## ⚙️ 配置

在 `config.json` 中设置你的智谱API密钥：

```json
{
    "api_keys": {
        "zhipu": "你的智谱API密钥"
    },
    "ai": {
        "video_models": {
            "zhipu": "cogvideox-3"
        }
    }
}
```

## 🎯 使用方法

### 1. MCP服务器
```bash
python main.py
```
## MCP配置
{
    "mcpServers": {
      "mcp-aivideo-generator": {
      "disabled": false,
      "timeout": 60,
      "type": "sse",
      "url": "http://127.0.0.1:8000/sse"
    }
    }
}

### 2. Web界面
```bash
python web_server.py
```

### 3. 直接调用
```python
from zhipu_client import ZhipuVideoClient
import asyncio

client = ZhipuVideoClient()
result = await client.generate_video_with_fallback("小猫玩耍", "photorealistic")
```

## 🛠️ MCP工具

- `generate_video`: 完整视频生成流程
- `submit_video_task`: 提交异步任务
- `get_video_task_result`: 查询任务状态
- `get_video_history`: 获取历史记录

## 📝 支持的视频风格

- `photorealistic`: 写实风格
- `cinematic`: 电影风格
- `anime`: 动漫风格
- `claymation`: 粘土动画风格

## 🔧 故障排除

如果智谱API不可用，系统会自动使用备用方案生成测试视频文件。

详细使用说明请参考 `ZHIPU_VIDEO_API.md`。