"""股票投资智能体的状态定义。"""

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class StockInfo(TypedDict):
    """单只股票的信息。"""
    symbol: str                          # 股票代码
    name: str                            # 公司名称
    price: float                         # 当前价格
    change_pct: float                    # 涨跌幅(%)
    volume: int                          # 成交量
    market_cap: float                    # 市值
    pe_ratio: float | None               # 市盈率
    ma_20: float | None                  # 20日均线
    ma_60: float | None                  # 60日均线


class AnalysisResult(TypedDict):
    """分析结果。"""
    summary: str                         # 分析摘要
    sentiment: str                       # 情绪判断(bullish/bearish/neutral)
    risk_level: str                      # 风险等级
    suggestions: list[str]               # 建议列表


class AgentState(TypedDict):
    """智能体全局状态。"""
    messages: Annotated[list, add_messages]    # 对话历史（累加）
    stock_symbol: str                          # 当前查询的股票代码
    stock_data: StockInfo                      # 股票数据
    analysis: AnalysisResult                   # 分析结果
    error: str                                 # 错误信息
