# -*- encoding: utf-8 -*-
import requests
from typing import Optional, Dict, Any


def call_entity_dialog_tags(
    content: str,
    type_codes: str = "002,005002,005003,006001,006002,006009,006010,006011,005202,005203,005204,016,001001,001002,003007,003005,003002,003003,003008,003006,003004,003001,003200,003100,007,008,004,010,003300,003400,003500,003600,003700",
    same_offset_merge: bool = True,
    correct: bool = True
) -> Optional[Dict[str, Any]]:
    """
    调用实体识别服务 dialogTagsV3
    
    Args:
        content: 待识别文本内容
        type_codes: 实体类型编码字符串（逗号分隔）
        same_offset_merge: 是否合并相同offset实体
        correct: 是否启用纠错
        timeout: 请求超时时间（秒）
        
    Returns:
        返回服务JSON结果，异常时返回 None
    """
    
    payload = {
        "content": content,
        "typeCodes": type_codes,
        "sameOffsetMerge": same_offset_merge,
        "correct": correct
    }
    
    try:
        response = requests.post(
            "http://test-entity-service.bdeastmoney.net/entity/dialogTagsV3",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()
    
    except Exception:
        return None