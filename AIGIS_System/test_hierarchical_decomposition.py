# -*- coding: utf-8 -*-
"""
多智能体分层任务拆解系统 - 测试脚本
支持模拟测试和真实模型测试
"""

import json
import logging
from typing import Dict, List
from hierarchical_task_decomposition import (
    HierarchicalDecompositionSystem,
    TaskDecomposer,
    Evaluator,
    Optimizer,
)

# ==================== 日志配置 ====================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# ==================== 模拟数据生成器 ====================
class MockDataGenerator:
    """生成模拟的分解结果用于测试"""
    
    @staticmethod
    def mock_level1_decompose(task: str) -> Dict:
        """模拟一级分解结果"""
        # 根据不同任务返回不同的分解
        if "水体" in task or "提取" in task or "water" in task or "extract" in task:
            return {
                "subtasks": [
                    {
                        "id": 1,
                        "description": "Load Landsat-8 remote sensing imagery data",
                        "task_description": "Load Landsat-8 remote sensing imagery data"
                    },
                    {
                        "id": 2,
                        "description": "Calculate water body index (NDWI)",
                        "task_description": "Calculate water body index (NDWI)"
                    },
                    {
                        "id": 3,
                        "description": "Threshold segmentation and vector output",
                        "task_description": "Threshold segmentation and vector output"
                    }
                ]
            }
        elif "植被" in task or "vegetation" in task:
            return {
                "subtasks": [
                    {"id": 1, "description": "Load multispectral remote sensing imagery"},
                    {"id": 2, "description": "Calculate vegetation index (NDVI)"},
                    {"id": 3, "description": "Generate vegetation classification map"}
                ]
            }
        else:
            return {
                "subtasks": [
                    {"id": 1, "description": "Data preparation and loading"},
                    {"id": 2, "description": "Data processing and analysis"},
                    {"id": 3, "description": "Results output"}
                ]
            }
    
    @staticmethod
    def mock_level2_decompose(parent_task: str, current_task: str) -> Dict:
        """模拟二级分解结果"""
        if "加载" in current_task and ("影像" in current_task or "数据" in current_task) or "load" in current_task.lower():
            return {
                "need_further_decompose": True,
                "reason": "Data loading process needs to be decomposed into multiple specific steps",
                "subtasks": [
                    {"id": 1, "description": "Check file paths and data formats"},
                    {"id": 2, "description": "Load remote sensing imagery using Rasterio library"},
                    {"id": 3, "description": "Verify data integrity and coordinate system"},
                    {"id": 4, "description": "Extract band information and metadata"}
                ]
            }
        elif "计算" in current_task or "指数" in current_task or "calculate" in current_task.lower():
            return {
                "need_further_decompose": True,
                "reason": "Index calculation needs to be decomposed into band extraction, formula calculation and other steps",
                "subtasks": [
                    {"id": 1, "description": "Extract red band (Red) and near-infrared band (NIR)"},
                    {"id": 2, "description": "Perform band arithmetic operations to calculate index values"},
                    {"id": 3, "description": "Generate index raster layer"}
                ]
            }
        else:
            return {
                "need_further_decompose": False,
                "reason": "Current task granularity is appropriate, no further decomposition needed",
                "subtasks": []
            }
    
    @staticmethod
    def mock_evaluation(parent_task: str, subtasks: List[Dict]) -> Dict:
        """模拟评估结果"""
        # 基于子任务数量和内容生成评估分数
        num_subtasks = len(subtasks)
        
        # 计算各项分数
        completeness_score = min(0.95, 0.7 + 0.1 * num_subtasks) if num_subtasks > 0 else 0.5
        logical_score = 0.85 if num_subtasks >= 2 else 0.6
        granularity_score = 0.8 if 2 <= num_subtasks <= 5 else 0.65
        
        total_score = (completeness_score + logical_score + granularity_score) / 3
        
        # 判断是否需要进一步分解
        need_further = total_score < 0.8 or num_subtasks < 2
        further_indices = [0] if need_further and num_subtasks > 0 else []
        
        return {
            "completeness_score": round(completeness_score, 2),
            "logical_score": round(logical_score, 2),
            "granularity_score": round(granularity_score, 2),
            "need_further_decompose": need_further,
            "further_decompose_indices": further_indices,
            "total_score": round(total_score, 2),
            "reason": f"The decomposition contains {num_subtasks} subtasks with clear logical relationships and appropriate granularity."
        }
    
    @staticmethod
    def mock_optimization(subtasks: List[Dict], evaluation: Dict) -> Dict:
        """模拟优化结果"""
        return {
            "optimized_subtasks": subtasks,
            "optimization_notes": "The optimized decomposition maintains the original logic and improves task description clarity."
        }


