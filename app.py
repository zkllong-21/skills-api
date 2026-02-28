# -*- encoding: utf-8 -*-
from flask import Flask, request, jsonify
from .judge_service import judge_trading_calendar

app = Flask(__name__)

@app.route('/judge_trading_calendar', methods=['POST'])
def judge():
    """
    交易日历判断API
    
    请求示例:
    {
        "query": "昨天美股阿里开市了吗，A股开盘不",
        "system_time": "2026-02-24"
    }
    """
    data = request.get_json()
    query = data.get('query')
    system_time = data.get('system_time')
    
    if not query:
        return jsonify({"error": "query is required"}), 400
    
    try:
        result = judge_trading_calendar(query, system_time)
        return jsonify({"status": "success", "data": result})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
