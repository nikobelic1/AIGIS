#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
迭代式人工反馈示例
演示改进后的人机协作机制：支持多轮反馈循环，直到用户满意
"""

from hierarchical_task_decomposition import HierarchicalDecompositionSystem
import json

def main():
    # 初始化系统（启用人工反馈）
    system = HierarchicalDecompositionSystem(
        use_model=True,
        enable_human_feedback=True  # 启用人工反馈
    )
    
    # 测试任务
    test_task = "基于遥感影像提取城市建筑物，并分析其空间分布特征"
    
    print("="*70)
    print("🚀 迭代式人工反馈测试")
    print("="*70)
    print(f"\n📝 测试任务: {test_task}")
    print("\n💡 提示:")
    print("  - 系统会展示分解结果并请您评分")
    print("  - 如果不满意，输入 'y' 触发优化")
    print("  - 优化后会再次展示结果供您评价")
    print("  - 循环最多5轮，或您输入 'n' 表示满意即可结束")
    print("="*70)
    
    # 执行分解（启用优化和人工反馈收集）
    result = system.decompose(
        task=test_task,
        enable_optimization=False,  # 关闭自动优化，使用人工反馈驱动
        collect_feedback=True       # 启用人工反馈收集
    )
    
    # 格式化输出结果
    print("\n" + "="*70)
    print("📊 最终结果摘要")
    print("="*70)
    
    print(f"\n主任务: {result['main_task']}")
    
    print(f"\n一级子任务 (共{len(result['level1_subtasks'])}个):")
    for i, subtask in enumerate(result['level1_subtasks'], 1):
        desc = subtask.get('description', subtask.get('task_description', ''))
        print(f"  {i}. {desc}")
    
    # 反馈统计
    if result.get('human_feedback'):
        feedback_count = len(result['human_feedback'])
        print(f"\n👤 反馈轮次: {feedback_count}轮")
        
        print(f"\n📈 反馈演变:")
        for i, fb in enumerate(result['human_feedback'], 1):
            ratings = fb['ratings']
            need_redo = fb['user_feedback'].get('need_redo', False)
            avg_score = (ratings['completeness'] + ratings['logical'] + ratings['granularity']) / 30  # 归一化到0-1
            print(f"  第{i}轮: 综合评分 {avg_score:.2f} | 需要重做: {'是' if need_redo else '否'}")
        
        # 最终反馈
        final_analysis = result.get('feedback_analysis', {})
        print(f"\n✅ 最终用户满意度:")
        print(f"  完整性: {final_analysis.get('avg_completeness', 0):.2f}/1.0")
        print(f"  逻辑性: {final_analysis.get('avg_logical', 0):.2f}/1.0")
        print(f"  粒度: {final_analysis.get('avg_granularity', 0):.2f}/1.0")
        print(f"  综合: {final_analysis.get('feedback_score', 0):.2f}/1.0")
    
    # 优化历史
    if result.get('optimization_history'):
        print(f"\n⚙️ 优化历史 (共{len(result['optimization_history'])}次):")
        for opt in result['optimization_history']:
            print(f"  第{opt['iteration']}次: {opt['type']} | 优化前 {opt['before_score']:.2f}")
    
    # 保存详细结果
    output_file = f"iterative_feedback_result_{result['timestamp']}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 详细结果已保存到: {output_file}")
    print("="*70)


if __name__ == "__main__":
    main()
