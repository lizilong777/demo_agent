"""
CLI 入口 — 交互式对话循环，展示 ReAct 推理过程。
用法：
    python main.py prebuilt   # 使用 create_react_agent 方案
    python main.py custom     # 使用手动 StateGraph 方案
"""

import sys
from pathlib import Path

# 优先从项目根目录的 .env 文件加载配置
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env")

from langchain_core.messages import HumanMessage, AIMessage

from agent_prebuilt import build_agent as build_prebuilt
from agent_custom import build_agent as build_custom


def run(agent, agent_name: str):
    """交互式对话循环，展示 Agent 思考和工具调用过程。"""
    print(f"\n{'='*50}")
    print(f"  LangGraph Agent ({agent_name})")
    print(f"  模型: DeepSeek V4 Pro | 工具: 时间/计算器/天气")
    print(f"  输入 'quit' 或 'exit' 退出")
    print(f"{'='*50}\n")

    config = {"configurable": {"thread_id": "1"}}

    while True:
        try:
            user_input = input("\n你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break

        if user_input.lower() in ("quit", "exit"):
            print("再见！")
            break

        if not user_input:
            continue

        # 流式执行，展示每一步的 ReAct 过程
        for chunk in agent.stream(
            {"messages": [HumanMessage(content=user_input)]},
            config=config,
            stream_mode="updates",
        ):
            for node_name, update in chunk.items():
                if node_name == "agent":
                    msg = update["messages"][0]
                    if isinstance(msg, AIMessage):
                        if msg.tool_calls:
                            print(f"\n  🤔 调用工具:", end=" ")
                            for tc in msg.tool_calls:
                                print(f"[{tc['name']}]", end=" ")
                            print()
                        elif msg.content:
                            print(f"\nAgent: {msg.content}")
                elif node_name == "tools":
                    print(f"  🔧 工具结果:", end=" ")
                    for msg in update["messages"]:
                        print(f"{msg.content[:80]}...")
        print()


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("prebuilt", "custom"):
        print("用法: python main.py <prebuilt|custom>")
        print("  prebuilt  — 使用 create_react_agent（最简单）")
        print("  custom    — 使用手动 StateGraph（展示内部原理）")
        sys.exit(1)

    mode = sys.argv[1]

    if mode == "prebuilt":
        agent = build_prebuilt()
    else:
        agent = build_custom()

    run(agent, mode)


if __name__ == "__main__":
    main()
