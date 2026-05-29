"""股票数据查询工具。"""

from dotenv import load_dotenv
import pandas as pd
import tushare as ts
import time
import os


def get_stock_daily(symbol: str) -> dict:
    """获取股票实时价格信息。

    Args:
        symbol: 股票代码，如 "AAPL" 或 "0700.HK"

    Returns:
        包含价格信息的字典

    Raises:
        ValueError: 股票代码无效或查询失败
    """
    load_dotenv()
    ts_token = os.environ.get("TS_TOKEN")
    pro = ts.pro_api(ts_token)

    # 获取当前时间格式化为 YYYYMMDD
    today = time.strftime("%Y%m%d")

    df = pro.daily(ts_code="002015.SZ", start_date=today, end_date=today)

    if df is None or df.empty:
        print("获取股票数据失败，请检查Token、股票代码格式或积分权限！")

    return {
        "股票代码": symbol.upper(),
        # "股票名称": stock_info["name"],
        "收盘价": float(df.get("close").iloc[-1]),
        "涨跌额": float(df.get("change", 0.0).iloc[-1]),
        "涨跌幅": f"{float(df.get('pct_chg', 0.0).iloc[-1]):.2f}%",
        "成交额（万手）": f"{int(df.get("vol", 0).iloc[-1])/10000:.2f}",
        "成交量(亿元)": f"{float(df.get("amount", 0.0).iloc[-1])/100000:.2f}",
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
        result = get_stock_daily("002015")
        print(result)
    except ValueError as e:
        print(f"错误: {e}")
