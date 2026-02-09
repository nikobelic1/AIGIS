# -*- coding: utf-8 -*-
"""
数据格式校验模块
用于验证参数数据是否符合Milvus知识库的格式要求
"""

import json
import logging
from typing import Dict, Any, Tuple
from config import FIELD_LIMITS

logger = logging.getLogger(__name__)


class DataValidator:
    """数据格式验证器"""
    
    def __init__(self):
        self.field_limits = FIELD_LIMITS
        
    def validate_document(self, doc_data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        验证文档数据的完整性和格式
        
        Args:
            doc_data: 文档数据字典，必须包含以下字段：
                - Subtask: 子任务描述
                - Tool: 工具名称
                - Tool_description: 工具描述
                - Parameters: 参数（dict或str）
                - Reason: 原因/解释
        
        Returns:
            Tuple[bool, str]: (是否通过验证, 错误信息)
        """
        try:
            # 1. 验证必需字段
            required_fields = ['Subtask', 'Tool', 'Tool_description', 'Parameters', 'Reason']
            
            for field in required_fields:
                if field not in doc_data:
                    return False, f"缺少必需字段: {field}"
                
                if doc_data[field] is None or doc_data[field] == "":
                    return False, f"字段 {field} 不能为空"
            
            # 2. 验证字段类型
            if not isinstance(doc_data['Subtask'], str):
                return False, f"Subtask 必须是字符串类型"
            
            if not isinstance(doc_data['Tool'], str):
                return False, f"Tool 必须是字符串类型"
            
            if not isinstance(doc_data['Tool_description'], str):
                return False, f"Tool_description 必须是字符串类型"
            
            # Parameters可以是dict或str
            if not isinstance(doc_data['Parameters'], (dict, str)):
                return False, f"Parameters 必须是字典或字符串类型"
            
            if not isinstance(doc_data['Reason'], str):
                return False, f"Reason 必须是字符串类型"
            
            # 3. 验证字段长度限制
            if len(doc_data['Subtask']) > self.field_limits['Subtask']:
                return False, f"Subtask 长度超过限制 ({len(doc_data['Subtask'])} > {self.field_limits['Subtask']})"
            
            if len(doc_data['Tool']) > self.field_limits['Tool']:
                return False, f"Tool 长度超过限制 ({len(doc_data['Tool'])} > {self.field_limits['Tool']})"
            
            if len(doc_data['Tool_description']) > self.field_limits['Tool_description']:
                return False, f"Tool_description 长度超过限制 ({len(doc_data['Tool_description'])} > {self.field_limits['Tool_description']})"
            
            # 转换Parameters为字符串进行长度检查
            params_str = json.dumps(doc_data['Parameters'], ensure_ascii=False) if isinstance(doc_data['Parameters'], dict) else str(doc_data['Parameters'])
            if len(params_str) > self.field_limits['Parameters']:
                return False, f"Parameters 长度超过限制 ({len(params_str)} > {self.field_limits['Parameters']})"
            
            if len(doc_data['Reason']) > self.field_limits['Reason']:
                return False, f"Reason 长度超过限制 ({len(doc_data['Reason'])} > {self.field_limits['Reason']})"
            
            logger.info("✅ 数据验证通过")
            return True, "验证通过"
            
        except Exception as e:
            logger.error(f"❌ 数据验证失败: {e}")
            return False, f"验证过程出错: {str(e)}"
    
    def auto_fix_document(self, doc_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        自动修复文档数据（主要是截断过长的字段）
        
        Args:
            doc_data: 原始文档数据
        
        Returns:
            修复后的文档数据
        """
        fixed_data = doc_data.copy()
        
        try:
            # 截断超长字段
            for field in ['Subtask', 'Tool', 'Tool_description', 'Reason']:
                if field in fixed_data and isinstance(fixed_data[field], str):
                    max_len = self.field_limits[field]
                    if len(fixed_data[field]) > max_len:
                        logger.warning(f"⚠️ {field} 字段过长，已截断到 {max_len} 字符")
                        fixed_data[field] = fixed_data[field][:max_len]
            
            # 处理Parameters字段
            if 'Parameters' in fixed_data:
                if isinstance(fixed_data['Parameters'], dict):
                    params_str = json.dumps(fixed_data['Parameters'], ensure_ascii=False)
                else:
                    params_str = str(fixed_data['Parameters'])
                
                if len(params_str) > self.field_limits['Parameters']:
                    logger.warning(f"⚠️ Parameters 字段过长，已截断到 {self.field_limits['Parameters']} 字符")
                    fixed_data['Parameters'] = params_str[:self.field_limits['Parameters']]
            
            logger.info("✅ 数据自动修复完成")
            return fixed_data
            
        except Exception as e:
            logger.error(f"❌ 数据自动修复失败: {e}")
            return doc_data


def validate_and_fix(doc_data: Dict[str, Any]) -> Tuple[bool, Dict[str, Any], str]:
    """
    验证并自动修复文档数据的便捷函数
    
    Args:
        doc_data: 文档数据
    
    Returns:
        Tuple[bool, Dict[str, Any], str]: (是否有效, 修复后的数据, 消息)
    """
    validator = DataValidator()
    
    # 先尝试验证
    is_valid, message = validator.validate_document(doc_data)
    
    if is_valid:
        return True, doc_data, message
    
    # 如果验证失败，尝试自动修复
    logger.info(f"验证失败: {message}，尝试自动修复...")
    fixed_data = validator.auto_fix_document(doc_data)
    
    # 再次验证修复后的数据
    is_valid, message = validator.validate_document(fixed_data)
    
    if is_valid:
        return True, fixed_data, "数据已自动修复并通过验证"
    else:
        return False, fixed_data, f"自动修复后仍未通过验证: {message}"


if __name__ == "__main__":
    # 测试示例
    logging.basicConfig(level=logging.INFO)
    
    test_data = {
        "Subtask": "过滤坡度在9到30度之间的区域。",
        "Tool": "Raster calculator",
        "Tool_description": "QGIS中的栅格计算器是一个强大的工具...",
        "Parameters": {
            "LAYERS": ["path/to/slope.tif"],
            "EXPRESSION": "(\"slope@1\" >= 9) AND (\"slope@1\" <= 30)",
            "OUTPUT": ["path/to/output.tif"]
        },
        "Reason": "表达式使用逻辑AND运算符过滤坡度值在9到30度之间的区域。"
    }
    
    is_valid, fixed_data, message = validate_and_fix(test_data)
    print(f"验证结果: {is_valid}")
    print(f"消息: {message}")
    print(f"修复后数据: {json.dumps(fixed_data, indent=2, ensure_ascii=False)}")
