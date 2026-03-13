import akshare as ak
import pandas as pd
from datetime import datetime

class NewsFetcher:
    def __init__(self):
        pass

    def get_macro_news(self, num_news: int = 15) -> str:
        """
        获取最新的全球/国内宏观财经新闻 (新浪财经-实时资讯).
        返回格式化好的字符串供 Agent 阅读.
        """
        print(f"正在拉取最新 {num_news} 条宏观财经新闻...")
        try:
            # 获取新浪财经 7x24 全球实时新闻
            news_df = ak.stock_info_global_sina()
            return str(news_df.head(num_news))
        except Exception as e:
            return f"获取失败: {e}"

    def get_market_news(self, num_news: int = 10) -> str:
        """
        获取当前 A 股市场的最新动态播报.
        """
        try:
            # 获取新浪财经 7x24 全球实时新闻 (跳过与宏观重复的前15条)
            news_df = ak.stock_info_global_sina()
            news_df = news_df.iloc[15:15+num_news]
            
            result = "【最新市场电报】\n"
            for idx, row in news_df.iterrows():
                try: 
                    time_str = row.get('时间', row.iloc[0])
                    title = row.get('标题', row.get('内容短', '佚名标题'))
                    content = row.get('内容', row.get('内容短', '详见原链接'))
                    # 新浪接口的内容直接在 '内容' 列，有时只有 '内容' 没有 '标题'
                    result += f"[{time_str}] {str(content)[:150]}...\n\n"
                except:
                    pass
            return result
        except Exception as e:
            return f"获取市场动态失败: {e}"
            
    def get_stock_news(self, symbol: str) -> str:
        """
        获取特定股票的近期新闻 (使用东方财富接口)
        """
        print(f"正在拉取 {symbol} 的个股新闻...")
        try:
            # ak.stock_news_em(symbol="600519") -> 返回包含代码的新闻
            news_df = ak.stock_news_em(symbol=symbol)
            if news_df.empty:
                return f"未找到股票 {symbol} 的近期新闻。"
                
            news_df = news_df.head(5)
            result = f"【股票 {symbol} 最新新闻】\n"
            for idx, row in news_df.iterrows():
                post_time = row['发布时间']
                title = row['新闻标题']
                content = row['新闻内容']
                result += f"[{post_time}] {title}\n详情: {content[:150]}...\n\n"
            return result
        except Exception as e:
            return f"获取个股新闻失败: {e}"

if __name__ == "__main__":
    fetcher = NewsFetcher()
    
    print("\n--- 测试抓取全市场电报 ---")
    market_news = fetcher.get_market_news(5)
    print(market_news)
    
    print("\n--- 测试抓取嘉美包装(002969)新闻 ---")
    stock_news = fetcher.get_stock_news("002969")
    print(stock_news)
