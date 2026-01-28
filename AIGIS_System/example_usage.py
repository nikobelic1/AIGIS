# -*- coding: utf-8 -*-
"""
快速开始示例 - 多智能体分层任务拆解系统
"""

from hierarchical_task_decomposition import HierarchicalDecompositionSystem
import json


def example_simulate_mode():
    """模拟模式示例 - 不需要加载真实模型"""
    print("="*70)
    print("示例1: 模拟模式（快速演示，不加载GPU模型）")
    print("="*70 + "\n")
    
    # 创建模拟系统
    from test_hierarchical_decomposition import MockHierarchicalDecompositionSystem
    
    system = MockHierarchicalDecompositionSystem()
    
    # 输入任务
    task = "Extract water features from Landsat-8 remote sensing imagery and generate water distribution maps"
    
    # 执行分解
    result = system.decompose(task)
    
    # 输出结果
    print(system.format_output(result))
    
    # 保存结果
    with open("example_result.json", 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print("✅ 结果已保存到 example_result.json")


def example_real_model():
    """真实模型模式示例 - 需要GPU和模型文件"""
    print("="*70)
    print("示例2: 真实模型模式（需要GPU和模型文件）")
    print("="*70 + "\n")
    
    try:
        # 创建真实系统（启用人工反馈）
        system = HierarchicalDecompositionSystem(use_model=True, enable_human_feedback=True)
        
        # 输入任务
        task = "Generate shaded contour lines from DEM data."
        
        # 执行分解（启用人工反馈）
        result = system.decompose(task, collect_feedback=True)
        
        # 输出结果
        print(system.format_output(result))
        
        # 保存结果
        with open("example_result_real.json", 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print("✅ 结果已保存到 example_result_real.json")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Please ensure:")
        print("  1. GPU is available")
        print("  2. Model files exist at the configured path")
        print("  3. All dependencies are installed")


def example_custom_task():
    """自定义任务示例"""
    print("="*70)
    print("示例3: 自定义任务处理")
    print("="*70 + "\n")
    
    from test_hierarchical_decomposition import MockHierarchicalDecompositionSystem
    
    system = MockHierarchicalDecompositionSystem()
    
    # 定义多个自定义任务
    custom_tasks = [
        "Conduct flash flood disaster risk assessment using DEM data",
        "Monitor and analyze urban heat island effects",
    ]
    
    all_results = []
    
    for i, task in enumerate(custom_tasks, 1):
        print(f"\nProcessing Task {i}/{len(custom_tasks)}:")
        print(f"  Task: {task}\n")
        
        # 执行分解
        result = system.decompose(task, enable_optimization=True)
        all_results.append(result)
        
        # 输出摘要
        print(f"  Level 1 subtasks: {len(result.get('level1_subtasks', []))}")
        print(f"  Evaluation score: {result.get('evaluation', {}).get('total_score', 'N/A')}")
        if result.get('level2_subtasks'):
            print(f"  Level 2 decompositions: {len(result.get('level2_subtasks', {}))}")
    
    # 保存所有结果
    with open("custom_tasks_results.json", 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ All tasks processed, results saved to custom_tasks_results.json")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "1":
            example_simulate_mode()
        elif sys.argv[1] == "2":
            example_real_model()
        elif sys.argv[1] == "3":
            example_custom_task()
        else:
            print("Usage: python example_usage.py [1|2|3]")
            print("  1 - Simulate mode example")
            print("  2 - Real model example")
            print("  3 - Custom task example")
    else:
        # 默认运行模拟模式
        example_simulate_mode()
