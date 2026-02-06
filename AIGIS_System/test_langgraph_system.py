# -*- coding: utf-8 -*-
"""
LangGraph Multi-Agent System - Test Suite
LangGraph多智能体系统 - 测试套件
"""

import json
import sys
from datetime import datetime
from 大论文实验补齐.AIGIS_System.langgraph_multi_agent_system_agent3 import run_multi_agent_decomposition

def test_basic_decomposition():
    """
    Basic test: Simple GIS task
    基础测试：简单的GIS任务
    """
    print("=" * 80)
    print("Test 1: Basic GIS Task Decomposition")
    print("=" * 80)
    
    task = "分析某城市的人口密度分布并生成热力图"
    
    try:
        result = run_multi_agent_decomposition(task)
        
        print("\n✅ Test passed!")
        print("\n📊 Decomposition Result:")
        print(f"Level-1 subtasks: {len(result['level1_subtasks'])}")
        print(f"Level-2 subtasks: {sum(len(tasks) for tasks in result['level2_subtasks'].values())}")
        
        # Save result
        output_file = f"test_result_basic_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Result saved to: {output_file}")
        
        return True
    
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_complex_decomposition():
    """
    Complex test: Multi-step GIS task
    复杂测试：多步骤GIS任务
    """
    print("\n" + "=" * 80)
    print("Test 2: Complex GIS Task Decomposition")
    print("=" * 80)
    
    task = """对某地区进行土地利用分析：
1. 加载遥感影像和矢量边界数据
2. 进行图像预处理和分类
3. 提取土地利用类型
4. 计算各类型面积和占比
5. 生成分析报告和专题地图"""
    
    try:
        result = run_multi_agent_decomposition(task)
        
        print("\n✅ Test passed!")
        print("\n📊 Decomposition Result:")
        print(f"Level-1 subtasks: {len(result['level1_subtasks'])}")
        
        # Display level-1 subtasks
        print("\nLevel-1 Subtask List:")
        for i, subtask in enumerate(result['level1_subtasks'], 1):
            print(f"  {i}. {subtask.get('description', '')}")
        
        print(f"\nLevel-2 Decomposition Status:")
        for task_id, subtasks in result['level2_subtasks'].items():
            print(f"  {task_id}: {len(subtasks)} level-2 subtasks")
        
        # Save result
        output_file = f"test_result_complex_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Result saved to: {output_file}")
        
        return True
    
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_simple_task():
    """
    Simple task test: Verify cases without level-2 decomposition
    简单任务测试：验证无需二级分解的情况
    """
    print("\n" + "=" * 80)
    print("Test 3: Simple Task (No Level-2 Decomposition)")
    print("=" * 80)
    
    task = "加载shapefile文件并显示"
    
    try:
        result = run_multi_agent_decomposition(task)
        
        print("\n✅ Test passed!")
        print("\n📊 Decomposition Result:")
        print(f"Level-1 subtasks: {len(result['level1_subtasks'])}")
        print(f"Tasks needing level-2 decomposition: {len(result['level2_subtasks'])}")
        
        if len(result['level2_subtasks']) == 0:
            print("✅ Correctly identified: Simple task needs no level-2 decomposition")
        
        # Save result
        output_file = f"test_result_simple_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Result saved to: {output_file}")
        
        return True
    
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests - 运行所有测试"""
    print("🚀 Starting LangGraph Multi-Agent System Test")
    print(f"⏰ Test time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = []
    
    # Run tests
    print("\n" + "=" * 80)
    print("Starting test process...")
    print("=" * 80)
    
    # Test 1: Basic task
    results.append(("Basic Task Test", test_basic_decomposition()))
    
    # Test 2: Complex task
    results.append(("Complex Task Test", test_complex_decomposition()))
    
    # Test 3: Simple task
    results.append(("Simple Task Test", test_simple_task()))
    
    # Summary
    print("\n" + "=" * 80)
    print("📋 Test Result Summary")
    print("=" * 80)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total = len(results)
    passed = sum(1 for _, success in results if success)
    
    print(f"\nTotal: {passed}/{total} passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️ {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
