"""
Agent 方案一：使用 langgraph.prebuilt.create_react_agent（最简单方式）
约 30 行代码，展示最快上手路径。
"""

import os
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from tools import TOOLS

# 系统提示词
SYSTEM_PROMPT = """你是一个有用的 AI 助手。你可以使用以下工具：
- get_current_time: 查询当前日期和时间
- calculator: 计算数学表达式
- get_weather: 查询城市天气

请用中文回复用户。在需要时主动调用工具获取信息。"""


def build_agent():
    """构建并返回一个 ReAct Agent（使用 create_react_agent）。"""
    llm = ChatOpenAI(
        model=os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),
        base_url=os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        api_key=os.environ.get("DEEPSEEK_API_KEY", "sk-placeholder"),
        temperature=0.3,
    )

    agent = create_react_agent(
        model=llm,
        tools=TOOLS,
        prompt=SYSTEM_PROMPT,
    )
    return agent
