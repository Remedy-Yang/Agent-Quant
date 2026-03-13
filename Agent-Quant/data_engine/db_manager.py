import sqlite3
import pandas as pd
import os

class DatabaseManager:
    def __init__(self, db_path="market_data.db"):
        self.db_path = db_path
        self._create_tables()

    def _create_tables(self):
        """初始化数据库表结构"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建日线数据表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            trade_date TEXT NOT NULL,
            open REAL,
            close REAL,
            high REAL,
            low REAL,
            volume REAL,
            amount REAL,
            amplitude REAL,
            pct_change REAL,
            change_amount REAL,
            turnover_rate REAL,
            UNIQUE(symbol, trade_date)
        )
        ''')
        conn.commit()
        conn.close()

    def save_daily_data(self, symbol: str, df: pd.DataFrame):
        """
        保存 DataFrame 格式的日线数据到数据库
        """
        if df.empty:
            return
            
        # akshare 字段映射到我们数据库的字段
        df_to_save = df.rename(columns={
            "日期": "trade_date",
            "股票代码": "symbol",
            "开盘": "open",
            "收盘": "close",
            "最高": "high",
            "最低": "low",
            "成交量": "volume",
            "成交额": "amount",
            "振幅": "amplitude",
            "涨跌幅": "pct_change",
            "涨跌额": "change_amount",
            "换手率": "turnover_rate"
        })
        
        conn = sqlite3.connect(self.db_path)
        
        # 将数据写入临时表，然后用 INSERT OR IGNORE 批量插入主表去重
        df_to_save.to_sql('daily_data_temp', conn, if_exists='replace', index=False)
        
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR IGNORE INTO daily_data (
                symbol, trade_date, open, close, high, low, volume, amount, 
                amplitude, pct_change, change_amount, turnover_rate
            )
            SELECT symbol, trade_date, open, close, high, low, volume, amount, 
                   amplitude, pct_change, change_amount, turnover_rate
            FROM daily_data_temp
        ''')
        
        cursor.execute('DROP TABLE daily_data_temp')
        conn.commit()
        conn.close()
        
        print(f"[{symbol}] 数据已保存至数据库 {self.db_path}")

    def load_daily_data(self, symbol: str, start_date=None, end_date=None) -> pd.DataFrame:
        """从数据库读取历史数据"""
        conn = sqlite3.connect(self.db_path)
        query = f"SELECT * FROM daily_data WHERE symbol = '{symbol}'"
        
        if start_date:
            # 格式化日期为 YYYY-MM-DD
            start_date = f"{start_date[:4]}-{start_date[4:6]}-{start_date[6:]}" if len(start_date) == 8 else start_date
            query += f" AND trade_date >= '{start_date}'"
        if end_date:
            end_date = f"{end_date[:4]}-{end_date[4:6]}-{end_date[6:]}" if len(end_date) == 8 else end_date
            query += f" AND trade_date <= '{end_date}'"
            
        query += " ORDER BY trade_date ASC"
        
        try:
            df = pd.read_sql_query(query, conn)
        except Exception as e:
            print(f"读取数据失败: {e}")
            df = pd.DataFrame()
        finally:
            conn.close()
            
        return df

if __name__ == "__main__":
    db = DatabaseManager("data/market_data.db")
    
    # 模拟从刚才下载的 csv 写入数据库
    if os.path.exists("data/513980.csv"):
        df = pd.read_csv("data/513980.csv")
        # 强制将股票代码列转换为字符串并补齐6位
        df['股票代码'] = df['股票代码'].astype(str).str.zfill(6)
        
        db.save_daily_data("513980", df)
        
        # 验证读取
        df_loaded = db.load_daily_data("513980", start_date="20240101")
        print(f"\n成功从数据库读取到 {len(df_loaded)} 条 513980 的数据:")
        print(df_loaded.head())
