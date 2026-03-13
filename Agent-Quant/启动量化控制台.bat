@echo off
chcp 65001 >nul
title Agent-Quant T+0 智能量化指挥舱
color 0A

echo ===================================================
echo.
echo      正在唤醒 Agent-Quant 底层多智能体 AI 引擎...
echo.
echo ===================================================
echo.

:: 切换到代码根目录
cd /d "C:\Users\yzt17\.gemini\antigravity\playground\tidal-pathfinder\Agent-Quant"

echo [1/2] 正在激活 Python Flask 数据推演服务器...
:: 启动 Python 脚本
start "Agent-Quant_Web_API" C:\Users\yzt17\anaconda3\envs\yzt\python.exe web_api.py

:: 倒计时等待服务器挂载
timeout /t 3 /nobreak >nul

echo [2/2] 服务器挂载成功！正在为您弹出可视化交互面板...
:: 直接调用默认浏览器打开本地回环地址
start http://localhost:5000

echo.
echo ===================================================
echo.
echo ✅ 量化系统已全面上线，请在浏览器中执行 T+0 决策。
echo.
echo 💡 提示：
echo    1. 每次盘前需要测算时，双击运行本脚本即可。
echo    2. 交易结束后，请关闭弹出的那个名叫 "Agent-Quant_Web_API" 的黑色黑客日志窗口来彻底关闭系统引擎。
echo.
echo ===================================================
pause
