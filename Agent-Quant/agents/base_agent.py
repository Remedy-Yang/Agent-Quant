from nl2quant.llm_client import LLMClient
from datetime import datetime

class BaseAgent:
    def __init__(self, name: str, role_description: str):
        self.name = name
        self.role_description = role_description
        self.llm = LLMClient()
        
    def analyze(self, information: str) -> str:
        """
        子类调用此方法请求大模型按照自己的人设分析信息
        """
        print(f"[{self.name}] 正在思考并撰写分析报告...")
        
        system_prompt = f"你是一名为投资人服务的 {self.name}。\n你的核心职责是：{self.role_description}\n请务必保持专业、客观，如果信息不足请如实说明，不要编造。输出格式清晰的总结报告。"
        
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        prompt = f"【系统提示：当前真实的真实系统时间是 {current_time}。请务必基于这个时间背景来撰写报告，不要产生时间幻觉。】\n\n请根据以下刚刚抓取到的最新资讯，进行深度分析，并提炼出对A股市场的投资指导建议。\n\n【最新资讯】\n{information}"
        
        return self.llm.generate_response(prompt=prompt, system_prompt=system_prompt, temperature=0.5)

class MacroAgent(BaseAgent):
    def __init__(self):
        role_desc = "深入分析全球与国内的宏观经济新闻、政策动态、央行公告。你需要判断这些宏观事件对A股大盘趋势的整体影响。最重要的是：你必须要强制将这些宏观环境与特定的【目标池标的】（如港股汇率、跨境资金流动、科技板块大趋势等）建立紧密联系。如果标的是港股科技ETF，你必须着重分析离岸人民币汇率、美股纳斯达克折射效应以及南向资金的逻辑点。"
        super().__init__(name="宏观政策首席分析师", role_description=role_desc)

class SentimentAgent(BaseAgent):
    def __init__(self):
        role_desc = "分析A股当天的全市场新闻电报和舆情动态。你需要从中嗅探出目前的市场情绪是『贪婪』还是『恐惧』，散户的关注焦点在哪里，是否存在过热的风险。"
        super().__init__(name="市场情绪监控员", role_description=role_desc)

class StockAgent(BaseAgent):
    def __init__(self):
        role_desc = "专注于针对【特定个股/ETF】的近期新闻、公告、及所属板块政策数据进行深度挖掘。你需要给出非常详尽和具体的深度分析（深入评判底层成分股逻辑、短期催化剂、获利盘情况等），判断近期的消息面是纯情绪炒作还是有实际基本面支撑，以此给出短线和中线的判断逻辑。"
        super().__init__(name="个股资深研究员", role_description=role_desc)

class ChiefAgent(BaseAgent):
    def __init__(self):
        role_desc = "你是一个多智能体团队的『首席决策官(CIO)』。你需要综合三个属下的报告，生成一份极其详尽、针对目标标的的最终决策单。\n你的报告规则：\n1. 深度剖析：要有严丝合缝的逻辑推导推演。\n2. 增加应急计划：必须包含【二手/三手预备计划】段落（明确遇到盘中突发暴跌洗盘、或者超预期暴涨逼空等情况下的应对机制，如何利润最大化）。\n3. 最重要的量化输出：你必须在报告的最后单独另起一行，用格式 'AI_SCORE:数字' 给出你对标的当天的量化绝对看好打分（必须使用 0-100 的百分制。0分代表极度看空要求清仓，50分代表中性震荡，100分代表极度看多满仓做多）。"
        super().__init__(name="首席投资决策官", role_description=role_desc)
