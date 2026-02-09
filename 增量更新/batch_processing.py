# -*- coding: utf-8 -*-
"""
批量处理脚本
从JSON文件中读取多个任务，批量生成参数并更新知识库
"""

import json
import logging
import os
from datetime import datetime

from human_feedback_workflow import ParameterGeneratorWorkflow
from data_validator import validate_and_fix

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('batch_processing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def batch_process_from_file(input_file: str, save_to_kb: bool = True):
    """
    从JSON文件批量处理任务
    
    Args:
        input_file: 输入文件路径，JSON格式：
            [
                {
                    "Subtask": "子任务描述",
                    "Tool": "工具名称",
                    "Tool_description": "工具描述",
                    "Parameters": {...},
                    "Reason": "原因说明"
                },
                ...
            ]
        save_to_kb: 是否保存到知识库
    """
    logger.info("=" * 80)
    logger.info("📦 开始批量处理")
    logger.info("=" * 80)
    
    # 读取输入文件
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            tasks = json.load(f)
        
        logger.info(f"✅ 成功读取 {len(tasks)} 个任务")
        
    except Exception as e:
        logger.error(f"❌ 读取文件失败: {e}")
        return
    
    # 初始化工作流
    workflow = ParameterGeneratorWorkflow()
    
    # 统计
    success_count = 0
    failed_count = 0
    results = []
    
    # 逐个处理
    for idx, task in enumerate(tasks):
        logger.info(f"\n{'=' * 80}")
        logger.info(f"处理任务 {idx + 1}/{len(tasks)}")
        logger.info(f"{'=' * 80}")
        
        try:
            # 验证数据
            is_valid, fixed_data, message = validate_and_fix(task)
            
            if not is_valid:
                logger.error(f"❌ 任务 {idx + 1} 验证失败: {message}")
                failed_count += 1
                results.append({
                    "task_index": idx + 1,
                    "status": "failed",
                    "reason": message
                })
                continue
            
            # 更新知识库
            if save_to_kb and workflow.milvus_updater:
                success = workflow.milvus_updater.insert_document(fixed_data)
                
                if success:
                    logger.info(f"✅ 任务 {idx + 1} 处理成功")
                    success_count += 1
                    results.append({
                        "task_index": idx + 1,
                        "status": "success",
                        "data": fixed_data
                    })
                else:
                    logger.error(f"❌ 任务 {idx + 1} 插入知识库失败")
                    failed_count += 1
                    results.append({
                        "task_index": idx + 1,
                        "status": "failed",
                        "reason": "知识库插入失败"
                    })
            else:
                logger.info(f"ℹ️ 任务 {idx + 1} 验证通过（未保存到知识库）")
                success_count += 1
                results.append({
                    "task_index": idx + 1,
                    "status": "validated",
                    "data": fixed_data
                })
        
        except Exception as e:
            logger.error(f"❌ 任务 {idx + 1} 处理失败: {e}")
            failed_count += 1
            results.append({
                "task_index": idx + 1,
                "status": "error",
                "reason": str(e)
            })
    
    # 保存结果
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f"outputs/batch_results_{timestamp}.json"
    
    os.makedirs('outputs', exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    # 打印统计
    logger.info("\n" + "=" * 80)
    logger.info("📊 批量处理完成")
    logger.info("=" * 80)
    logger.info(f"总任务数: {len(tasks)}")
    logger.info(f"成功: {success_count}")
    logger.info(f"失败: {failed_count}")
    logger.info(f"结果保存到: {output_file}")
    logger.info("=" * 80)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python batch_processing.py <输入JSON文件> [--no-kb]")
        print("示例: python batch_processing.py tasks.json")
        print("示例: python batch_processing.py tasks.json --no-kb  # 仅验证，不保存到知识库")
        sys.exit(1)
    
    input_file = sys.argv[1]
    save_to_kb = '--no-kb' not in sys.argv
    
    batch_process_from_file(input_file, save_to_kb)
