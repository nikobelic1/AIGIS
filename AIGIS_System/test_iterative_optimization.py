#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试迭代优化机制
"""

from hierarchical_task_decomposition import HierarchicalDecompositionSystem
from test_hierarchical_decomposition import MockHierarchicalDecompositionSystem
from config import DECOMPOSITION_CONFIG
import json

def test_iterative_optimization():
    """测试迭代优化功能"""
    
    # 使用模拟系统测试
    system = MockHierarchicalDecompositionSystem()
    
    # 测试任务
    task = '处理遥感影像数据'
    
    # 从配置读取参数
    max_iterations = DECOMPOSITION_CONFIG["max_optimization_iterations"]
    target_score = DECOMPOSITION_CONFIG["optimization_target_score"]
    
    print('='*70)
    print('🧪 测试迭代优化机制')
    print('='*70)
    print(f'任务: {task}')
    print(f'配置: 最大迭代{max_iterations}次, 目标分数{target_score}')
    print('='*70)
    print()
    
    # 执行分解（启用优化）
    result = system.decompose(task, enable_optimization=True)
    
    print()
    print('='*70)
    print('📊 优化结果分析')
    print('='*70)
    
    # 显示初始评估
    if result.get('evaluation'):
        eval_data = result['evaluation']
        print(f"\n初始评估分数: {eval_data.get('total_score', 0):.2f}")
        print(f"  - 完整性: {eval_data.get('completeness_score', 0):.2f}")
        print(f"  - 逻辑性: {eval_data.get('logical_score', 0):.2f}")
        print(f"  - 粒度: {eval_data.get('granularity_score', 0):.2f}")
    
    # 显示优化历史
    if result.get('optimization_history'):
        print('\n🔄 优化迭代历史:')
        for record in result['optimization_history']:
            before = record.get('before_score', 0)
            after = record.get('after_score', 'N/A')
            status = record.get('status', 'unknown')
            iteration = record.get('iteration', 0)
            opt_type = record.get('type', 'unknown')
            
            status_emoji = '✅' if status == 'success' else '❌'
            
            if after != 'N/A':
                improvement = after - before
                print(f"  {status_emoji} 第{iteration}次 ({opt_type}): {before:.2f} → {after:.2f} (改进: {improvement:+.2f})")
            else:
                print(f"  {status_emoji} 第{iteration}次 ({opt_type}): {before:.2f} → {after}")
        
        # 优化总结
        if result.get('optimization'):
            opt = result['optimization']
            print(f"\n🎯 优化总结:")
            print(f"  总迭代次数: {opt.get('total_iterations', 0)}")
            print(f"  最终分数: {opt.get('final_score', 0):.2f}")
            
            achieved = opt.get('target_achieved', False)
            status_text = '✅ 已达标' if achieved else '⚠️ 未达标（达到最大迭代次数）'
            print(f"  达标状态: {status_text}")
    else:
        print('\n✅ 初始分解已达标，无需优化')
        if result.get('evaluation'):
            print(f"  评估分数: {result['evaluation'].get('total_score', 0):.2f}")
    
    # 显示最终子任务
    print(f"\n📋 最终分解结果 ({len(result.get('level1_subtasks', []))}个子任务):")
    for i, subtask in enumerate(result.get('level1_subtasks', []), 1):
        desc = subtask.get('description', subtask.get('task_description', 'N/A'))
        print(f"  {i}. {desc}")
    
    # 保存结果到文件
    output_file = 'test_iterative_optimization_result.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n💾 完整结果已保存到: {output_file}")
    print('='*70)
    
    return result


if __name__ == '__main__':
    test_iterative_optimization()