# ==================== 模拟系统 ====================
class MockHierarchicalDecompositionSystem:
    """用于测试的模拟系统，不加载真实模型"""
    
    def __init__(self):
        self.generator = MockDataGenerator()
        logger.info("✅ 模拟系统初始化完成")
    
    def decompose(self, task: str, enable_optimization: bool = True) -> Dict:
        """执行模拟的任务分解流程"""
        from datetime import datetime
        
        logger.info(f"\n{'='*60}")
        logger.info(f"开始处理主任务: {task[:80]}...")
        logger.info(f"{'='*60}\n")
        
        result = {
            "main_task": task,
            "timestamp": datetime.now().isoformat(),
            "level1_subtasks": [],
            "level2_subtasks": {},
            "evaluation": None,
            "optimization": None,
        }
        
        try:
            # ==================== 一级分解 ====================
            logger.info("🔄 [一级分解] 执行任务分解...")
            level1_result = self.generator.mock_level1_decompose(task)
            result["level1_subtasks"] = level1_result.get("subtasks", [])
            logger.info(f"✅ 一级分解完成，得到 {len(result['level1_subtasks'])} 个子任务")
            
            # ==================== 评估一级结果 ====================
            logger.info("🔍 [评估阶段] 评估分解质量...")
            evaluation = self.generator.mock_evaluation(task, result["level1_subtasks"])
            result["evaluation"] = evaluation
            
            total_score = evaluation.get("total_score", 0.5)
            logger.info(f"📊 一级分解评估分数: {total_score:.2f}")
            
            # ==================== 二级分解 ====================
            level2_subtasks = {}
            need_further_indices = evaluation.get("further_decompose_indices", [])
            
            if need_further_indices or total_score < 0.7:
                logger.info(f"🔄 [二级分解] 需要进行二级分解，涉及子任务: {need_further_indices}")
                
                for idx, subtask in enumerate(result["level1_subtasks"]):
                    if not need_further_indices or idx in need_further_indices:
                        subtask_desc = subtask.get('description', subtask.get('task_description', ''))
                        level2_result = self.generator.mock_level2_decompose(task, subtask_desc)
                        
                        if level2_result.get("need_further_decompose", False):
                            level2_subtasks[idx] = level2_result.get("subtasks", [])
                            logger.info(f"✅ 子任务 {idx+1} 进一步分解为 {len(level2_result.get('subtasks', []))} 个操作步骤")
                
                result["level2_subtasks"] = level2_subtasks
            
            # ==================== 优化处理 ====================
            target_score = DECOMPOSITION_CONFIG["optimization_target_score"]
            if enable_optimization and total_score < target_score:
                logger.info(f"⚙️ [优化阶段] 分数 {total_score:.2f} < {target_score}，执行优化...")
                
                optimization_result = self.generator.mock_optimization(
                    result["level1_subtasks"],
                    evaluation
                )
                result["optimization"] = optimization_result
                logger.info(f"✅ 优化完成")
            
            logger.info(f"\n{'='*60}")
            logger.info(f"✅ 任务分解完成！")
            logger.info(f"{'='*60}\n")
            
            return result
        
        except Exception as e:
            logger.error(f"❌ 任务分解过程出错: {e}")
            result["error"] = str(e)
            return result
    
    def format_output(self, result: Dict) -> str:
        """格式化输出结果"""
        output = []
        output.append("\n" + "="*70)
        output.append("🎯 任务分解结果")
        output.append("="*70)
        
        output.append(f"\n📌 主任务: {result.get('main_task', 'N/A')}")
        output.append(f"⏰ 处理时间: {result.get('timestamp', 'N/A')}")
        
        # 一级子任务
        output.append("\n📊 一级子任务:")
        for i, subtask in enumerate(result.get("level1_subtasks", []), 1):
            desc = subtask.get('description', subtask.get('task_description', 'N/A'))
            output.append(f"  {i}. {desc}")
        
        # 二级子任务
        level2 = result.get("level2_subtasks", {})
        if level2:
            output.append("\n📊 二级子任务:")
            for idx, l2_tasks in level2.items():
                parent_desc = result["level1_subtasks"][idx].get(
                    'description', result["level1_subtasks"][idx].get('task_description', '')
                )
                output.append(f"\n  一级子任务 {idx+1}: {parent_desc}")
                for j, l2_task in enumerate(l2_tasks, 1):
                    l2_desc = l2_task.get('description', 'N/A')
                    output.append(f"    {j}. {l2_desc}")
        
        # 评估结果
        if result.get("evaluation"):
            evaluation = result["evaluation"]
            output.append(f"\n📈 评估结果:")
            output.append(f"  总分: {evaluation.get('total_score', 'N/A'):.2f}")
            output.append(f"  完整性: {evaluation.get('completeness_score', 'N/A'):.2f}")
            output.append(f"  逻辑性: {evaluation.get('logical_score', 'N/A'):.2f}")
            output.append(f"  粒度: {evaluation.get('granularity_score', 'N/A'):.2f}")
            output.append(f"  需要进一步分解: {'是' if evaluation.get('need_further_decompose') else '否'}")
        
        output.append("\n" + "="*70 + "\n")
        
        return "\n".join(output)


