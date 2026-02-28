# 交易日历判断 Web 服务

## 启动服务

```bash
cd c:\Users\Administrator\Desktop\pull\new\nanobot\nanobot\skills\judge_trading_calendar
pip install -r requirements.txt
python app.py
```

服务将在 `http://0.0.0.0:5000` 启动

## API 使用

### 判断交易日

**接口**: `POST /judge_trading_calendar`

**请求示例**:
```bash
curl --location 'http://localhost:5000/judge_trading_calendar' \
--header 'Content-Type: application/json' \
--data '{
    "query": "昨天美股阿里开市了吗，A股开盘不",
    "system_time": "2026-02-24"
}'
```

**响应示例**:
```json
{
    "status": "success",
    "data": [
        {
            "market": "us",
            "entity": "阿里",
            "bizTask": "STATUS",
            "date": "2026-02-23",
            "is_trading_day": true,
            "status": "success",
            "message": "US市场在2026-02-23开市"
        }
    ]
}
```

### 健康检查

**接口**: `GET /health`

```bash
curl http://localhost:5000/health
```
