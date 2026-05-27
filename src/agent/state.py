"""股票投资智能体的状态定义。"""

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class StockInfo(TypedDict):
    """单只股票的信息。"""

    symbol: str  # 股票代码
    name: str  # 公司名称
    price: float  # 当前价格
    today_change_pct: float  # 涨跌幅(%)
    volume: int  # 成交量
    market_cap: float  # 市值
    pe_ratio: float | None  # 市盈率
    ma_5: float | None  # 5日均线
    ma_10: float | None  # 10日均线
    ma_20: float | None  # 20日均线
    front_height: float | None  # 前高


class AnalysisResult(TypedDict):
    """分析结果。"""

    summary: str  # 分析摘要
    sentiment: str  # 情绪判断(bullish/bearish/neutral)
    risk_level: str  # 风险等级
    suggestions: list[str]  # 建议列表


class MarketSentiment(TypedDict):
    # highest_consecutive_limit_ups: int  # 最高连板
    hcslu_stock: tuple[str, int]  # 最高连板股票
    total_limit_ups: int  # 总涨停数
    total_limit_downs: int  # 总跌停数
    limit_up_sealing_ratio: float  # 涨停封板率
    total_volume: int  # 总成交量
    margin_trading_ratio: float  # 融资融券余额占总市值的比例
    top_trading_sector: list[str]  # 成交额最大的行业 top5


class AgentState(TypedDict):
    """智能体全局状态。"""

    messages: Annotated[list, add_messages]  # 对话历史（累加）
    market_sentiment: MarketSentiment  # 市场情绪数据
    stock_symbol: str  # 当前查询的股票代码
    stock_data: StockInfo  # 股票数据
    analysis: AnalysisResult  # 分析结果
    error: str  # 错误信息
