import json
import re
from llm_client import LLMClient
from backtest_engine import SimpleBacktestEngine
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data_engine.db_manager import DatabaseManager

class NL2QuantRunner:
    def __init__(self):
        self.llm = LLMClient()
        self.db = DatabaseManager("data/market_data.db")
        
        self.system_prompt = """
你是顶级量化开发工程师。用户的任务是用自然语言描述一个选股或择时逻辑。
你需要将用户的描述转化为能直接运行的 Python 函数代码，用于给 Pandas DataFrame 的 `position` 字段赋权（表示持仓比例，0到1之间）。

注意：
1. 传入给你的参数是 `df`，它是一个按照日期排序的 Pandas DataFrame。
2. `df` 包含的列有: `trade_date`, `open`, `close`, `high`, `low`, `volume`, `pct_change`, `turnover_rate` 等。
3. 请务必返回一个名称叫 `generated_strategy` 的可被直接执行的 Python 函数完整定义。
4. 函数的入参必须只有一个 `df`。
5. 该函数应当通过向量化计算最终为 `df['position']` 赋值。例如全仓买入则为 1.0，空仓为 0.0。
6. 你只能且必须以纯 Python 代码块的方式回复，绝对不要包含任何其它解说文字。你的回复应始终包含在 ```python 和 ``` 之间。

例如，如果用户说“只要今天收盘价高于昨天收盘价就全仓买入，否则清仓”，你应当严格返回：
```python
import numpy as np
def generated_strategy(df):
    df['position'] = np.where(df['close'] > df['close'].shift(1), 1.0, 0.0)
```
"""

    def parse_python_code(self, llm_reply: str) -> str:
        """从不可控的 LLM 返回中强行提取真正的 Python 代码块"""
        pattern = r"```python(.*?)```"
        matches = re.findall(pattern, llm_reply, re.DOTALL)
        if matches:
            return matches[0].strip()
        # 如果模型不够听话没有写 markup
        return llm_reply.strip()

    def run_user_idea(self, symbol: str, natural_language_idea: str):
        # 1. 提取历史数据
        df_hist = self.db.load_daily_data(symbol)
        if df_hist.empty:
            return {"error": f"没有在本地数据库找到股票 {symbol} 的历史数据。请先抓取。"}
            
        print(f"\n[AI 思考中] 正在将用户的投资想法转化为 Python 量化策略...")
        
        # 2. 调用大模型
        reply = self.llm.generate_response(natural_language_idea, system_prompt=self.system_prompt)
        print(f"================ LLM 原始生成的策略 ================")
        print(reply)
        print("====================================================\n")
        
        # 3. 解析并安全执行大模型代码
        python_code = self.parse_python_code(reply)
        
        # 定义一个局部沙盒环境
        import numpy as np
        import pandas as pd
        local_scope = {}
        global_scope = {"np": np, "pd": pd}
        try:
            # 动态执行编译模型生成的 Python 代码以实例化 `generated_strategy` 函数
            exec(python_code, global_scope, local_scope)
            
            if 'generated_strategy' not in local_scope:
                raise ValueError("模型未按照要求生成名为 'generated_strategy' 的函数。")
                
            strategy_func = local_scope['generated_strategy']
            
            # 4. 把生成的策略函数扔进回测沙盒里跑
            engine = SimpleBacktestEngine(df_hist)
            metrics, result_df = engine.run_strategy(strategy_func)
            
            return metrics
            
        except Exception as e:
            return {"error": f"策略代码提取或执行失败: {e}"}

if __name__ == "__main__":
    runner = NL2QuantRunner()
    user_idea = "最近我看一直在跌，我到底应该凭借什么依据来进行买入卖出"
    
    print(f"正在对股票 002969 (嘉美包装) 执行回测...")
    print(f"用户的核心思路: {user_idea}")
    
    metrics = runner.run_user_idea('002969', user_idea)
    print("\n======= 回测结果沙盘推演 =======")
    print(metrics)
