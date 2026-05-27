"""股票数据查询工具。"""

import pandas as pd
import yfinance as yf


def get_stock_price(symbol: str) -> dict:
    """获取股票实时价格信息。

    Args:
        symbol: 股票代码，如 "AAPL" 或 "0700.HK"

    Returns:
        包含价格信息的字典

    Raises:
        ValueError: 股票代码无效或查询失败
    """
    ticker = yf.Ticker(symbol)
    info = ticker.info

    if not info or "regularMarketPrice" not in info:
        raise ValueError(f"未能获取股票 {symbol} 的数据")

    return {
        "symbol": symbol.upper(),
        "name": info.get("longName", info.get("shortName", symbol)),
        "price": info.get("regularMarketPrice", 0.0),
        "change_pct": info.get("regularMarketChangePercent", 0.0) * 100,
        "volume": info.get("regularMarketVolume", 0),
        "market_cap": info.get("marketCap", 0.0),
        "pe_ratio": info.get("trailingPE", info.get("forwardPE", None)),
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
