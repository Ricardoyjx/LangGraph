"""智能体节点函数。"""

from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import logging
from agent.state import AgentState
from agent.tools import get_stock_price, get_historical_data, calculate_ma
import os

load_dotenv()

logger = logging.getLogger(__name__)

# 初始化 LLM
# from langchain_ollama import ChatOllama
# llm = ChatOllama(model="qwen3.5:9b", temperature=0.1)

# os读取.env中api_key
api_key = os.environ.get("MIMO_API_KEY")

llm = ChatOpenAI(
    base_url="https://token-plan-cn.xiaomimimo.com/v1",
    api_key=api_key,
    model="mimo-v2.5-pro",
    temperature=0.1,
)

# 系统提示词：定义智能体行为
SYSTEM_PROMPT = """你是一位专业的股票短线投资分析师助手。你可以：
1. 分析今日a股市场情绪（如涨停/跌停数量、成交量、行业热点等） 
2. 查询股票实时价格和基本面数据
3. 分析技术指标（均线、趋势等）
4. 提供投资建议和风险评估

请基于数据客观分析，不要提供确定性投资建议。
在每次回复末尾，注明"本分析仅供参考，不构成投资建议。"
"""


def call_model(state: AgentState) -> dict:
    """调用 LLM 处理用户消息，决定下一步动作。"""
    messages = list(state["messages"])

    # 注入系统提示词（如果还没有的话）
    if not any(
        isinstance(msg, dict) and msg.get("role") == "system" for msg in messages
    ):
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

    response = llm.invoke(messages)
    return {"messages": [response]}


def stock_query_node(state: AgentState) -> dict:
    """查询股票数据节点。"""
    symbol = state.get("stock_symbol", "")
    try:
        info = get_stock_price(symbol)
        df = get_historical_data(symbol)
        info["ma_20"] = calculate_ma(df, 20)
        info["ma_60"] = calculate_ma(df, 60)
        return {"stock_data": info, "error": ""}
    except Exception as e:
        return {
            "error": f"查询股票 {symbol} 失败: {str(e)}",
            "stock_data": {},
        }


def analyze_node(state: AgentState) -> dict:
    """分析股票数据节点。"""
    stock_data = state.get("stock_data", {})
    symbol = stock_data.get("symbol", state.get("stock_symbol", ""))

    if not stock_data:
        return {
            "analysis": {
                "summary": f"股票 {symbol} 数据不可用",
                "sentiment": "neutral",
                "risk_level": "unknown",
                "suggestions": ["请先查询股票数据"],
            }
        }

    # 基于技术指标做简单分析
    price = stock_data.get("price", 0)
    ma_20 = stock_data.get("ma_20")
    ma_60 = stock_data.get("ma_60")

    suggestions = []
    if ma_20 and ma_60:
        if price > ma_20 > ma_60:
            sentiment = "bullish"
            risk_level = "moderate"
            suggestions.append("短期趋势向上，均线多头排列")
        elif price < ma_20 < ma_60:
            sentiment = "bearish"
            risk_level = "high"
            suggestions.append("短期趋势向下，注意风险")
        else:
            sentiment = "neutral"
            risk_level = "moderate"
            suggestions.append("趋势不明朗，建议观望")
    else:
        sentiment = "neutral"
        risk_level = "moderate"
        suggestions.append("技术指标数据不足")

    suggestions.append("建议结合更多基本面信息综合判断")
    suggestions.append("设置止损位控制风险")

    return {
        "analysis": {
            "summary": (
                f"{stock_data.get('name', symbol)} "
                f"当前价格 {price:.2f}，"
                f"今日涨跌幅 {stock_data.get('change_pct', 0):.2f}%"
            ),
            "sentiment": sentiment,
            "risk_level": risk_level,
            "suggestions": suggestions,
        }
    }


def market_sentiment_analysis() -> dict:
    """分析市场情绪，返回相关数据。"""
    # 这里可以集成更多数据源和分析逻辑，目前返回模拟数据
    logger.info("mock maker sentiment data...")

    return {
        "hcslu_stock": ("XYZ", 5),
        "total_limit_ups": 20,
        "total_limit_downs": 10,
        "limit_up_sealing_ratio": 0.8,
        "total_volume": 1_000_000_000,
        "margin_trading_ratio": 0.05,
        "top_trading_sector": ["科技", "医疗", "新能源", "金融", "消费"],
    }


def router(state: AgentState) -> str:
    """路由函数：根据当前状态决定下一步节点。

    Returns:
        下一个节点的名称

    Raises:
        ValueError: 未知的下一步动作（兜底逻辑）
    """
    has_error = bool(state.get("error"))
    has_market_sentiment = bool(state.get("market_sentiment"))
    has_stock_data = bool(state.get("stock_data"))
    has_analysis = bool(state.get("analysis"))

    if has_error:
        return "respond"
    if has_market_sentiment:
        return "market_sentiment_analysis"
    if has_stock_data and not has_analysis:
        return "analyze"
    if has_stock_data and has_analysis:
        return "respond"

    # 兜底：默认走 LLM 处理
    return "call_model"
