# -*- encoding: utf-8 -*-
import logging
from typing import List, Dict, Any
from datetime import date, datetime, timedelta
from .llm_client import TradingCalendarLLMClient
from .time_parser import parse_time_expression
from .trading_calendar import is_market_open
from .entity_parser import extract_entity_market

logger = logging.getLogger(__name__)

class TradingCalendarJudge:
    """交易日历判断服务：整合LLM参数提取和交易日历查询"""
    
    def __init__(self, llm_base_url: str = None):
        self.llm_client = TradingCalendarLLMClient(llm_base_url) if llm_base_url else TradingCalendarLLMClient()
    
    def judge(self, query: str, system_time: str = None) -> List[Dict[str, Any]]:
        """
        判断交易日历查询
        
        Args:
            query: 用户问句
            system_time: 系统时间 (yyyy-mm-dd)
            
        Returns:
            判断结果列表
        """
        # 1. 提取实体-市场信息
        entity_market_result = extract_entity_market(query)
        
        # 2. LLM提取参数
        params_list = self.llm_client.extract_params(query, entity_market_result, system_time)
        
        # 3. 解析并判断
        results = []
        ref_date = datetime.strptime(system_time, "%Y-%m-%d").date() if system_time else date.today()
        
        for params in params_list:
            market = params.get("market", "").lower() if params.get("market") else None
            biz_task = params.get("bizTask")
            time_list = params.get("time", [])
            entity = params.get("entity")
            
            if biz_task == "STATUS" and time_list:
                result = self._judge_status(market, time_list, ref_date)
                result["entity"] = entity
                results.append(result)
            elif biz_task == "COUNT" and time_list:
                result = self._judge_range(market, time_list, ref_date)
                result["entity"] = entity
                results.append(result)
            else:
                results.append({
                    "market": market,
                    "entity": entity,
                    "bizTask": biz_task,
                    "status": "unsupported",
                    "message": f"暂不支持 {biz_task} 任务"
                })
        
        return results
    
    def _judge_status(self, market: str, time_list: List[str], ref_date: date) -> Dict[str, Any]:
        """判断指定日期是否为交易日"""
        if not market:
            return {"market": None, "bizTask": "STATUS", "status": "error", "message": "未指定市场"}
        
        if len(time_list) > 1:
            logger.warning(f"STATUS task expects single time element, got {len(time_list)}, using first element")
        
        time_expr = time_list[0]
        start_date, end_date = parse_time_expression(time_expr, ref_date)
        
        if not end_date:
            return {
                "market": market,
                "bizTask": "STATUS",
                "status": "error",
                "message": f"无法解析时间: {time_expr}"
            }
        
        if start_date and end_date and start_date != end_date:
            logger.warning(f"STATUS task expects single date, got range [{start_date}, {end_date}], using end_date")
        
        target_date = end_date
        is_open = is_market_open(market, target_date)
        
        return {
            "market": market,
            "bizTask": "STATUS",
            "date": target_date.strftime("%Y-%m-%d"),
            "is_trading_day": is_open,
            "status": "success",
            "message": f"{market.upper()}市场在{target_date}{'开市' if is_open else '休市'}"
        }
    
    def _judge_range(self, market: str, time_list: List[str], ref_date: date) -> Dict[str, Any]:
        """查询时间区间内的交易日历"""
        if not market:
            return {"market": None, "bizTask": "COUNT", "status": "error", "message": "未指定市场"}
        
        if len(time_list) == 2:
            start_date, _ = parse_time_expression(time_list[0], ref_date)
            _, end_date = parse_time_expression(time_list[1], ref_date)
        else:
            start_date, end_date = parse_time_expression(time_list[0], ref_date)
        
        if not start_date or not end_date:
            return {
                "market": market,
                "bizTask": "COUNT",
                "status": "error",
                "message": f"无法解析时间区间: {time_list}"
            }
        
        calendar = []
        current = start_date
        trading_days = 0
        
        while current <= end_date:
            is_open = is_market_open(market, current)
            weekday = ["一", "二", "三", "四", "五", "六", "日"][current.weekday()]
            calendar.append({
                "date": current.strftime("%Y-%m-%d"),
                "weekday": f"周{weekday}",
                "is_trading_day": is_open
            })
            if is_open:
                trading_days += 1
            current += timedelta(days=1)
        
        return {
            "market": market,
            "bizTask": "COUNT",
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
            "trading_days_count": trading_days,
            "calendar": calendar,
            "status": "success",
            "message": f"{market.upper()}市场在{start_date}至{end_date}期间共{trading_days}个交易日"
        }


# 便捷函数
def judge_trading_calendar(query: str, system_time: str = None) -> List[Dict[str, Any]]:
    """
    便捷函数：判断交易日历
    
    示例:
        >>> judge_trading_calendar("昨天美股阿里开市了吗，A股开盘不", "2026-02-24")
    """
    judge = TradingCalendarJudge()
    return judge.judge(query, system_time)
