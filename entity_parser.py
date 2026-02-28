# -*- encoding: utf-8 -*-
from typing import List
from .entity_market import call_entity_dialog_tags

def extract_entity_market(query: str) -> str:
    """
    从查询中提取实体-市场识别结果
    
    Args:
        query: 用户查询文本
        
    Returns:
        格式化的实体-市场字符串，如 "宁德时代-股票类(A股);东方财富-股票类(A股)"
    """
    result = call_entity_dialog_tags(query)
    if not result or "data" not in result or "entityMetricList" not in result["data"]:
        return None
    
    entity_all = []
    for ele in result["data"]["entityMetricList"]:
        for single_ele in ele:
            if single_ele["entityType"] == "METRIC":
                continue
            main_entity = f"{single_ele['matchWord']}-{single_ele['className']}"
            relation_entity = []
            if not single_ele.get("relationEntities"):
                entity_all.append(main_entity)
                continue
            for single_single_ele in single_ele["relationEntities"]:
                if single_single_ele["relation"] == "多地上市实体信息":
                    relation_entity.append(f"{single_ele['matchWord']}-{single_single_ele['entity']['className']}")
            entity_all.append(main_entity + ";" + ";".join(relation_entity))
    
    return "\n".join(entity_all) if entity_all else None
