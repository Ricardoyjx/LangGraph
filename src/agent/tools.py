"""股票数据查询工具。"""

from dotenv import load_dotenv
import pandas as pd
import tushare as ts
import akshare as ak
import time, re, os, logging, glob
from datetime import datetime, timedelta

load_dotenv()
ts_token = os.environ.get("TS_TOKEN")
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)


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

    df = pro.daily(symbol="002015.SZ", start_date=today, end_date=today)

    if df is None or df.empty:
        logger.error(
            f"获取股票数据失败，请检查Token、股票代码格式或积分权限！股票代码: {symbol}"
        )
        raise ValueError(
            f"获取股票数据失败，请检查Token、股票代码格式或积分权限！股票代码: {symbol}"
        )

    return {
        "股票代码": symbol.upper(),
        "收盘价": float(df.get("close").iloc[-1]),  # "股票名称": stock_info["name"],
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
    pass


def calculate_ma(df: pd.DataFrame, window: int) -> float | None:
    """计算移动平均线。

    Args:
        df: 历史行情 DataFrame
        window: 窗口天数

    Returns:
        最新移动平均值，数据不足时返回 None
    """
    pass


def search_stock(query: str) -> list[dict]:
    """搜索股票代码。

    Args:
        query: 搜索关键词（公司名称或代码）

    Returns:
        匹配的股票列表
    """
    pass


def daily_update_all_stocks():
    # 读取static文件夹下是否有all_stocks开头的文件

    static_dir = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "static")
    )

    # 2. 计算“最近的一个交易日” (逻辑：如果是周一到周五，就是今天；如果是周末，则回退到上一个周五)
    today = datetime.now().date()
    if today.weekday() == 5:  # 星期六 (weekday() 返回 5)
        last_trade_date = today - timedelta(days=1)
    elif today.weekday() == 6:  # 星期日 (weekday() 返回 6)
        last_trade_date = today - timedelta(days=2)
    else:  # 周一到周五
        last_trade_date = today

    last_trade_date_str = last_trade_date.strftime("%Y-%m-%d")
    logger.info(f"目标交易日日期: {last_trade_date_str}")

    # 3. 查找 static 文件夹下是否有 all_stocks 开头的文件
    pattern = os.path.join(static_dir, "all_stocks*")
    matching_files = glob.glob(pattern)

    if not os.path.exists(static_dir):
        logger.info(f"静态文件夹不存在，正在创建: {static_dir}")
        # 在这里直接调用你的查询函数，例如：fetch_all_stocks()
    else:
        # 4. 如果有文件，检查文件名的日期是否是最近的一个交易日
        # 假设文件名格式严格为 all_stocks_2026-05-29.csv
        date_pattern = re.compile(r"all_stocks_(\d{4}-\d{2}-\d{2})\.csv")

        is_up_to_date = False
        for file_path in matching_files:
            file_name = os.path.basename(file_path)
            match = date_pattern.search(file_name)
            if match:
                file_date_str = match.group(1)
                # 只要有一个文件的日期匹配最近交易日，就认为数据是最新的
                if file_date_str == last_trade_date_str:
                    logger.info(f"发现最新数据文件：{file_name}，无需更新。")
                    is_up_to_date = True
                    break

        # 5. 如果没有找到日期匹配的文件，说明数据过期或缺失，需要更新
        if not is_up_to_date:
            logger.info("未找到日期匹配的最新文件，准备调用查询所有股票的函数...")
            # 在这里调用你的查询函数，例如：fetch_all_stocks()


def get_stocks_mapping():
    """获取所有 A 股股票列表，并保存为 CSV 文件。
    通过 akshare 获取 A 股全量股票代码和名称，保存至 static/stocks_mapping.csv。
    Returns:
        包含所有股票代码和名称的列表
    """
    # 1. 查找 static 文件夹下是否有 stocks_mapping 文件
    static_dir = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "static")
    )
    pattern = os.path.join(static_dir, "stocks_mapping.csv")
    # 如果存在则直接读取 不存在调用save_all_stocks()函数获取数据并保存
    if os.path.exists(pattern):
        logger.info(f"找到股票映射文件: {pattern}，正在读取...")
        df = pd.read_csv(pattern)
        return df.to_dict(orient="records")
    else:
        logger.info("未找到股票映射文件，正在获取并保存...")
        save_all_stocks()
        df = pd.read_csv(pattern)
        return df.to_dict(orient="records")


def save_all_stocks():
    """获取所有 A 股股票列表，并保存为 CSV 文件。
    通过 akshare 获取 A 股全量股票代码和名称，保存至 static/all_stocks.csv。
    Returns:
        包含所有股票代码和名称的列表
    """
    try:
        # 通过 akshare 获取 A 股全量股票代码和名称，保存至 data/all_stocks.csv。
        stock_list = ak.stock_info_a_code_name()
        if stock_list is None or stock_list.empty:
            raise ValueError("获取股票列表失败，请检查网络连接")

        result = [
            {
                "symbol": row["code"],
                "name": row["name"],
            }
            for _, row in stock_list.iterrows()
        ]

        # 保存为 CSV 文件,文件名带日期戳
        df = pd.DataFrame(result)
        csv_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "..",
            "static",
            f"stocks_mapping.csv",
        )
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"股票列表已保存至: {os.path.abspath(csv_path)}，共 {len(result)} 只股票")
    except Exception as e:
        print(f"获取股票列表异常: {e}")
        raise


if __name__ == "__main__":

    get_stocks_mapping()
