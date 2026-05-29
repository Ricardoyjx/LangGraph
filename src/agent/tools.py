"""股票数据查询工具。"""

import pandas as pd
import akshare as ak
import yfinance as yf
import time
import requests

from typing import Optional


def get_stock_price(symbol: str) -> dict:
    """获取股票实时价格信息。

    Args:
        symbol: 股票代码，如 "AAPL" 或 "0700.HK"

    Returns:
        包含价格信息的字典

    Raises:
        ValueError: 股票代码无效或查询失败
    """
    # 获取当前时间格式化为 YYYYMMDD
    today = time.strftime("%Y%m%d")

    try:
        # 尝试获取数据
        df = ak.stock_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=today,
            end_date=today,
            adjust="",
            timeout=10,  # 设置超时时间
        )

    except Exception as e:
        raise ValueError(f"获取股票数据时发生未知错误: {e}")

    if df.empty:
        raise ValueError(
            f"未能获取股票 {symbol} 的数据，可能原因：\n1. 股票代码不正确\n2. 当天没有交易数据\n3. 股票已停牌"
        )

    # 取第一行数据（最新一天的数据）
    row = df.iloc[0]
    return {
        "symbol": symbol.upper(),
        # "name": row.get("longName", row.get("shortName", symbol)),
        "price": row.get("收盘"),
        "change_pct": row.get("涨跌幅", 0.0) * 100,
        "volume": row.get("成交量", 0),
        "market_cap": row.get("marketCap", 0.0),
        "pe_ratio": row.get("trailingPE", row.get("forwardPE", None)),
    }


def get_historical_data(symbol: str, period: str = "3mo") -> pd.DataFrame:
    """获取股票历史行情数据。

    Args:
        symbol: 股票代码
        period: 时间范围，如 "1mo", "3mo", "6mo", "1y", "5y"

    Returns:
        包含 OHLCV 数据的 DataFrame
    """
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period)
    return df


def calculate_ma(df: pd.DataFrame, window: int) -> float | None:
    """计算移动平均线。

    Args:
        df: 历史行情 DataFrame
        window: 窗口天数

    Returns:
        最新移动平均值，数据不足时返回 None
    """
    if df.empty or len(df) < window:
        return None
    ma = df["Close"].rolling(window=window).mean()
    return float(ma.iloc[-1])


def search_stock(query: str) -> list[dict]:
    """搜索股票代码。

    Args:
        query: 搜索关键词（公司名称或代码）

    Returns:
        匹配的股票列表
    """
    ticker = yf.Ticker(query)
    info = ticker.info
    if info and "regularMarketPrice" in info:
        return [
            {
                "symbol": query.upper(),
                "name": info.get("longName", info.get("shortName", query)),
            }
        ]
    return []


if __name__ == "__main__":

    try:
        result = get_stock_price("002015")
        print(result)
    except ValueError as e:
        print(f"错误: {e}")
