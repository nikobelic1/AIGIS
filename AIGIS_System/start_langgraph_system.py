#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
LangGraph多智能体系统 - 快速启动脚本
"""

import json
import sys
import argparse
from datetime import datetime
from langgraph_multi_agent_system import run_multi_agent_decomposition

def main():
    parser = argparse.ArgumentParser(
        description="LangGraph多智能体GIS任务分解系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 交互式输入
  python start_langgraph_system.py
  
  # 从命令行参数输入
  python start_langgraph_system.py --task "分析城市人口密度并生成热力图"
  
  # 指定输出文件
  python start_langgraph_system.py --task "土地利用分析" --output result.json
        """
    )
    
    parser.add_argument(
        '--task', '-t',
        type=str,
        help='GIS任务描述'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='输出文件路径（默认自动生成）'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='详细输出模式'
    )
    
    args = parser.parse_args()
    
    # 获取任务描述
    if args.task:
        task = args.task
    else:
        print("=" * 80)
        print("🤖 LangGraph多智能体GIS任务分解系统")
        print("=" * 80)
        print("\n请输入您的GIS任务描述（支持多行，输入空行结束）:")
        print("-" * 80)
        
        lines = []
        while True:
            line = input()
            if not line:
                break
            lines.append(line)
        
        task = "\n".join(lines)
        
        if not task.strip():
            print("❌ 错误: 任务描述不能为空")
            return 1
    
    print("\n" + "=" * 80)
    print("📝 任务描述:")
    print("=" * 80)
    print(task)
    print("=" * 80)
    
    # 执行分解
    try:
        print("\n🚀 开始执行任务分解...")
        print("⏰ 开始时间:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        print("-" * 80)
        
        result = run_multi_agent_decomposition(task)
        
        print("\n" + "=" * 80)
        print("✅ 任务分解完成！")
        print("=" * 80)
        
        # 显示结果摘要
        print("\n📊 分解结果摘要:")
        print(f"  • 一级子任务数量: {len(result['level1_subtasks'])}")
        print(f"  • 二级子任务总数: {sum(len(tasks) for tasks in result['level2_subtasks'].values())}")
        
        if args.verbose:
            print("\n📋 一级子任务列表:")
            for i, subtask in enumerate(result['level1_subtasks'], 1):
                desc = subtask.get('description', '')
                task_id = subtask.get('task_id', subtask.get('id', f'task_{i}'))
                print(f"  {i}. [{task_id}] {desc}")
                
                # 如果有二级子任务
                if task_id in result['level2_subtasks']:
                    level2 = result['level2_subtasks'][task_id]
                    print(f"     └─ 二级子任务 ({len(level2)}个):")
                    for j, sub2 in enumerate(level2, 1):
                        print(f"        {i}.{j} {sub2.get('description', '')}")
        
        # 保存结果
        if args.output:
            output_file = args.output
        else:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = f"langgraph_result_{timestamp}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 完整结果已保存到: {output_file}")
        print("⏰ 完成时间:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        return 0
    
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断执行")
        return 130
    
    except Exception as e:
        print(f"\n\n❌ 执行失败: {e}")
        
        if args.verbose:
            import traceback
            print("\n详细错误信息:")
            traceback.print_exc()
        
        return 1


if __name__ == "__main__":
    sys.exit(main())
