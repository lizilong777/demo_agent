"""
演示工具集合 — 均为自包含实现，无需外部 API。
"""

from datetime import datetime


def get_current_time() -> str:
    """返回当前日期和时间。"""
    now = datetime.now()
    return f"当前时间：{now.strftime('%Y-%m-%d %H:%M:%S')}（星期{_weekday_cn(now.weekday())}）"


def calculator(expression: str) -> str:
    """安全地计算数学表达式。仅支持基本算术运算（+、-、*、/、**、%）。"""
    # 白名单：只允许数字、运算符、空格和括号
    allowed = set("0123456789+-*/().% ")
    if not all(c in allowed for c in expression):
        return f"错误：表达式包含不允许的字符。仅支持：数字、+-*/().%"
    try:
        result = eval(expression, {"__builtins__": {}})
        return f"计算结果：{expression} = {result}"
    except Exception as e:
        return f"计算出错：{e}"


def get_weather(city: str) -> str:
    """模拟查询指定城市的天气（演示用，返回固定数据）。"""
    weather_data = {
        "北京": "晴，25°C，湿度 40%，北风 3 级",
        "上海": "多云，28°C，湿度 65%，东南风 2 级",
        "深圳": "阵雨，30°C，湿度 80%，南风 4 级",
        "杭州": "阴，22°C，湿度 55%，东北风 3 级",
    }
    info = weather_data.get(city, f"{city}：晴间多云，26°C，湿度 50%，微风")
    return f"天气预报 — {info}"


def _weekday_cn(weekday: int) -> str:
    """将 weekday() 返回值（0=周一）转换为中文。"""
    days = ["一", "二", "三", "四", "五", "六", "日"]
    return days[weekday]


# 工具列表（供 Agent 使用）
TOOLS = [get_current_time, calculator, get_weather]
