# -*- encoding: utf-8 -*-
'''
@文件    :trading_calendar.py
@说明    :
@时间    :2026/02/27 09:42:24
@作者    :lilong
@版本    :1.0
'''

"""
===================================
交易日历模块
============================
1. 按市场（A股/港股/美股/日股）判断当日是否为交易日
2. 按市场时区取"今日"日期，避免服务器 UTC 导致日期错误
3. 支持 per-stock 过滤：只分析当日开市市场的股票

"""

import logging
from datetime import date, datetime
from typing import Optional, Set

logger = logging.getLogger(__name__)

# exchange-calendars 可用性检查
_XCALS_AVAILABLE = False
try:
    import exchange_calendars as xcals
    _XCALS_AVAILABLE = True
except ImportError:
    logger.warning(
        "exchange-calendars 未安装；交易日检查已禁用。"
        "运行: pip install exchange-calendars"
    )

# 市场 -> 交易所代码 (exchange-calendars)
MARKET_EXCHANGE = {"cn": "XSHG", "hk": "XHKG", "us": "XNYS", "jp": "XTKS"}

# 市场 -> IANA 时区（用于获取"今日"日期）
MARKET_TIMEZONE = {
    "cn": "Asia/Shanghai",
    "hk": "Asia/Hong_Kong",
    "us": "America/New_York",
    "jp": "Asia/Tokyo",
}

def is_market_open(market: str, check_date: date) -> bool:
    """
    检查指定市场在给定日期是否开市。

    默认开放策略：如果 exchange-calendars 不可用或日期超出范围，则返回 True。

    Args:
        market: 'cn' | 'hk' | 'us' | 'jp'
        check_date: 要检查的日期

    Returns:
        True 表示交易日（或默认开放），False 表示非交易日
    """
    if not _XCALS_AVAILABLE:
        return True
    ex = MARKET_EXCHANGE.get(market)
    if not ex:
        return True
    try:
        cal = xcals.get_calendar(ex)
        session = datetime(check_date.year, check_date.month, check_date.day)
        return cal.is_session(session)
    except Exception as e:
        logger.warning("trading_calendar.is_market_open fail-open: %s", e)
        return True


def get_open_markets_today() -> Set[str]:
    """
    获取今日开市的市场（按各市场本地时区）。

    Returns:
        今日交易的市场键集合 ('cn', 'hk', 'us', 'jp')
    """
    if not _XCALS_AVAILABLE:
        return {"cn", "hk", "us", "jp"}
    result: Set[str] = set()
    from zoneinfo import ZoneInfo
    for mkt, tz_name in MARKET_TIMEZONE.items():
        try:
            tz = ZoneInfo(tz_name)
            today = datetime.now(tz).date()
            if is_market_open(mkt, today):
                result.add(mkt)
        except Exception as e:
            logger.warning("get_open_markets_today fail-open for %s: %s", mkt, e)
            result.add(mkt)
    return result