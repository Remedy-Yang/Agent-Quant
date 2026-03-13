import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class T0Engine:
    def __init__(self, symbol: str, initial_price: float, initial_amount: int, available_cash: float = 10000.0):
        """
        初始化 T+0 引擎
        :param symbol: 标的代码 (如 '513980')
        :param initial_price: 初始成本价 (如 0.675)
        :param initial_amount: 初始持仓数量 (如 400 股)
        :param available_cash: 可用资金余额
        """
        self.symbol = symbol
        self.current_cost = initial_price
        self.current_amount = initial_amount
        self.available_cash = available_cash
        
        self.cash_pool = 0.0  # 记录做T过程中套出来的盈利
        self.total_trades = 0 # 记录成功做T的次数
        
        # 券商手续费设置 (恢复至标准的万分之三)
        self.commission_rate = 0.0003 
        self.min_commission = 5.0
        
        # 网格基准参数
        self.base_grid_down = 0.02 # 默认跌2%加仓做T
        self.base_grid_up = 0.02   # 默认涨2%高抛做T
        self.take_profit_threshold = 0.05 # 5% 的硬性止盈门槛

    def calculate_fee(self, trade_value: float) -> float:
        fee = trade_value * self.commission_rate
        return max(fee, self.min_commission)

    def update_cost(self, trade_type: str, price: float, amount: int):
        """
        执行一笔交易后，实时计算摊薄后的真实成本。（计入券商手续费）
        """
        trade_value = price * amount
        fee = self.calculate_fee(trade_value)
        
        if trade_type == 'buy':
            # 加仓：总成本增加 = 原总价值 + 购入总价 + 手续费
            total_value = (self.current_cost * self.current_amount) + trade_value + fee
            self.current_amount += amount
            self.current_cost = total_value / self.current_amount
            self.cash_pool -= (trade_value + fee)
            self.total_trades += 1
            print(f"👉 [买入] {amount}股 价格 {price:.3f}。扣佣金 {fee:.2f}元。最新持仓: {self.current_amount}股，真实成本上移至: {self.current_cost:.3f}")
            
        elif trade_type == 'sell':
            if amount > self.current_amount:
                print("❌ 卖出失败：持仓不足。")
                return
            
            # 高抛卖出做T：获得现金 = 卖出总价 - 手续费。
            # 利润 = 实际拿到手的现金 - 卖出部分的原始成本
            actual_cash_received = trade_value - fee
            profit = actual_cash_received - (self.current_cost * amount)
            self.current_amount -= amount
            
            if self.current_amount > 0:
                # 摊薄公式：(原总规模金额 - 实际赚取的价差利润) / 剩余股数
                # 注意：任何手续费耗损都会使得 profit 变小，做T效果打折扣
                new_total_cost = (self.current_cost * self.current_amount) - profit
                self.current_cost = max(new_total_cost / self.current_amount, 0.0)
            else:
                self.current_cost = 0.0 # 空仓
                
            self.cash_pool += actual_cash_received
            self.total_trades += 1
            print(f"👉 [卖出] {amount}股 价格 {price:.3f}。扣佣金 {fee:.2f}元，实赚净利润 {profit:.2f}元。最新持仓: {self.current_amount}股，底仓成本降至: {self.current_cost:.3f}")

    def generate_daily_grid(self, today_open: float, yesterday_close: float, current_price: float, agent_score: float) -> dict:
        """
        详尽输出开盘前持仓信息及今日操作数据指令。
        """
        normalized_factor = (agent_score - 50.0) / 50.0
        
        print(f"\n" + "="*50)
        print(f"📊 【{self.symbol} T+0 盘前数据总览】")
        print("资金与持仓状态：")
        print(f"  ▶ 标的代码:     {self.symbol}")
        print(f"  ▶ 当前可用资金: ￥{self.available_cash:.2f}")
        print(f"  ▶ 当前持有股份: {self.current_amount} 股")
        print(f"  ▶ 当前持仓均价: ￥{self.current_cost:.3f}")
        print(f"  ▶ 手续费率配置: {self.commission_rate*100:.2f}% (警示: 此项费率极高, 做T磨损巨大)")
        print("\n行情数据对比：")
        print(f"  ▶ 昨日收盘价:   ￥{yesterday_close:.3f}")
        print(f"  ▶ 今日开盘价:   ￥{today_open:.3f}")
        print(f"  ▶ 当下实时市价: ￥{current_price:.3f}")
        
        if self.current_amount > 0 and self.current_cost > 0:
            profit_pct = (current_price - self.current_cost) / self.current_cost
        else:
            profit_pct = 0.0
            
        print(f"  ▶ 账面浮盈亏率: {profit_pct*100:.2f}%")
        
        if profit_pct >= self.take_profit_threshold:
            print(f"\n🚨 [系统最高预警]: 当前浮盈超过设定阈值 {self.take_profit_threshold*100}%！建议今日重点执行减仓/清仓操作，停止网格买入。")
            return {"action": "TAKE_PROFIT"}
        
        # 网格与买卖股数动态计算
        grid_up = self.base_grid_up + (normalized_factor * 0.015) 
        grid_down = self.base_grid_down - (normalized_factor * 0.015)
        
        buy_price = current_price * (1 - grid_down)
        sell_price = current_price * (1 + grid_up)
        
        # 基于分数的动态仓位计算 (1手=100股)
        base_lots = 2  # 默认2手(200股)作为基准做T手数
        buy_amount = base_lots * 100
        sell_amount = base_lots * 100
        
        if agent_score > 70:
            suggested_action = "大盘情绪亢奋，建议【做多为主，惜售高抛】。可加大底仓低吸力度。"
            buy_amount = 400 # 敢于加仓
            sell_amount = 100 # 少抛点
        elif agent_score < 30:
            suggested_action = "大盘情绪恐慌，建议【防守减仓为主，警惕深跌】。尽可能高位减仓防套。"
            buy_amount = 0    # 不买，防守
            sell_amount = min(300, self.current_amount) # 优先减仓
        else:
            suggested_action = "行情属于震荡市，建议【标准均衡T+0】。等量低买高抛降本。"
        
        # 计算动用的资金极限
        projected_buy_cost = buy_price * buy_amount
        if projected_buy_cost > self.available_cash:
            # 资金不够时，按能买的最大的整百股数买
            max_buyable = int(self.available_cash // buy_price / 100) * 100
            buy_amount = max_buyable
        
        print("\n" + "-"*50)
        print("🤖 【AI 定制 T+0 行动指南】")
        print(f"▶ AI情绪量化打分: {agent_score:.1f}/100")
        print(f"▶ 战略定调: {suggested_action}")
        
        print("\n👇 【买入执行计划】(加仓/低吸)")
        if buy_amount > 0:
            print(f"  挂单价格: {buy_price:.3f} 元 (距现价 {grid_down*100:.1f}%)")
            print(f"  挂单数量: {buy_amount} 股")
            print(f"  预计耗资: 约 ￥{buy_price * buy_amount * (1 + self.commission_rate):.2f} (包含极高买入手续费)")
        else:
            print("  今日不建议挂买单加仓，预防深套。")
            
        print("\n👆 【卖出执行计划】(减仓/抛售)")
        if sell_amount > 0 and self.current_amount >= sell_amount:
            print(f"  挂单价格: {sell_price:.3f} 元 (距现价 {grid_up*100:.1f}%)")
            print(f"  挂单数量: {sell_amount} 股")
            print(f"  预计回笼: 约 ￥{sell_price * sell_amount * (1 - self.commission_rate):.2f} (已扣除极高卖出手续费)")
        else:
            print("  系统判断条件不满足，或者底仓股数不足，今日不建议卖出。")
        print("="*50 + "\n")
        
        return {
            "buy_price": buy_price,
            "sell_price": sell_price,
            "agent_score": agent_score
        }

if __name__ == "__main__":
    # 测试一下核心引擎算得对不对
    # 初始化：400股，0.675成本，带 2000 块备用金
    engine = T0Engine(symbol="513980", initial_price=0.675, initial_amount=400, available_cash=2000.0)
    
    # AI 首席给的得分是大概 80 分 (看多)
    plan = engine.generate_daily_grid(today_open=0.645, yesterday_close=0.640, current_price=0.650, agent_score=80)
    
    # 模拟盘中按照计划交易
    print("\n--- 盘中触发做T实盘演练 ---")
    engine.update_cost("buy", price=plan['buy_price'], amount=200)
    
    # 午盘拉升，在计划卖出点把这200股底仓高位抛了出去（T出去了）
    engine.update_cost("sell", price=plan['sell_price'], amount=200)
    
    
    # 最后看看咱们一顿操作后，400股的原始持仓均价变成多少了。(百分制默认中性50分测试)
    engine.generate_daily_grid(today_open=0.645, yesterday_close=0.640, current_price=0.660, agent_score=50.0)
