"""股票数据查询工具。"""

import pandas as pd
import akshare as ak
import time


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

    df = ak.stock_zh_a_hist(
        symbol=symbol,
        period="daily",
        start_date=today,
        end_date=today,
        adjust="",
        timeout=None,
    )
    """temp_df.columns = [
        "日期",
        "开盘",
        "收盘",
        "最高",
        "最低",
        "成交量",
        "成交额",
        "振幅",
        "涨跌幅",
        "涨跌额",
        "换手率",
        "股票代码",
    ]"""

    if df["收盘"].empty:
        raise ValueError(f"未能获取股票 {symbol} 的数据")

    return {
        "symbol": symbol.upper(),
        "price": df.get("收盘", 0.0).iloc[-1],
        "change_pct": df.get("涨跌幅", 0.0).iloc[-1] * 100,
        "volume": df.get("成交量", 0).iloc[-1],
        "market_cap": df.get("marketCap", 0.0).iloc[-1],
        "pe_ratio": df.get("trailingPE", df.get("forwardPE", None)),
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
    import os

    result = get_stock_price("002015")
    print(result)
