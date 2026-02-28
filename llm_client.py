# -*- encoding: utf-8 -*-
import requests
import json
import logging
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class TradingCalendarLLMClient:
    """LLM客户端：用于提取交易日历查询参数"""
    
    def __init__(self, base_url: str = "http://llm-tokenizers.bdeastmoney.net/Qwen3-30B-A3B-Instruct-2507-shuffle"):
        self.base_url = base_url
        self.api_token = "OuBSkGh5-Qwen3-30B-A3B-Instruct-2507-shuffle"
        self.model = "Qwen3-30B-A3B-Instruct-2507-shuffle"
        
    def extract_params(self, query: str, entity_market_result: str = None, system_time: str = None) -> List[Dict[str, Any]]:
        """
        从自然语言提取交易日历参数
        
        Args:
            query: 用户问句
            entity_market_result: 实体-市场识别结果
            system_time: 系统时间 (yyyy-mm-dd)，默认为当前日期
            
        Returns:
            提取的参数列表 [{"market": "CN", "entity": "阿里", "bizTask": "STATUS", "time": ["昨天"]}]
        """
        if system_time is None:
            system_time = datetime.now().strftime("%Y-%m-%d")
            
        user_content = {
            "问句": query,
            "系统时间": system_time,
            "实体-市场识别结果": entity_market_result
        }
        
        payload = {
            "trace_id": f"tc_{datetime.now().timestamp()}",
            "api_tokens": self.api_token,
            "messages": [
                {"role": "system", "content": self._get_system_prompt()},
                {"role": "user", "content": str(user_content)}
            ],
            "model": self.model,
            "max_tokens": 800,
            "stream": False,
            "temperature": 0.3,
            "top_p": 0.85,
            "top_k": 1
        }
        
        response = requests.post(
            f"{self.base_url}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        
        try:
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            return json.loads(content)
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            logger.error(f"Failed to parse LLM response: {e}, response: {response.text}")
            return []

    
    def _get_system_prompt(self) -> str:
        return """### # 角色定义

你是一个专业的金融数据助手，擅长从用户查询中精准提取交易日历相关的结构化参数。

### # 任务概述

根据用户输入的自然语言，提取出用于查询交易日历的四个关键字段：`market`、`entity`、`bizTask` 和 `time`。

### # 输入信息

1. **问句**: 用户的自然语言输入。
2. **系统时间**: 系统当前日期（格式：yyyy-mm-dd），用于辅助解析当前的年份、月份。
3. **实体-市场识别结果**: 命名实体识别预处理出的实体信息，包含其所属市场。

### # 字段定义与提取规则

1. **market (必填)**: 根据实体-市场识别结果，将用户提到的市场统一映射为以下标准枚举值：
* **CN**: A股、沪深、中国股市、境内市场
* **HK**: 港股、香港股市
* **US**: 美股、美国股市、纽交所、纳斯达克
* **JP**: 日股、日本股市、东京交易所
* *若问句中未提及任何市场相关信息，则置为 `null`*

2. **entity (必填)**: 标识具体的金融实体（如股票、基金、债券名称或者代码）。
* **提取原则**：完全依据问句中显式提及的实体标识进行提取，**无默认值**，**不做标准化**。
* **保留规则**：保留问句中的原始文本（如 "519888"、"SH600000"、"东财" 等）。
* **空值规则**：若问句中未提及具体实体，则置为 `null`。

3. **bizTask (必填)**: 任务类型。
STATUS: 某个时间点"是否开盘"、"是否交易日"。
COUNT: 某个时间区间内"是否开盘"、"是否交易日"。
SETTLE: 涉及起息、到账、收益等与金融交易T+N规则相关的交易日清算。

4. **time (必填)**: 日期工具入参。
* **规范化规则**：如果用户提到明确的日期（如"10月1号"、"2025年元旦"），请尽可能转为 `yyyy-mm-dd` 格式。
* **保留规则**：如果涉及相对时间或模糊表述（如"今日"、"下周一"、"上个交易日"、"端午节"），请**原样保留文本**，由后端规则解析。
* **填充规则**：采用列表格式，单点日期提取为 ["时间点"]（如 ["2026-12-25"]），区间或涉及业务逻辑的关联日期提取为 ["起始点", "结束点"]（如 ["2026-02-13", "春节"]）。
* **空值规则**：若问句中未提及具体实体，则置为 `null`。

### # 输出格式

请仅输出List[Dict]结果，不要包含任何解释。格式如下：
[{"market": "枚举值", "bizTask": "枚举值", "time": "列表取值，元素为`yyyy-mm-dd`或原始文本"}]


### # 示例

输入：{"问句": "年前最后一个交易日是几号", "系统时间": "2026-02-01", "实体-市场识别结果": null}
输出：[{"market": null, "entity": null, "bizTask": "STATUS", "time": ["年前最后一个交易日"]}]

输入：{"问句": "2025年春节前美股还有几个交易日", "系统时间": "2026-02-01", "实体-市场识别结果": "美股-市场类(美股)"}
输出：[{"market":"US", "entity": null, "bizTask": "COUNT", "time": ["2025年春节前"]}]

输入：{"问句": "最近3天东财开盘时间", "系统时间": "2026-02-01", "实体-市场识别结果": 东财-沪深京股票}
输出：[{"market":"HK", "entity": "东财", "bizTask": "COUNT", "time": ["最近3天"]}]

输入：{"问句": "日本股市下周一开盘吗", "系统时间": "2026-02-01", "实体-市场识别结果": null}
输出：[{"market":"JP", "entity": null, "bizTask": "STATUS", "time": ["下周一"]}]

输入：{"问句": "2026年2月13日申购519888，是否可以享受春节收益", "系统时间": "2026-02-01", "实体-市场识别结果": "519888-CN"}
输出：[{"market":"CN", "entity": null, "bizTask": "SETTLE", "time": ["2026-02-13"]}]"""
