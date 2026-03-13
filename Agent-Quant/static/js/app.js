document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("strategy-form");
    const generateBtn = document.getElementById("generate-btn");
    const loader = document.getElementById("btn-loader");
    const btnText = document.querySelector(".btn-text");
    
    const welcomeScreen = document.getElementById("welcome-screen");
    const resultsScreen = document.getElementById("results-screen");

    let pricePollingInterval = null;

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        // UI Loading State
        generateBtn.disabled = true;
        loader.classList.remove("hidden");
        btnText.textContent = "AI 正在分析全网脉络...";
        welcomeScreen.innerHTML = `<h2>🧠 深度神经推理中</h2><p>Agent群体正在召开研报讨论会，请稍候约1-2分钟...</p>`;
        
        const payload = {
            symbol: document.getElementById("symbol").value,
            initial_amount: document.getElementById("initial_amount").value,
            initial_price: document.getElementById("initial_price").value,
            available_cash: document.getElementById("available_cash").value
        };

        try {
            const response = await fetch("http://127.0.0.1:5000/api/generate_strategy", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });
            
            const data = await response.json();
            
            if (response.ok) {
                renderResults(data, payload);
            } else {
                alert("API 报错: " + (data.error || "未知错位"));
                console.error(data.logs);
                welcomeScreen.innerHTML = `<h2>❌ 推理失败</h2><p>请检查控制台错误日志。</p>`;
            }
        } catch (error) {
            alert("请求失败，请确保本地 Flask backend (web_api.py) 已启动！");
            welcomeScreen.innerHTML = `<h2>❌ 网络断开</h2><p>请启动 Python 后端后再试。</p>`;
        } finally {
            generateBtn.disabled = false;
            loader.classList.add("hidden");
            btnText.textContent = "再次生成 AI 策略";
        }
    });

    function renderResults(data, payload) {
        welcomeScreen.classList.add("hidden");
        resultsScreen.classList.remove("hidden");
        
        // 头部统计
        document.getElementById("res-y-close").textContent = `￥${data.yesterday_close.toFixed(3)}`;
        document.getElementById("res-t-open").textContent = `￥${data.today_open.toFixed(3)}`;
        document.getElementById("res-price").textContent = `￥${data.current_price.toFixed(3)}`;
        document.getElementById("res-score").textContent = `${data.agent_score.toFixed(1)}/100`;
        
        // 渲染买入卡片 (红)
        // Note: Python T0Engine calculations for sizing and fees are embedded in the server logs,
        // but for simplicity in the UI, we extract the basic data from plan.
        let buyPrice = data.grid_plan.buy_price.toFixed(3);
        let sellPrice = data.grid_plan.sell_price.toFixed(3);
        
        // The algorithm sets up a 200 share baseline, we can dynamically estimate basic costs
        // The real advanced numbers are in the terminal logs, but here is a quick visual representation
        let score = data.agent_score;
        let bAmount = 200; let sAmount = 200;
        if (score > 70) { bAmount = 400; sAmount = 100; }
        else if (score < 30) { bAmount = 0; sAmount = Math.min(300, payload.initial_amount); }
        
        let commission = 0.0003;
        
        document.getElementById("res-buy-price").textContent = `${buyPrice} 元`;
        document.getElementById("res-buy-amount").textContent = bAmount;
        document.getElementById("res-buy-cost").textContent = (buyPrice * bAmount * (1+commission)).toFixed(2);
        
        document.getElementById("res-sell-price").textContent = `${sellPrice} 元`;
        document.getElementById("res-sell-amount").textContent = sAmount;
        document.getElementById("res-sell-cost").textContent = (sellPrice * sAmount * (1-commission)).toFixed(2);
        
        // 渲染富文本内容 (Markdown)
        const reportDiv = document.getElementById("res-report-md");
        if (typeof marked !== 'undefined') {
            reportDiv.innerHTML = marked.parse(data.chief_report);
        } else {
            // fallback if marked failed to load
            reportDiv.innerHTML = `<pre>${data.chief_report}</pre>`;
        }
        
        // 渲染系统底层推演日志
        const sysLogsDiv = document.getElementById("res-system-logs");
        sysLogsDiv.textContent = data.logs;
        
        // --- 新增：加载 ECharts 全景大屏 ---
        renderIntradayChart(payload.symbol, buyPrice, sellPrice, data.grid_plan.yesterday_close);

        // 开启极速盘口实时行情轮询 (每3秒刷新一次)
        if (pricePollingInterval) clearInterval(pricePollingInterval);
        
        pricePollingInterval = setInterval(() => {
            pollRealtimePrice(payload.symbol, payload.initial_price);
        }, 3000);
    }
    
    // 实时轮询单股极速盘口
    async function pollRealtimePrice(symbol, costPriceStr) {
        try {
            const response = await fetch(`http://127.0.0.1:5000/api/realtime_price/${symbol}`);
            const data = await response.json();
            if (data.price) {
                const priceElem = document.getElementById("res-price");
                // 剔除前缀 "￥" 获取纯数字
                const oldPriceStr = priceElem.textContent.replace("￥", "");
                const oldPrice = parseFloat(oldPriceStr);
                const newPrice = data.price;
                
                // 如果价格发生跳动，则更新UI动画及盈亏比例
                if (newPrice !== oldPrice && !isNaN(oldPrice)) {
                    priceElem.textContent = `￥${newPrice.toFixed(3)}`;
                    
                    priceElem.classList.remove("price-flash-up", "price-flash-down");
                    void priceElem.offsetWidth; // trigger reflow
                    if (newPrice > oldPrice) {
                        priceElem.classList.add("price-flash-up");
                    } else {
                        priceElem.classList.add("price-flash-down");
                    }
                    
                    // 重新计算并展示账面浮盈，由于原 UI 可能没有独立展示浮盈的区块，
                    // 我们可以在 res-score (情绪得分) 下方或者用控制台先打印
                    const costPrice = parseFloat(costPriceStr);
                    if (costPrice > 0) {
                        const profitPct = ((newPrice - costPrice) / costPrice) * 100;
                        console.log(`[Realtime Sync] 最新浮盈: ${profitPct.toFixed(2)}%`);
                    }
                }
            }
        } catch (e) {
            console.error("Polling fetch error:", e);
        }
    }
    
    // --- 新增：使用 ECharts 渲染动态高级盘口图表 ---
    async function renderIntradayChart(symbol, buyPrice, sellPrice, yestClose) {
        const chartDom = document.getElementById('intraday-chart');
        if (!chartDom) return;
        
        // 初始化 ECharts 实例
        const myChart = echarts.init(chartDom, 'dark');
        myChart.showLoading({ text: '正在抽取全维大盘数据...', color: '#0ea5e9', maskColor: 'rgba(0, 0, 0, 0.4)' });

        try {
            const response = await fetch(`http://127.0.0.1:5000/api/intraday_data/${symbol}`);
            const data = await response.json();
            
            myChart.hideLoading();
            
            if (data.error || !data.times || data.times.length === 0) {
                chartDom.innerHTML = `<div style="text-align:center; padding-top:100px; color:#94a3b8;">暂无今日分时走势数据</div>`;
                return;
            }

            // 计算Y轴范围以确保昨收价居中 (类似东方财富标准视图)
            const minPrice = Math.min(...data.prices, buyPrice * 0.99);
            const maxPrice = Math.max(...data.prices, sellPrice * 1.01);
            const diff = Math.max(Math.abs(maxPrice - yestClose), Math.abs(yestClose - minPrice));
            const yMin = (yestClose - diff).toFixed(3);
            const yMax = (yestClose + diff).toFixed(3);

            const option = {
                backgroundColor: 'transparent',
                title: {
                    text: `实时走势破局线 (基准昨收: ${yestClose})`,
                    textStyle: { color: '#e2e8f0', fontSize: 14, fontWeight: 'normal' },
                    left: 10,
                    top: 10
                },
                tooltip: {
                    trigger: 'axis',
                    axisPointer: { type: 'cross' }
                },
                grid: {
                    left: '3%', right: '10%', bottom: '5%', top: '20%', containLabel: true
                },
                xAxis: {
                    type: 'category',
                    boundaryGap: false,
                    data: data.times,
                    axisLine: { lineStyle: { color: '#334155' } },
                    axisLabel: { color: '#94a3b8' }
                },
                yAxis: {
                    type: 'value',
                    scale: true,
                    min: yMin,
                    max: yMax,
                    splitLine: { lineStyle: { color: '#1e293b', type: 'dashed' } },
                    axisLabel: {
                        formatter: function(value) { return value.toFixed(3); },
                        color: function(value) { return value > yestClose ? '#ff4d4f' : (value < yestClose ? '#52c41a' : '#94a3b8'); }
                    }
                },
                series: [
                    {
                        name: '实时现价',
                        type: 'line',
                        data: data.prices,
                        symbol: 'none',
                        lineStyle: { color: '#fff', width: 2 },
                        areaStyle: {
                            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                                { offset: 0, color: 'rgba(255,255,255,0.2)' },
                                { offset: 1, color: 'rgba(255,255,255,0)' }
                            ])
                        },
                        markLine: {
                            symbol: ['none', 'none'],
                            data: [
                                {
                                    yAxis: buyPrice,
                                    label: { formatter: `低吸买入界限 {c}`, position: 'insideStartTop', color: '#52c41a' },
                                    lineStyle: { color: '#52c41a', type: 'solid', width: 2 }
                                },
                                {
                                    yAxis: sellPrice,
                                    label: { formatter: `高抛止盈界限 {c}`, position: 'insideStartBottom', color: '#ff4d4f' },
                                    lineStyle: { color: '#ff4d4f', type: 'solid', width: 2 }
                                },
                                {
                                    yAxis: yestClose,
                                    label: { formatter: `昨收基准`, position: 'end', color: '#64748b' },
                                    lineStyle: { color: '#64748b', type: 'dashed', width: 1 }
                                }
                            ]
                        }
                    }
                ]
            };

            myChart.setOption(option);
            
            // 响应式调整大小
            window.addEventListener('resize', () => { myChart.resize(); });

        } catch (e) {
            console.error("ECharts Render Error:", e);
            myChart.hideLoading();
            chartDom.innerHTML = `<div style="text-align:center; padding-top:100px; color:red; font-size:12px;">图表加载报错: <br>${e.message}</div>`;
        }
    }
});
