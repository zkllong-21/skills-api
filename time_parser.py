# -*- encoding: utf-8 -*-
import requests
import re
import logging
from datetime import datetime, date
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

def parse_time_expression(time_expr: str, reference_date: date = None) -> Tuple[Optional[date], Optional[date]]:
    """
    解析时间表达式为具体日期
    
    Args:
        time_expr: 时间表达式（如 "昨天"、"下周一"、"2026-02-24"）
        reference_date: 参考日期，默认为今天
        
    Returns:
        (start_date, end_date) 元组
    """
    # 标准格式直接返回
    if re.match(r'\d{4}-\d{2}-\d{2}', time_expr):
        parsed_date = datetime.strptime(time_expr, "%Y-%m-%d").date()
        return parsed_date, parsed_date
    
    if reference_date is None:
        reference_date = date.today()
    
    base_date = reference_date.strftime("%Y-%m-%d 00:00:00")
    
    payload = {
        "requestId": "tc_parse",
        "text": time_expr,
        "baseDate": base_date,
        "markEntity": False
    }
    
    try:
        response = requests.post(
            "http://61.129.116.57:8500/date/recognizer/recognize",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        result = response.json()
        
        if result.get("code") == 200 and result.get("data"):
            data = result["data"][0]
            start_str = data.get("startDate")
            end_str = data.get("endDate")
            
            start_date = datetime.strptime(start_str, "%Y-%m-%d %H:%M:%S").date() if start_str else None
            end_date = datetime.strptime(end_str, "%Y-%m-%d %H:%M:%S").date() if end_str else None
            
            return start_date, end_date
    except Exception as e:
        logger.warning(f"Failed to parse time expression '{time_expr}': {e}")
    
    return None, None