# ==================== 测试用例 ====================
def create_test_cases() -> List[str]:
    """创建测试用例"""
    return [
        "Extract water features from Landsat-8 remote sensing imagery and generate water distribution maps",
        "Detect buildings and calculate building area statistics based on high-resolution remote sensing imagery",
        "Conduct vegetation coverage assessment and analyze vegetation change trends",
        "Conduct flash flood disaster risk assessment using DEM data",
        "Monitor and analyze urban heat island effects",
    ]


# ==================== 主测试函数 ====================
def run_simulation_tests():
    """运行模拟测试"""
    logger.info("🚀 开始模拟测试（不加载真实模型）\n")
    
    # 初始化模拟系统
    system = MockHierarchicalDecompositionSystem()
    
    # 获取测试用例
    test_cases = create_test_cases()
    
    # 存储所有结果
    all_results = []
    
    # 运行测试
    for i, task in enumerate(test_cases, 1):
        logger.info(f"\n{'#'*70}")
        logger.info(f"# 测试用例 {i}/{len(test_cases)}")
        logger.info(f"{'#'*70}")
        
        # 执行分解
        result = system.decompose(task, enable_optimization=True)
        all_results.append(result)
        
        # 输出格式化结果
        formatted_output = system.format_output(result)
        print(formatted_output)
        
        # 保存JSON结果
        logger.info(f"💾 保存结果...")
    
    # 保存所有结果到文件
    output_file = "simulation_test_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    logger.info(f"\n✅ 模拟测试完成！结果已保存到 {output_file}")
    
    # 输出统计信息
    logger.info("\n📊 测试统计信息:")
    logger.info(f"  总测试用例: {len(test_cases)}")
    logger.info(f"  成功完成: {len([r for r in all_results if 'error' not in r])}")
    logger.info(f"  失败: {len([r for r in all_results if 'error' in r])}")
    
    return all_results


