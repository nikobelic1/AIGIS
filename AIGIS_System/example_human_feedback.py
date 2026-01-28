"""
人工反馈功能使用示例
演示如何在任务分解中集成人工反馈
"""

from hierarchical_task_decomposition import HierarchicalDecompositionSystem
import json
from datetime import datetime

def example_with_human_feedback():
    """示例1：包含人工反馈的完整流程"""
    print("\n" + "="*70)
    print("示例1：包含人工反馈的任务分解")
    print("="*70)
    
    # 初始化系统，启用人工反馈
    system = HierarchicalDecompositionSystem(
        use_model=False,              # 使用Mock模型用于演示
        enable_human_feedback=True    # 启用人工反馈
    )
    
    # 任务
    task = "Extract building contours from remote sensing images and classify them"
    
    print(f"\n📌 Main Task: {task}")
    print("\n正在执行任务分解（模拟）...")
    print("-" * 70)
    
    # 执行分解，收集反馈
    # 注意：use_model=False时使用Mock系统自动生成结果
    result = system.decompose(
        task=task,
        enable_optimization=True,
        collect_feedback=True  # 启用人工反馈收集
    )
    
    # 显示结果
    print(system.format_output(result))
    
    # 保存结果
    output_file = "decomposition_with_feedback.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n✅ 结果已保存到 {output_file}")
    
    return result


def example_only_automatic_evaluation():
    """示例2：仅使用自动评估（无人工反馈）"""
    print("\n" + "="*70)
    print("示例2：仅自动评估的任务分解")
    print("="*70)
    
    # 初始化系统，不启用人工反馈
    system = HierarchicalDecompositionSystem(
        use_model=False,
        enable_human_feedback=False  # 禁用人工反馈
    )
    
    task = "Design a GIS data processing pipeline"
    
    print(f"\n📌 Main Task: {task}")
    print("\n正在执行任务分解...")
    print("-" * 70)
    
    # 执行分解，不收集反馈
    result = system.decompose(
        task=task,
        enable_optimization=True,
        collect_feedback=False  # 禁用人工反馈
    )
    
    print(system.format_output(result))
    
    return result


def example_feedback_analysis():
    """示例3：反馈数据分析"""
    print("\n" + "="*70)
    print("示例3：人工反馈数据分析")
    print("="*70)
    
    system = HierarchicalDecompositionSystem(
        use_model=False,
        enable_human_feedback=True
    )
    
    # 获取反馈统计
    if system.human_feedback_module:
        stats = system.human_feedback_module.get_feedback_statistics()
        
        print("\n📊 反馈统计信息:")
        print(f"  总反馈数: {stats.get('total_feedbacks', 0)}")
        print(f"  平均完整性评分: {stats.get('avg_completeness', 0):.2f}/10")
        print(f"  平均逻辑性评分: {stats.get('avg_logical', 0):.2f}/10")
        print(f"  平均粒度评分: {stats.get('avg_granularity', 0):.2f}/10")
        print(f"  需要重做的次数: {stats.get('redo_count', 0)}")
        
        # 显示所有历史反馈
        if system.human_feedback_module.feedback_history:
            print("\n📝 最近的反馈记录:")
            for i, fb in enumerate(system.human_feedback_module.feedback_history[-3:], 1):
                print(f"\n  反馈#{i}:")
                print(f"    时间: {fb.get('timestamp', 'N/A')}")
                print(f"    任务ID: {fb.get('task_id', 'N/A')}")
                print(f"    完整性: {fb.get('ratings', {}).get('completeness', 'N/A')}/10")
                print(f"    逻辑性: {fb.get('ratings', {}).get('logical', 'N/A')}/10")
                print(f"    粒度: {fb.get('ratings', {}).get('granularity', 'N/A')}/10")


