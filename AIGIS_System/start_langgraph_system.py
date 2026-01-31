#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
LangGraph Multi-Agent System - Quick Start Script
LangGraph多智能体系统 - 快速启动脚本
"""

import json
import sys
import argparse
from datetime import datetime
from langgraph_multi_agent_system import run_multi_agent_decomposition
# from langgraph_multi_agent_system_agent3 import run_multi_agent_decomposition

def main():
    parser = argparse.ArgumentParser(
        description="LangGraph Multi-Agent GIS Task Decomposition System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example Usage:
  # Interactive input
  python start_langgraph_system.py
  
  # Command line input
  python start_langgraph_system.py --task "Analyze urban population density and generate heatmap"
  
  # Specify output file
  python start_langgraph_system.py --task "Land use analysis" --output result.json
        """
    )
    
    parser.add_argument(
        '--task', '-t',
        type=str,
        help='GIS task description'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='Output file path (default: auto-generated)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Verbose output mode'
    )
    
    args = parser.parse_args()
    
    # Get task description
    if args.task:
        task = args.task
    else:
        print("=" * 80)
        print("🤖 LangGraph Multi-Agent GIS Task Decomposition System")
        print("=" * 80)
        print("\nPlease enter your GIS task description (multi-line supported, empty line to finish):")
        print("-" * 80)
        
        lines = []
        while True:
            line = input()
            if not line:
                break
            lines.append(line)
        
        task = "\n".join(lines)
        
        if not task.strip():
            print("❌ Error: Task description cannot be empty")
            return 1
    
    print("\n" + "=" * 80)
    print("📝 Task Description:")
    print("=" * 80)
    print(task)
    print("=" * 80)
    
    # Execute decomposition
    try:
        print("\n🚀 Starting task decomposition...")
        print("⏰ Start time:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        print("-" * 80)
        
        result = run_multi_agent_decomposition(task)
        
        print("\n" + "=" * 80)
        print("✅ Task decomposition completed!")
        print("=" * 80)
        
        # Show result summary
        print("\n📊 Decomposition Result Summary:")
        print(f"  • Level-1 subtasks: {len(result['level1_subtasks'])}")
        print(f"  • Level-2 subtasks total: {sum(len(tasks) for tasks in result['level2_subtasks'].values())}")
        
        if args.verbose:
            print("\n📋 Level-1 Subtask List:")
            for i, subtask in enumerate(result['level1_subtasks'], 1):
                desc = subtask.get('description', '')
                task_id = subtask.get('task_id', subtask.get('id', f'task_{i}'))
                print(f"  {i}. [{task_id}] {desc}")
                
                # If there are level-2 subtasks
                if task_id in result['level2_subtasks']:
                    level2 = result['level2_subtasks'][task_id]
                    print(f"     └─ Level-2 subtasks ({len(level2)} tasks):")
                    for j, sub2 in enumerate(level2, 1):
                        print(f"        {i}.{j} {sub2.get('description', '')}")
        
        # Save result
        if args.output:
            output_file = args.output
        else:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = f"langgraph_result_{timestamp}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Complete result saved to: {output_file}")
        print("⏰ Completion time:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        return 0
    
    except KeyboardInterrupt:
        print("\n\n⚠️ User interrupted execution")
        return 130
    
    except Exception as e:
        print(f"\n\n❌ Execution failed: {e}")
        
        if args.verbose:
            import traceback
            print("\nDetailed error information:")
            traceback.print_exc()
        
        return 1


if __name__ == "__main__":
    sys.exit(main())