def run_real_model_tests():
    """运行真实模型测试"""
    logger.info("🚀 开始真实模型测试\n")
    
    try:
        # 初始化真实系统
        system = HierarchicalDecompositionSystem(use_model=True)
        
        # 获取测试用例
        test_cases = create_test_cases()
        
        # 存储所有结果
        all_results = []
        
        # 运行测试（只运行前2个用例以节省时间）
        for i, task in enumerate(test_cases[:2], 1):
            logger.info(f"\n{'#'*70}")
            logger.info(f"# 真实模型测试 {i}/2")
            logger.info(f"{'#'*70}")
            
            # 执行分解
            result = system.decompose(task, enable_optimization=True)
            all_results.append(result)
            
            # 输出格式化结果
            formatted_output = system.format_output(result)
            print(formatted_output)
        
        # 保存所有结果到文件
        output_file = "real_model_test_results.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"\n✅ 真实模型测试完成！结果已保存到 {output_file}")
        
        return all_results
    
    except Exception as e:
        logger.error(f"❌ 真实模型测试失败: {e}")
        logger.error("建议先运行模拟测试来验证系统架构")
        return []


def print_test_summary():
    """打印测试总结"""
    print("\n" + "="*70)
    print("📋 任务拆解系统架构说明")
    print("="*70)
    print("""
多智能体分层任务拆解系统包含以下核心模块：

1. 📦 RAG模块 (RAGModule)
   - 从知识库检索相关示例
   - 支持向量化搜索和混合搜索
   - 增强模型的上下文理解能力

2. 🤖 模型管理模块 (ModelManager)
   - 加载微调的Phi-3模型和LoRA权重
   - 管理GPU显存和推理过程
   - 支持多任务并发处理

3. 🔄 任务分解器 (TaskDecomposer)
   - 一级分解: 将主任务分解为相对独立的子任务
   - 二级分解: 对复杂子任务进行进一步分解
   - 支持多层级递归分解

4. 🔍 评估器 (Evaluator)
   - 评估分解质量（完整性、逻辑性、粒度）
   - 识别需要进一步分解的子任务
   - 生成优化建议

5. ⚙️ 优化器 (Optimizer)
   - 基于评估结果优化分解方案
   - 改进任务描述的清晰度
   - 调整任务之间的依赖关系

6. 🎯 协调器 (HierarchicalDecompositionSystem)
   - 协调各个智能体的工作
   - 管理任务分解流程
   - 输出最终结果

工作流程：
   用户输入 → 一级分解 → 评估 → 判断是否需要二级分解
   → 二级分解（如需要） → 优化（根据评分）→ 输出结果

特点：
   ✓ 简洁高效 - 避免过度复杂化
   ✓ 多智能体协作 - 评估与优化相结合
   ✓ 递归分解 - 支持多层级任务分解
   ✓ 质量保证 - 自动评估和优化机制
   ✓ RAG增强 - 结合知识库提升分解质量

测试类型：
   1. 模拟测试 (MockHierarchicalDecompositionSystem)
      - 不需要加载真实模型
      - 快速验证系统架构
      - 输出一致的测试结果
   
   2. 真实模型测试 (HierarchicalDecompositionSystem)
      - 使用微调的Phi-3模型
      - 需要GPU支持和模型文件
      - 生成真实的分解结果
""")
    print("="*70 + "\n")


# ==================== 程序入口 ====================
if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚀 多智能体分层任务拆解系统 - 测试脚本")
    print("="*70)
    
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--real":
        # 运行真实模型测试
        run_real_model_tests()
    else:
        # 默认运行模拟测试
        run_simulation_tests()
        print_test_summary()
        print("\n💡 提示: 要运行真实模型测试，请使用: python test_hierarchical_decomposition.py --real")
