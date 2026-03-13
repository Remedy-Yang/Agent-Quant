from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from agents.committee_runner import run_daily_committee
import akshare as ak

app = Flask(__name__)
CORS(app)

import requests

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/realtime_price/<symbol>', methods=['GET'])
def get_realtime_price(symbol):
    try:
        # 腾讯极速接口，需要判断深市还是沪市
        # 沪市(上海): 60, 688 开头的个股，51 开头的 ETF 等
        # 深市(深圳): 00, 300 开头的个股，15 开头的 ETF 等
        prefix = "sh" if str(symbol).startswith(('6', '5')) else "sz"
        
        url = f"http://qt.gtimg.cn/q={prefix}{symbol}"
        response = requests.get(url, timeout=3)
        if response.status_code == 200 and '="v' in response.text:
            data_arr = response.text.split("~")
            # 腾讯接口的索引 3 是此生此刻的真实最新现价
            if len(data_arr) > 3:
                current_price = float(data_arr[3])
                return jsonify({"price": current_price})
    except Exception as e:
        print("Realtime fetch error:", e)
        pass
        
    return jsonify({"error": "Fetch failed"}), 500

@app.route('/api/intraday_data/<symbol>', methods=['GET'])
def get_intraday_data(symbol):
    try:
        # 使用腾讯证券最稳定的小程序级 Web API (同时支持个股和 ETF)
        # 接口: https://web.ifzq.gtimg.cn/appstock/app/minute/query?code=sh513980
        prefix = "sh" if str(symbol).startswith(('6', '5')) else "sz"
        full_code = f"{prefix}{symbol}"
        
        url = f"https://web.ifzq.gtimg.cn/appstock/app/minute/query?code={full_code}"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data_json = response.json()
            if data_json.get("code") == 0:
                # 腾讯数据结构深入到: data -> sh513980 -> data -> data (包含了分时一维数组)
                stock_data = data_json.get("data", {}).get(full_code, {})
                minute_data = stock_data.get("data", {}).get("data", [])
                
                times = []
                prices = []
                
                for minute_tick in minute_data:
                    # minute_tick 类似 '0930 0.658 98108 6455506.00'
                    parts = minute_tick.split(' ')
                    if len(parts) >= 2:
                        raw_time = parts[0]
                        # 格式化时间 0930 -> 09:30
                        formatted_time = f"{raw_time[:2]}:{raw_time[2:]}"
                        times.append(formatted_time)
                        prices.append(float(parts[1]))
                        
                import datetime
                latest_date = stock_data.get("data", {}).get("date", datetime.datetime.now().strftime('%Y-%m-%d'))
                
                if len(times) > 0:
                    return jsonify({
                        "date": latest_date,
                        "times": times,
                        "prices": prices
                    })
    except Exception as e:
        print("Intraday fetch error:", e)
        pass
        
    return jsonify({"error": "Fetch failed"}), 500

@app.route('/api/generate_strategy', methods=['POST'])
def generate_strategy():
    data = request.json
    symbol = data.get('symbol', '513980')
    initial_amount = int(data.get('initial_amount', 400))
    initial_price = float(data.get('initial_price', 0.675))
    available_cash = float(data.get('available_cash', 10000.0))
    
    try:
        # 截流 print 输出，同时拿到 JSON 返回结果
        import io
        import sys
        old_stdout = sys.stdout
        new_stdout = io.StringIO()
        sys.stdout = new_stdout
        
        result = run_daily_committee(
            target_symbol=symbol,
            override_amount=initial_amount,
            override_cost=initial_price,
            override_cash=available_cash,
            return_json=True
        )
        
        # 恢复 stdout
        sys.stdout = old_stdout
        terminal_logs = new_stdout.getvalue()
        
        # 如果 committee_runner 返回了正确的字典，则附带 logs 返回
        if isinstance(result, dict):
            result['logs'] = terminal_logs
            return jsonify(result)
        else:
            return jsonify({"error": "Failed to generate strategy JSON", "logs": terminal_logs}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("🚀 [Agent-Quant Web API] 服务已启动于 http://127.0.0.1:5000")
    app.run(host='127.0.0.1', port=5000, debug=False)
