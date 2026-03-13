import sys
import os
import io

# 强制终端输出支持 UTF-8 (防止大模型生成的 Emoji 导致 gbk 编码报错)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from data_engine.news_fetcher import NewsFetcher
from agents.base_agent import MacroAgent, SentimentAgent, StockAgent, ChiefAgent
from t0_engine import T0Engine
import re
import akshare as ak

def run_daily_committee(target_symbol="513980", override_amount=None, override_cost=None, override_cash=None, return_json=False):
    fetcher = NewsFetcher()
    
    print("\n======= [AI 投研晨会 / 复盘会 开始] =======")
    
    # 1. 抓取所需资料
    print("\n>>> 正在为团队准备研报素材...")
    macro_news = fetcher.get_macro_news()
    # 暂时将宏观新闻当作市场全览代入
    market_news = fetcher.get_macro_news(num_news=5) 
    stock_news = fetcher.get_stock_news(target_symbol)
    
    # 2. 实例化团队成员
    macro_agent = MacroAgent()
    sentiment_agent = SentimentAgent()
    stock_agent = StockAgent()
    chief = ChiefAgent()
    
    # 3. 各司其职，开始写小报告
    print("\n>>> 各部门正在并行出具研报 (LLM 思考中)...\n")
    macro_prompt = f"【当前研究目标】：{target_symbol}\n【近期宏观新闻】：\n{macro_news}"
    sentiment_prompt = f"【当前研究目标】：{target_symbol}\n【近期市场情绪新闻】：\n{market_news}"
    stock_prompt = f"【当前研究目标】：{target_symbol}\n【目标标的专有动态】：\n{stock_news}"
    
    macro_report = macro_agent.analyze(macro_prompt)
    sentiment_report = sentiment_agent.analyze(sentiment_prompt)
    stock_report = stock_agent.analyze(stock_prompt)
    
    # 4. 汇总给首席官做最终决策
    print("\n>>> 首席投资组合经理正在汇总多方视角，撰写《开盘定调策略单》...")
    chief_info_to_read = f"""
    【下属:宏观分部的报告】
    {macro_report}
    
    【下属:情绪分部的观察】
    {sentiment_report}
    
    【下属:对目标票 {target_symbol} 的个股调研】
    {stock_report}
    """
    
    final_decision = chief.analyze(chief_info_to_read)
    
    print("\n================ 《AI 投研最终决策简报》 ================")
    print(final_decision)
    print("======================================================")
    
    # 5. 解析 CIO 给出的量化打分，并驱动 T+0 引擎生成交易做T网格
    score_match = re.search(r'AI_SCORE:\s*([-\d\.]+)', final_decision)
    agent_score = 0.0
    if score_match:
        try:
            agent_score = float(score_match.group(1))
        except:
            pass
            
    # 获取当天的实时市价、开盘价、昨收价 (使用日线历史接口，极其准确且格式稳定)
    # 日线列顺序通常为 ['日期', '开盘', '收盘', '最高', '最低', ...]
    try:
        current_price = 0.650 
        today_open = 0.645
        yesterday_close = 0.640
        
        df = None
        is_etf = False
        # 1. 尝试作为 ETF 抓取历史日线
        try:
            df = ak.fund_etf_hist_em(symbol=target_symbol, period="daily")
            is_etf = True
        except:
            # 2. 如果失败，尝试作为 A 股个股抓取
            try:
                df = ak.stock_zh_a_hist(symbol=target_symbol, period="daily")
                is_etf = False
            except:
                pass
                
        if df is not None and len(df) >= 2:
            # 取最后一根 K 线（今天）
            today_row = df.iloc[-1]
            # 取倒数第二根 K 线（昨天）
            yest_row = df.iloc[-2]
            
            # 由于 ETF 和 A 股因为 AKShare 中文乱码，列的顺序不同：
            # ETF 列 [0]日期 [1]开盘 [2]收盘...
            # A股 列 [0]日期 [1]股票代码 [2]开盘 [3]收盘...
            if is_etf:
                idx_open, idx_close = 1, 2
            else:
                idx_open, idx_close = 2, 3
                
            today_open = float(today_row.iloc[idx_open])
            current_price = float(today_row.iloc[idx_close]) 
            yesterday_close = float(yest_row.iloc[idx_close])
            
    except Exception as e:
        print(f"价格拉取遇到问题，启用保底机制: {e}")
        pass
        
    print("\n\n>>> 投研会得出结论，正在将 AI 情绪分转交《T+0 高频做T量化引擎》...")
    # 判断是否使用了 WebUI 传下来的覆写数值
    final_amount = override_amount if override_amount is None else int(override_amount)
    # 如果传来的是 None，用默认值；如果传来的是数值，用传入值（注意 override_amount=None 本来就等于 None）
    final_amount = int(override_amount) if override_amount is not None else 400
    final_cost = float(override_cost) if override_cost is not None else 0.675
    final_cash = float(override_cash) if override_cash is not None else 10000.0
    
    # 初始化 T+0 引擎
    engine = T0Engine(symbol=target_symbol, initial_price=final_cost, initial_amount=final_amount, available_cash=final_cash)
    plan = engine.generate_daily_grid(today_open=today_open, yesterday_close=yesterday_close, current_price=current_price, agent_score=agent_score)
    
    if return_json:
        # 重构正则以抓取具体计划文本
        return {
            "symbol": target_symbol,
            "today_open": today_open,
            "yesterday_close": yesterday_close,
            "current_price": current_price,
            "agent_score": agent_score,
            "market_news": fetcher.get_macro_news(num_news=3),
            "stock_news": fetcher.get_stock_news(target_symbol),
            "chief_report": final_decision,
            "grid_plan": plan
        }

if __name__ == "__main__":
    run_daily_committee("513980")
