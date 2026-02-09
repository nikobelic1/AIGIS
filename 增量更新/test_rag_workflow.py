# -*- coding: utf-8 -*-
"""
测试 RAG 检索功能的工作流
验证：知识库检索 → 参数生成 → 完整流程
"""

from human_feedback_workflow import ParameterGeneratorWorkflow
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_rag_retrieval():
    """测试RAG检索功能"""
    print("\n" + "="*80)
    print("🧪 测试 RAG 检索功能")
    print("="*80 + "\n")
    
    # 初始化工作流
    workflow = ParameterGeneratorWorkflow()
    
    # 测试案例
    test_cases = [
        {
            "subtask": "从DEM栅格图层中提取坡度大于15度的高坡度区域",
            "tool": "native:extractbyexpression"
        },
        {
            "subtask": "计算DEM的坡度",
            "tool": "native:slope"
        },
        {
            "subtask": "重采样栅格图层到30米分辨率",
            "tool": "gdal:warpreproject"
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"测试案例 {i}/{len(test_cases)}")
        print(f"{'='*80}")
        print(f"子任务: {case['subtask']}")
        print(f"工具: {case['tool']}")
        print()
        
        # 测试RAG检索
        examples = workflow.get_parameter_examples(
            subtask=case['subtask'],
            tool_name=case['tool'],
            top_k=1
        )
        
        if examples:
            print(f"✅ 检索成功！检索到 {len(examples)} 个案例：")
            for j, example in enumerate(examples, 1):
                print(f"\n--- Example {j} ---")
                print(example[:500] + "..." if len(example) > 500 else example)
        else:
            print(f"⚠️ 未检索到相关案例")
        
        print()

def test_full_workflow():
    """测试完整的参数生成工作流（带RAG检索）"""
    print("\n" + "="*80)
    print("🧪 测试完整工作流（RAG检索 + 参数生成）")
    print("="*80 + "\n")
    
    # 初始化工作流
    workflow = ParameterGeneratorWorkflow()
    
    # 测试案例
    test_case = {
        "subtask": "从DEM栅格图层中提取坡度大于15度的高坡度区域",
        "tool": "native:extractbyexpression"
    }
    
    print(f"子任务: {test_case['subtask']}")
    print(f"工具: {test_case['tool']}")
    print()
    
    # 生成参数（会自动调用RAG检索）
    generated_params = workflow.generate_parameters(
        subtask=test_case['subtask'],
        tool_name=test_case['tool']
    )
    
    if generated_params:
        print("\n✅ 参数生成成功！")
        print("\n生成的参数：")
        import json
        print(json.dumps(generated_params, indent=2, ensure_ascii=False))
    else:
        print("\n❌ 参数生成失败")

if __name__ == "__main__":
    # 测试1：单独测试RAG检索
    test_rag_retrieval()
    
    # 测试2：测试完整工作流
    # test_full_workflow()  # 取消注释以测试完整流程