def example_interactive_workflow():
    """示例4：完整的交互式工作流程"""
    print("\n" + "="*70)
    print("示例4：交互式任务分解工作流程")
    print("="*70)
    print("\n这个示例展示了一个完整的工作流程：")
    print("  1. 任务输入")
    print("  2. 自动分解与评估")
    print("  3. 人工反馈收集")
    print("  4. 基于反馈的优化")
    print("  5. 结果持久化")
    print("\n" + "-"*70)
    
    system = HierarchicalDecompositionSystem(
        use_model=False,
        enable_human_feedback=True
    )
    
    # 多个任务的批处理
    tasks = [
        "Extract water bodies from remote sensing images",
        "Conduct vegetation coverage assessment",
        "Detect building changes"
    ]
    
    all_results = {}
    
    for task in tasks:
        print(f"\nProcessing Task: {task}")
        print("-" * 50)
        
        result = system.decompose(
            task=task,
            enable_optimization=True,
            collect_feedback=True
        )
        
        all_results[task] = {
            "status": "completed",
            "level1_count": len(result.get("level1_subtasks", [])),
            "evaluation_score": result.get("evaluation", {}).get("total_score", 0),
            "has_feedback": bool(result.get("human_feedback")),
            "feedback_score": result.get("feedback_analysis", {}).get("feedback_score", 0)
        }
    
    # 批处理结果总结
    print("\n" + "="*70)
    print("批处理结果总结")
    print("="*70)
    
    for task, info in all_results.items():
        print(f"\nTask: {task}")
        print(f"  Status: {info['status']}")
        print(f"  Level 1 subtasks: {info['level1_count']}")
        print(f"  Auto evaluation score: {info['evaluation_score']:.2f}")
        if info['has_feedback']:
            print(f"  Human feedback score: {info['feedback_score']:.2f}")
    
    # 保存所有结果
    with open("batch_results.json", 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    print(f"\n✅ 批处理结果已保存到 batch_results.json")


def example_feedback_driven_optimization():
    """示例5：反馈驱动的优化演示"""
    print("\n" + "="*70)
    print("示例5：反馈驱动的优化机制")
    print("="*70)
    print("\n当系统分解分数低于0.85，或用户标记'需要重做'时，")
    print("系统会自动触发优化智能体，基于反馈生成改进方案。")
    print("\n" + "-"*70)
    
    system = HierarchicalDecompositionSystem(
        use_model=False,
        enable_human_feedback=True
    )
    
    task = "Build a complete image processing pipeline"
    
    print(f"\n📌 Main Task: {task}")
    print("\n第1轮：初始分解")
    
    result = system.decompose(
        task=task,
        enable_optimization=True,
        collect_feedback=True
    )
    
    # 检查是否触发了优化
    if result.get("optimization"):
        print("\n✅ 触发了优化阶段")
        print(f"原始分解子任务数: {len(result.get('level1_subtasks', []))}")
        if result["optimization"].get("optimized_subtasks"):
            print(f"优化后子任务数: {len(result['optimization']['optimized_subtasks'])}")
    else:
        print("\n⏹️  未触发优化（分数已足够高或未标记重做）")
    
    return result


def create_demo_summary():
    """创建演示总结文档"""
    summary = """
# 人工反馈功能演示指南

## 功能概述

人工反馈模块为任务分解系统增加了专家知识的融合能力。用户可以：

1. **多维度评分**：对完整性、逻辑性、粒度进行0-10分的评分
2. **文本反馈**：提供改进建议和问题描述
3. **决策反馈**：告知系统是否需要重新分解
4. **反馈持久化**：所有反馈被保存并用于改进

## 工作流程

### 基本流程
```
初始分解 → 自动评估 → [展示结果] → 用户评分 → 优化/输出
                      ↑                         ↓
                      └─────── 反馈融合 ────────┘
```

### 人工反馈的触发点

1. **分解完成后**：系统展示分解结果
2. **自动评估后**：展示自动评估分数
3. **用户交互**：收集用户的多维度评分
4. **反馈分析**：计算反馈分数和改进建议
5. **条件决策**：
   - 如果用户标记"需要重做" → 触发优化
   - 如果系统评分 < 0.85 + 用户反馈 < 0.85 → 触发优化
   - 否则直接输出结果

## 使用示例

### 简单用法
```python
from hierarchical_task_decomposition import HierarchicalDecompositionSystem

# 创建系统实例，启用人工反馈
system = HierarchicalDecompositionSystem(
    use_model=False,              # 演示模式
    enable_human_feedback=True    # 启用人工反馈
)

# 执行任务分解，收集人工反馈
result = system.decompose(
    task="你的任务",
    enable_optimization=True,
    collect_feedback=True
)

# 显示结果
print(system.format_output(result))
```

### 获取反馈统计
```python
# 获取历史反馈统计
stats = system.human_feedback_module.get_feedback_statistics()
print(f"总反馈数: {stats['total_feedbacks']}")
print(f"平均完整性评分: {stats['avg_completeness']}/10")
```

## 反馈数据格式

反馈被保存为JSON格式：

```json
{
  "task_id": "string",
  "timestamp": "ISO格式时间",
  "original_decomposition": [任务列表],
  "user_feedback": {
    "suggestions": "用户的改进建议",
    "problems": "发现的问题",
    "need_redo": true/false
  },
  "ratings": {
    "completeness": 7,
    "logical": 8,
    "granularity": 6
  }
}
```

## 反馈分析结果

```json
{
  "avg_completeness": 0.7,      // 完整性评分0-1
  "avg_logical": 0.8,           // 逻辑性评分0-1
  "avg_granularity": 0.6,       // 粒度评分0-1
  "feedback_score": 0.72,       // 加权综合分数
  "suggestions": "string",      // 改进建议
  "problems": "string",         // 问题描述
  "need_redo": boolean          // 是否需要重做
}
```

### 反馈分数计算

$$feedback\_score = 0.4 \\times completeness + 0.35 \\times logical + 0.25 \\times granularity$$

其中各项评分先从0-10归一化到0-1。

## 高级特性

### 1. 反馈驱动的优化
当反馈分数低于0.85时，系统自动触发优化智能体。
优化智能体会：
- 分析反馈中的具体问题
- 融合自动评估结果
- 调整分解方案
- 输出改进结果

### 2. 反馈历史追踪
所有反馈被保存在 `human_feedback.json` 中，支持：
- 历史查询
- 趋势分析
- 质量改进跟踪

### 3. 多任务批处理
支持对多个任务进行批处理，并为每个任务收集独立反馈。

## 实际应用场景

### 场景1：关键任务验证
对于重要的任务分解，在自动分解后让专家进行反馈，确保方案的正确性。

### 场景2：迭代改进
通过多轮的自动分解+人工反馈，逐步优化分解方案。

### 场景3：质量保证
对生成的分解结果进行系统的质量评估，建立反馈库用于训练改进。

### 场景4：知识积累
反馈数据可用于分析系统的薄弱环节，指导模型微调方向。

## 配置建议

根据应用场景选择合适的配置：

### 配置A：完全自动（高效率）
```python
system = HierarchicalDecompositionSystem(
    use_model=True,
    enable_human_feedback=False
)
result = system.decompose(task, collect_feedback=False)
```

### 配置B：自动+抽样反馈（平衡）
```python
system = HierarchicalDecompositionSystem(
    use_model=True,
    enable_human_feedback=True
)
# 只对部分重要任务收集反馈
result = system.decompose(task, collect_feedback=is_important)
```

### 配置C：完全人工验证（高质量）
```python
system = HierarchicalDecompositionSystem(
    use_model=True,
    enable_human_feedback=True
)
result = system.decompose(task, collect_feedback=True)
```

## 常见问题

Q: 人工反馈会延长处理时间吗？
A: 是的，会等待用户输入。建议只在关键任务上启用人工反馈。

Q: 反馈数据如何使用？
A: 可用于分析系统性能、训练改进、指导后续优化。

Q: 支持批量反馈吗？
A: 支持，可以对多个任务进行循环处理，每个任务独立收集反馈。

Q: 如何禁用人工反馈？
A: 在 decompose() 中传入 collect_feedback=False

## 执行演示

运行脚本查看实际效果：

```bash
python example_human_feedback.py
```

这将执行5个不同的示例，展示人工反馈的各种用法。
"""
    
    with open("人工反馈功能说明.md", 'w', encoding='utf-8') as f:
        f.write(summary)
    
    print("✅ 人工反馈功能说明已生成: 人工反馈功能说明.md")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("多智能体任务分解系统 - 人工反馈功能演示")
    print("="*70)
    
    print("\n选择要运行的示例:")
    print("1. 包含人工反馈的完整流程")
    print("2. 仅自动评估（无人工反馈）")
    print("3. 反馈数据分析")
    print("4. 交互式工作流程")
    print("5. 反馈驱动的优化演示")
    print("6. 生成所有示例演示")
    print("0. 退出")
    
    # 演示模式：自动运行所有示例
    print("\n"*1 + "执行所有示例演示...\n")
    
    try:
        # 示例1
        example_with_human_feedback()
        
        # 示例2
        example_only_automatic_evaluation()
        
        # 示例3
        example_feedback_analysis()
        
        # 示例4
        example_interactive_workflow()
        
        # 示例5
        example_feedback_driven_optimization()
        
        # 生成说明文档
        create_demo_summary()
        
        print("\n" + "="*70)
        print("✅ 所有演示已完成！")
        print("="*70)
        print("\n已生成的文件:")
        print("  - decomposition_with_feedback.json (示例1的结果)")
        print("  - batch_results.json (示例4的批处理结果)")
        print("  - human_feedback.json (反馈历史数据库)")
        print("  - 人工反馈功能说明.md (功能详细说明)")
        
    except Exception as e:
        print(f"\n❌ 执行出错: {e}")
        import traceback
        traceback.print_exc()
