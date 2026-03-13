# Agent-Quant 🤖📈

**Agent-Quant** 是一个基于多智能体（Multi-Agent）系统与 T+0 算法的智能量化交易决策终端。它利用大语言模型（LLM）的深度分析能力，结合实时市场行情数据，为投资者提供科学、直观、沉浸式的日内交易决策支持。

![UI Mockup](https://via.placeholder.com/1200x600?text=Agent-Quant+Dashboard+Mockup) *(注：展示现代、科技感的 Glassmorphism UI 界面)*

---

## 🌟 核心特性

- 🧠 **多智能体投研群组**：集成宏观政策、财报公告、情绪资金等多个专项 Agent，生成深度的首席研报。
- ⚡ **T+0 动态网格引擎**：根据 AI 综合评分动态调整日内低吸与高抛的价位，实现交易降本增效。
- 📊 **可视化分析面板**：引入 ECharts 互动图表，实时渲染分时走势，并直观投射 AI 建议的买卖警戒线。
- 💓 **极速行情订阅**：直连腾讯/新浪极速盘口 API，实现秒级价格跳动与动态浮盈计算。
- 💎 **高级美学交互**：采用毛玻璃（Glassmorphism）暗黑主题，配备动态背景与数值跳动动画。

---

## 🚀 快速开始

### 1. 环境准备
确保您的计算机已安装 Python 3.9+ 环境。建议使用虚拟环境进行安装：

```bash
# 克隆仓库
git clone https://github.com/Remedy-Yang/Agent-Quant.git
cd Agent-Quant

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置说明
系统默认使用硅基流动等 LLM 服务，如需自定义 Agent 输出，请修改 `nl2quant/llm_client.py` 中的配置。

### 3. 启动项目
双击根目录下的 **`启动量化控制台.bat`**，或手动通过命令行启动：

```bash
python web_api.py
```

服务启动后，在浏览器访问 `http://127.0.0.1:5000` 即可开始体验。

---

## 🛠️ 技术架构

- **后端**: Python (Flask) / AkShare (行情数据) / Pandas (数据处理)
- **前端**: Vanilla JS (ES6+) / CSS3 (CSS Variables + Keyframes) / ECharts (图表可视化) / Marked.js (Markdown 渲染)
- **智能体**: 基于 LLM 的分布式投研 Agent 系统

---

## 💡 使用建议

1. **输入参数**：请务必真实填写您的初始持仓股数与持仓成本，这直接影响盈亏率的实时计算。
2. **观察警戒线**：在图表中，**绿色横线** 代表 AI 建议的日内低吸买入位，**红色横线** 代表高抛卖出位。
3. **佣金设置**：系统默认采用 **万分之三 (0.0003)** 的佣金率。

---

## 📈 后续规划

- [ ] 集成多品种 ETF 池自动扫描。
- [ ] 增加基于历史数据的深度回测分析模块 (Standalone)。
- [ ] 接入自动化订单执行（仅供策略研究使用）。

---

## ⚖️ 免责声明

本系统提供的所有内容仅供科研与学习参考，不构成任何投资建议。股市有风险，入市需谨慎。

---

**Developed with ❤️ by Remedy-Yang & Antigravity AI.**
