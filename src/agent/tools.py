"""股票数据查询工具。"""

from dotenv import load_dotenv
import pandas as pd
import tushare as ts
import akshare as ak
import time
import os

load_dotenv()
ts_token = os.environ.get("TS_TOKEN")


def get_stock_daily(symbol: str) -> dict:
    """获取股票实时价格信息。

    Args:
        symbol: 股票代码，如 "002015"

    Returns:
        包含价格信息的字典

    Raises:
        ValueError: 股票代码无效或查询失败
    """

    pro = ts.pro_api(ts_token)

    # 获取当前时间格式化为 YYYYMMDD
    today = time.strftime("%Y%m%d")

    # 拼接 tushare 格式的股票代码（6位数字 + 后缀）
    code = symbol.strip()
    if code.startswith("6"):
        ts_code = f"{code}.SH"
    else:
        ts_code = f"{code}.SZ"

    df = pro.daily(ts_code=ts_code, start_date=today, end_date=today)

    if df is None or df.empty:
        raise ValueError(
            f"获取股票数据失败，请检查Token、股票代码格式或积分权限！股票代码: {ts_code}"
        )

    close_series = df.get("close")
    if close_series is None:
        raise ValueError(f"返回数据中缺少 'close' 字段，股票代码: {ts_code}")

    return {
        "股票代码": symbol.upper(),
        "收盘价": float(close_series.iloc[-1]),
        "涨跌额": float(df["change"].iloc[-1]) if "change" in df.columns else 0.0,
        "涨跌幅": (
            f"{float(df['pct_chg'].iloc[-1]):.2f}%"
            if "pct_chg" in df.columns
            else "N/A"
        ),
        "成交额（万手）": (
            f"{int(df['vol'].iloc[-1])/10000:.2f}" if "vol" in df.columns else "N/A"
        ),
        "成交量(亿元)": (
            f"{float(df['amount'].iloc[-1])/100000:.2f}"
            if "amount" in df.columns
            else "N/A"
        ),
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


def get_all_stocks() -> list[dict]:
    """获取所有 A 股股票列表，并保存为 CSV 文件。

    通过 akshare 获取 A 股全量股票代码和名称，保存至 static/all_stocks.csv。

    Returns:
        包含所有股票代码和名称的列表
    """
    try:
        stock_list = ak.stock_zh_a_spot()
        if stock_list is None or stock_list.empty:
            raise ValueError("获取股票列表失败，请检查网络连接")

        result = [
            {"symbol": row["代码"], "name": row["名称"], "最新价": row["最新价"]}
            for _, row in stock_list.iterrows()
        ]

        # 保存为 CSV 文件,文件名带日期戳
        df = pd.DataFrame(result)
        csv_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "..",
            "static",
            f"all_stocks_{time.strftime('%Y-%m-%d')}.csv",
        )
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"股票列表已保存至: {os.path.abspath(csv_path)}，共 {len(result)} 只股票")

        return result
    except Exception as e:
        print(f"获取股票列表异常: {e}")
        raise


if __name__ == "__main__":

    try:
        result = get_all_stocks()
        print(result[:5])
    except ValueError as e:
        print(f"错误: {e}")
