#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GIS任务分解多智能体系统 - 交互式启动器
Interactive Task Decomposer for GIS Applications

使用方法：
python start_gis_task_decomposer.py
"""

import sys
import os
import json
from datetime import datetime
from hierarchical_task_decomposition import HierarchicalDecompositionSystem

def print_banner():
    """打印系统横幅"""
    print("\n" + "="*80)
    print("🌍 GIS任务分解多智能体系统 (GIS Task Decomposition Multi-Agent System)")
    print("="*80)
    print("📌 功能：智能分层任务分解 + RAG知识检索 + 人工反馈融合")
    print("🤖 架构：Supervisor模式 (TaskDecomposer + Evaluator + Optimizer + HumanFeedback)")
    print("💡 模型：Phi-3-small-128k-instruct + LoRA微调")
    print("="*80 + "\n")

def print_examples():
    """打印任务示例"""
    examples = [
        "Extract water features from Landsat-8 satellite imagery",
        "Conduct urban heat island analysis using thermal remote sensing data",
        "Monitor forest fire risk assessment using multi-temporal satellite data",
        "Analyze vegetation coverage change trends over the past decade",
        "Create digital elevation model from contour line data",
        "Assess flood risk mapping using DEM and precipitation data",
        "Classify urban land use patterns from high-resolution imagery",
        "Monitor air quality using satellite sensor data"
    ]
    
    print("💡 **GIS任务示例** (您可以参考或直接输入):")
    print("-" * 60)
    for i, example in enumerate(examples, 1):
        print(f"  {i}. {example}")
    print("-" * 60 + "\n")

def get_system_config():
    """获取系统配置"""
    print("⚙️ **系统配置选择**:")
    print("1. 真实模型模式 (需要GPU, 完整功能)")
    print("2. 模拟模式 (无需GPU, 快速演示)\n")
    
    while True:
        choice = input("请选择模式 (1/2, 默认1): ").strip() or "1"
        if choice in ["1", "2"]:
            break
        print("❌ 请输入1或2")
    
    use_model = choice == "1"
    
    print("\n🤝 **人工反馈设置**:")
    print("1. 启用 (系统会询问您的反馈)")
    print("2. 禁用 (仅自动处理)")
    
    while True:
        feedback_choice = input("是否启用人工反馈? (1/2, 默认1): ").strip() or "1"
        if feedback_choice in ["1", "2"]:
            break
        print("❌ 请输入1或2")
    
    enable_feedback = feedback_choice == "1"
    
    return use_model, enable_feedback

def save_result(result, task):
    """保存分解结果"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"task_decomposition_{timestamp}.json"
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n💾 **结果已保存**: {filename}")
        return filename
    except Exception as e:
        print(f"❌ 保存失败: {e}")
        return None

def main():
    """主函数"""
    try:
        # 显示横幅
        print_banner()
        
        # 显示示例
        print_examples()
        
        # 获取配置
        use_model, enable_feedback = get_system_config()
        
        # 初始化系统
        print(f"\n🚀 **初始化系统** (模型模式: {'真实' if use_model else '模拟'}, "
              f"人工反馈: {'启用' if enable_feedback else '禁用'})")
        print("⏳ 正在加载...")
        
        try:
            system = HierarchicalDecompositionSystem(
                use_model=use_model,
                enable_human_feedback=enable_feedback
            )
            print("✅ 系统初始化成功!")
        except Exception as e:
            print(f"❌ 系统初始化失败: {e}")
            if use_model:
                print("\n💡 建议:")
                print("  1. 确保GPU可用 (nvidia-smi)")
                print("  2. 检查模型文件路径")
                print("  3. 尝试使用模拟模式 (选择2)")
            return
        
        # 主循环
        print("\n" + "="*80)
        print("📝 **开始任务分解** (输入'quit'或'exit'退出)")
        print("="*80)
        
        while True:
            print()
            task = input("🎯 请输入您的GIS任务描述: ").strip()
            
            # 检查退出条件
            if task.lower() in ['quit', 'exit', 'q', '退出']:
                print("\n👋 谢谢使用！再见！")
                break
            
            # 检查空输入
            if not task:
                print("❌ 任务描述不能为空，请重新输入。")
                continue
            
            # 执行分解
            print(f"\n🔄 **正在分解任务**: {task}")
            print("⏳ 处理中...")
            print("-" * 80)
            
            try:
                result = system.decompose(
                    task=task,
                    enable_optimization=True,
                    collect_feedback=enable_feedback
                )
                
                # 显示结果
                print(system.format_output(result))
                
                # 保存结果
                filename = save_result(result, task)
                
                # 询问是否继续
                print("\n" + "="*60)
                continue_choice = input("是否继续分解其他任务? (y/n, 默认y): ").strip().lower()
                if continue_choice in ['n', 'no', '否']:
                    print("\n👋 谢谢使用！")
                    break
                
            except KeyboardInterrupt:
                print("\n\n⚠️ 用户中断操作")
                break
            except Exception as e:
                print(f"\n❌ 分解过程出错: {e}")
                print("💡 请尝试重新描述任务或检查系统状态")
    
    except KeyboardInterrupt:
        print("\n\n👋 程序已退出")
    except Exception as e:
        print(f"\n❌ 程序异常: {e}")

if __name__ == "__main__":
    main()