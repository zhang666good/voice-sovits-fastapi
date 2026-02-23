# 访问多个 MCP 服务器
import asyncio
import os
import sys

# 获取当前文件的目录
current_dir = os.path.dirname(os.path.abspath(__file__))
# 获取项目根目录（向上两级）
project_root = os.path.join(current_dir, '..', '..')
# 添加到 Python 路径
sys.path.insert(0, project_root)
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from core.llm import get_llm

client = MultiServerMCPClient(
    {

        "tavily-mcp": {
            "transport": "streamable_http",  # 基于 HTTP 的远程服务器
            # 确保您在 8000 端口启动了您的天气服务器
            "url": "https://mcp.api-inference.modelscope.net/d9f3fd9e813a4c/mcp",
        }
    }
)

async def get_mcp_tools():
    tools = await client.get_tools()
    return tools

