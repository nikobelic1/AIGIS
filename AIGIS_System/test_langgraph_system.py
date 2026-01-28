# -*- coding: utf-8 -*-
"""
LangGraph多智能体系统测试脚本
"""

import json
import sys
from datetime import datetime
from langgraph_multi_agent_system import run_multi_agent_decomposition

def test_basic_decomposition():
    """基础测试：简单的GIS任务"""
    print("=" * 80)
    print("测试1: 基础GIS任务分解")
    print("=" * 80)
    
    task = "分析某城市的人口密度分布并生成热力图"
    
    try:
        result = run_multi_agent_decomposition(task)
        
        print("\n✅ 测试成功！")
        print("\n📊 分解结果:")
        print(f"一级子任务数量: {len(result['level1_subtasks'])}")
        print(f"二级子任务数量: {sum(len(tasks) for tasks in result['level2_subtasks'].values())}")
        
        # 保存结果
        output_file = f"test_result_basic_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n💾 结果已保存到: {output_file}")
        
        return True
    
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_complex_decomposition():
    """复杂测试：多步骤GIS任务"""
    print("\n" + "=" * 80)
    print("测试2: 复杂GIS任务分解")
    print("=" * 80)
    
    task = """对某地区进行土地利用分析：
1. 加载遥感影像和矢量边界数据
2. 进行图像预处理和分类
3. 提取土地利用类型
4. 计算各类型面积和占比
5. 生成分析报告和专题地图"""
    
    try:
        result = run_multi_agent_decomposition(task)
        
        print("\n✅ 测试成功！")
        print("\n📊 分解结果:")
        print(f"一级子任务数量: {len(result['level1_subtasks'])}")
        
        # 显示一级子任务
        print("\n一级子任务列表:")
        for i, subtask in enumerate(result['level1_subtasks'], 1):
            print(f"  {i}. {subtask.get('description', '')}")
        
        print(f"\n二级子任务分解情况:")
        for task_id, subtasks in result['level2_subtasks'].items():
            print(f"  {task_id}: {len(subtasks)} 个二级子任务")
        
        # 保存结果
        output_file = f"test_result_complex_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n💾 结果已保存到: {output_file}")
        
        return True
    
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_simple_task():
    """简单任务测试：验证无需二级分解的情况"""
    print("\n" + "=" * 80)
    print("测试3: 简单任务（无需二级分解）")
    print("=" * 80)
    
    task = "加载shapefile文件并显示"
    
    try:
        result = run_multi_agent_decomposition(task)
        
        print("\n✅ 测试成功！")
        print("\n📊 分解结果:")
        print(f"一级子任务数量: {len(result['level1_subtasks'])}")
        print(f"需要二级分解的任务数: {len(result['level2_subtasks'])}")
        
        if len(result['level2_subtasks']) == 0:
            print("✅ 正确识别：简单任务无需二级分解")
        
        # 保存结果
        output_file = f"test_result_simple_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\n💾 结果已保存到: {output_file}")
        
        return True
    
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("🚀 开始LangGraph多智能体系统测试")
    print(f"⏰ 测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = []
    
    # 运行测试
    print("\n" + "=" * 80)
    print("开始测试流程...")
    print("=" * 80)
    
    # 测试1: 基础任务
    results.append(("基础任务测试", test_basic_decomposition()))
    
    # 测试2: 复杂任务
    results.append(("复杂任务测试", test_complex_decomposition()))
    
    # 测试3: 简单任务
    results.append(("简单任务测试", test_simple_task()))
    
    # 汇总结果
    print("\n" + "=" * 80)
    print("📋 测试结果汇总")
    print("=" * 80)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total = len(results)
    passed = sum(1 for _, success in results if success)
    
    print(f"\n总计: {passed}/{total} 通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！")
        return 0
    else:
        print(f"\n⚠️ {total - passed} 个测试失败")
        return 1


if __name__ == "__main__":
    sys.exit(main())
