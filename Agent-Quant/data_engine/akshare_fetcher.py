import akshare as ak
import pandas as pd
from datetime import datetime
import os

def fetch_historcial_daily_data(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    抓取某只A股的历史日线数据。
    Args:
        symbol: 股票代码 (例如: "600519")
        start_date: 开始日期 (例如: "20200101")
        end_date: 结束日期 (例如: "20240101")
    """
    print(f"正在抓取 {symbol} 从 {start_date} 到 {end_date} 的日线数据...")
    try:
        # 使用 akshare 获取A股日线数据 (前复权)
        # akshare 前复权参数为 qfq
        stock_zh_a_hist_df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust="qfq")
        print(f"成功抓取 {len(stock_zh_a_hist_df)} 条数据。")
        return stock_zh_a_hist_df
    except Exception as e:
        print(f"抓取失败: {e}")
        return pd.DataFrame()

def fetch_etf_daily_data(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    抓取某只A股ETF的历史日线数据。
    """
    print(f"正在抓取 ETF {symbol} 从 {start_date} 到 {end_date} 的日线数据...")
    try:
        # 使用 akshare 获取A股ETF日线数据 (前复权)
        etf_hist_df = ak.fund_etf_hist_em(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust="qfq")
        print(f"成功抓取 {len(etf_hist_df)} 条数据。")
        return etf_hist_df
    except Exception as e:
        print(f"抓取失败: {e}")
        return pd.DataFrame()

def fetch_market_spot() -> pd.DataFrame:
    """
    获取A股当前所有股票的市场行情数据。
    """
    print(f"正在抓取A股日内全市场行情数据...")
    try:
        market_spot_df = ak.stock_zh_a_spot_em()
        print(f"成功抓取 {len(market_spot_df)} 只股票的数据。")
        return market_spot_df
    except Exception as e:
        print(f"抓取行情数据失败: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    # 目标：获取 513980 ETF 数据
    target_symbol = "513980"
    df_etf = fetch_etf_daily_data(target_symbol, "20240101", datetime.today().strftime("%Y%m%d"))
    
    if not df_etf.empty:
        print(f"\n{target_symbol} 近期数据示例:")
        print(df_etf.head())
        
        # 建立数据存储目录
        os.makedirs("data", exist_ok=True)
        # 将数据保存到CSV
        df_etf.to_csv(f"data/{target_symbol}.csv", index=False)
        print(f"\n数据已保存到 data/{target_symbol}.csv")
    
    # 测试获取全市场行情
    # df_spot = fetch_market_spot()

