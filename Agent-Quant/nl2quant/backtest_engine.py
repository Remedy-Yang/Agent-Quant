import pandas as pd
import numpy as np

class SimpleBacktestEngine:
    def __init__(self, df: pd.DataFrame, initial_capital: float = 100000.0):
        """
        初始化轻量级回测沙盒
        Args:
            df: 必须包含 'trade_date', 'open', 'close', 'high', 'low', 'volume' 字段的历史数据
            initial_capital: 初始本金
        """
        self.df = df.copy()
        # 确保按时间升序
        self.df = self.df.sort_values(by='trade_date').reset_index(drop=True)
        self.initial_capital = initial_capital
        
        # 将在 run_strategy 中计算出每天的 'position' (持仓比例，0~1)
        self.df['position'] = 0.0

    def calculate_metrics(self):
        """计算回测指标"""
        # 计算持仓当天的收益率 (用第二天开盘价买入/卖出的滑点忽略，这里用收盘价近似计算作为轻量演示)
        self.df['daily_pct_change'] = self.df['close'].pct_change()
        
        # 策略收益 = 昨日持仓比例 * 股票今日自身涨跌幅
        self.df['strategy_returns'] = self.df['position'].shift(1) * self.df['daily_pct_change']
        self.df['strategy_returns'] = self.df['strategy_returns'].fillna(0)
        
        # 资金净值曲线
        self.df['equity_curve'] = self.initial_capital * (1 + self.df['strategy_returns']).cumprod()
        self.df['benchmark_curve'] = self.initial_capital * (1 + self.df['daily_pct_change'].fillna(0)).cumprod()
        
        # 核心指标
        total_return = (self.df['equity_curve'].iloc[-1] / self.initial_capital) - 1
        benchmark_return = (self.df['benchmark_curve'].iloc[-1] / self.initial_capital) - 1
        
        win_days = len(self.df[self.df['strategy_returns'] > 0])
        total_trade_days = len(self.df[self.df['strategy_returns'] != 0])
        win_rate = win_days / total_trade_days if total_trade_days > 0 else 0
        
        return {
            "total_return_pct": round(total_return * 100, 2),
            "benchmark_return_pct": round(benchmark_return * 100, 2),
            "win_rate_pct": round(win_rate * 100, 2)
        }

    def run_strategy(self, strategy_func):
        """
        核心运行逻辑
        strategy_func: 外界传入的一个函数/代码块，用于计算和填充 self.df['position']
        """
        try:
            # 将 df 引用传给用户的策略函数
            strategy_func(self.df)
            
            # 策略执行后，计算评价指标
            metrics = self.calculate_metrics()
            return metrics, self.df
        except Exception as e:
            return {"error": str(e)}, pd.DataFrame()

if __name__ == "__main__":
    # 建立一条假数据测试引擎
    dates = pd.date_range(start="2024-01-01", periods=10)
    prices = [10, 11, 10.5, 12, 13, 12.5, 14, 15, 14.5, 16]
    test_df = pd.DataFrame({"trade_date": dates, "close": prices})
    
    engine = SimpleBacktestEngine(test_df)
    
    # 模拟一个脑残策略：只在价格是偶数的时候满仓持有
    def my_strategy(df):
        df['position'] = np.where(df['close'].shift(1) % 2 == 0, 1.0, 0.0)
        
    metrics, res_df = engine.run_strategy(my_strategy)
    print("沙盒引擎跑通测试指标:")
    print(metrics)
