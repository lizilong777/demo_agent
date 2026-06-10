"""
Agent 方案二：手动使用 StateGraph + ToolNode 构建（展示内部原理）
约 60 行代码，清晰展示节点、条件边和状态管理。
"""

import os
from typing import Literal
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import MessagesState
from langgraph.prebuilt import ToolNode
from tools import TOOLS

SYSTEM_PROMPT = """你是一个有用的 AI 助手。你可以使用以下工具：
- get_current_time: 查询当前日期和时间
- calculator: 计算数学表达式
- get_weather: 查询城市天气

请用中文回复用户。在需要时主动调用工具获取信息。"""


def build_agent():
    """手动构建一个 ReAct Agent 图，返回编译后的 graph。"""

    llm = ChatOpenAI(
        model=os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),
        base_url=os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        api_key=os.environ.get("DEEPSEEK_API_KEY", "sk-placeholder"),
        temperature=0.3,
    ).bind_tools(TOOLS)

    # ========== 节点定义 ==========

    def call_model(state: MessagesState) -> dict:
        """调用 LLM，将系统提示词 + 历史消息传入。"""
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
        response = llm.invoke(messages)
        return {"messages": [response]}

    # ========== 路由函数 ==========

    def should_continue(state: MessagesState) -> Literal["tools", "__end__"]:
        """判断下一步：如果 LLM 要求调用工具则走 tools 节点，否则结束。"""
        last_message = state["messages"][-1]
        if isinstance(last_message, AIMessage) and last_message.tool_calls:
            return "tools"
        return "__end__"

    # ========== 构建图 ==========

    workflow = StateGraph(MessagesState)

    # 添加节点
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", ToolNode(TOOLS))

    # 设置入口
    workflow.set_entry_point("agent")

    # 条件边：agent 之后 → tools 或 __end__
    workflow.add_conditional_edges("agent", should_continue)

    # 普通边：tools 之后 → 回到 agent
    workflow.add_edge("tools", "agent")

    return workflow.compile()
