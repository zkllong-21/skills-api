# -*- encoding: utf-8 -*-
"""
交易日历判断服务使用示例
"""
import sys
sys.path.append(r"C:\Users\Administrator\Desktop\pull\new\nanobot\nanobot\skills\judge_trading_calendar")
from .judge_service import judge_trading_calendar

# # 示例1: 判断昨天美股和A股是否开市
# result = judge_trading_calendar(
#     query="昨天美股阿里开市了吗，A股开盘不",
#     system_time="2026-02-24"
# )
# print("示例1结果:", result)

# # 示例2: 判断港股某日是否交易日
# result = judge_trading_calendar(
#     query="港股宁德时代12月25号是交易日嘛",
#     system_time="2026-02-01"
# )
# print("\n示例2结果:", result)

# 示例3: 判断日本股市下周一是否开盘
result = judge_trading_calendar(
    query="最近一个月A股开盘时间",
    system_time="2026-02-01"
)
print("\n示例3结果:", result)
