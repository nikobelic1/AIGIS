# -*- coding: utf-8 -*-
"""
多智能体分层任务拆解系统 - 核心模块
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import gc

# 尝试导入torch和transformers，失败则优雅降级
try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
    from peft import PeftModel
    TORCH_AVAILABLE = True
except (ImportError, ModuleNotFoundError):
    TORCH_AVAILABLE = False
    torch = None

from config import (
    MODEL_CONFIG, RAG_CONFIG, DECOMPOSITION_CONFIG, PROMPTS, AGENT_ROLES, LOGGING_CONFIG
)

# 导入RAG检索函数
try:
    from RAG import get_rag_examples_task, get_rag_examples_tool
    RAG_AVAILABLE = True
except (ImportError, ModuleNotFoundError) as e:
    RAG_AVAILABLE = False
    # 等到logger初始化后再打印警告

# ==================== 日志配置 ====================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('任务拆解多智能体.log'),     # 保存到文件
        logging.StreamHandler()             # 控制台显示
    ]
)
logger = logging.getLogger(__name__)


# ==================== RAG模块 ====================
class RAGModule:
    """检索增强生成模块 - 调用RAG.py中的函数"""
    
    def __init__(self):
        self.rag_available = RAG_AVAILABLE
        if RAG_AVAILABLE:
            logger.info("✅ RAG模块已连接，使用知识库检索")
        else:
            logger.warning("⚠️ RAG模块不可用（缺少依赖或知识库），将使用默认示例")
            logger.info("   提示：如需启用RAG，请确保安装了pymilvus并配置了知识库")
    
    def retrieve_examples(self, question: str, limit: int = 3) -> str:
        """从知识库检索相关示例 - 调用RAG.py中的get_rag_examples_task"""
        if not self.rag_available:
            return "示例1: 一个简单的GIS任务通常包含数据加载、处理和输出步骤。"
        
        try:
            # 直接调用RAG.py中的函数
            examples = get_rag_examples_task(question)
            logger.debug("✅ RAG任务检索成功")
            return examples if examples else "示例: 默认示例"
        
        except Exception as e:
            logger.warning(f"⚠️ RAG任务检索失败: {e}")
            return "示例: 默认示例"
    
# ==================== 模型管理模块 ====================
class ModelManager:
    """模型加载和管理"""
    
    def __init__(self):
        self.tokenizer = None
        self.model = None
        self._init_model()
    
    def _init_model(self):
        """初始化模型"""
        if not TORCH_AVAILABLE:
            logger.error("❌ PyTorch未安装，无法加载模型")
            raise RuntimeError("PyTorch is required to use real models")
        
        try:
            logger.info("📦 加载微调模型...")
            model_path = MODEL_CONFIG["model_path"]
            lora_path = MODEL_CONFIG["lora_path"]
            
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_path,
                padding_side='left',
                trust_remote_code=True
            )
            
            base_model = AutoModelForCausalLM.from_pretrained(
                model_path,
                device_map={"": MODEL_CONFIG["device"]},
                torch_dtype=getattr(torch, MODEL_CONFIG["torch_dtype"]),
                trust_remote_code=True
            )
            
            set_seed(2024)
            self.model = PeftModel.from_pretrained(base_model, lora_path)
            self.model.eval()
            logger.info("✅ 模型加载完成！")
        
        except Exception as e:
            logger.error(f"❌ 模型加载失败: {e}")
            raise
    
    def generate(self, prompt: str, max_new_tokens: int = 500) -> str:
        """生成响应"""
        if not TORCH_AVAILABLE:
            logger.error("❌ PyTorch未安装")
            raise RuntimeError("PyTorch is required")
        
        try:
            # 清理显存
            gc.collect()
            torch.cuda.empty_cache()
            
            # Tokenize
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=4096
            )
            
            actual_length = inputs['input_ids'].shape[1]
            logger.debug(f"📊 Token长度: {actual_length}")
            
            # 移到模型设备
            inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
            
            # 生成
            with torch.cuda.device(self.model.device):
                with torch.no_grad():
                    outputs = self.model.generate(
                        **inputs,
                        max_new_tokens=max_new_tokens,
                        temperature=0.6,
                        do_sample=False,
                        top_p=0.9,
                    )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            generated_text = response[len(prompt):].strip()
            
            # 清理
            del inputs, outputs
            torch.cuda.empty_cache()
            torch.cuda.synchronize()
            
            return generated_text
        
        except Exception as e:
            logger.error(f"❌ 生成失败: {e}")
            if TORCH_AVAILABLE and torch:
                torch.cuda.empty_cache()
            gc.collect()
            raise


# ==================== 任务分解器 ====================
class TaskDecomposer:
    """任务分解智能体"""
    
    def __init__(self, model_manager: ModelManager, rag_module: RAGModule):
        self.model = model_manager
        self.rag = rag_module
        self.decomposition_history = []
    
    def decompose_level1(self, task: str) -> Dict:
        """一级任务分解"""
        logger.info("🔄 开始一级任务分解...")
        
        try:
            # 检索相关示例
            examples = self.rag.retrieve_examples(task, limit=3)
            
            # 构造提示
            prompt = PROMPTS["level1_decompose"].format(
                task=task,
                examples=examples
            )
            
            # 生成分解
            response = self.model.generate(prompt, max_new_tokens=500)
            
            # 解析JSON
            result = self._parse_json_response(response)
            
            logger.info(f"✅ 一级分解完成，得到 {len(result.get('subtasks', []))} 个子任务")
            return result
        
        except Exception as e:
            logger.error(f"❌ 一级分解失败: {e}")
            return {"subtasks": [], "error": str(e)}
    
    def decompose_level2(self, parent_task: str, current_task: str) -> Dict:
        """二级任务分解"""
        logger.info(f"🔄 开始二级任务分解: {current_task[:50]}...")
        
        try:
            # 检索相关示例
            examples = self.rag.retrieve_examples(current_task, limit=2)
            
            # 构造提示
            prompt = PROMPTS["level2_decompose"].format(
                parent_task=parent_task,
                current_task=current_task,
                examples=examples
            )
            
            # 生成分解
            response = self.model.generate(prompt, max_new_tokens=400)
            
            # 解析JSON
            result = self._parse_json_response(response)
            
            need_decompose = result.get("need_further_decompose", False)
            logger.info(f"{'✅' if need_decompose else '⏹️'} 二级分解完成，需要进一步分解: {need_decompose}")
            
            return result
        
        except Exception as e:
            logger.error(f"❌ 二级分解失败: {e}")
            return {"need_further_decompose": False, "subtasks": [], "error": str(e)}
    
    @staticmethod
    def _parse_json_response(response: str) -> Dict:
        """解析JSON响应"""
        try:
            # 尝试找到JSON部分
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
        except Exception as e:
            logger.warning(f"⚠️ JSON解析失败: {e}")
        
        return {"subtasks": []}


# ==================== 评估智能体 ====================
class Evaluator:
    """评估任务分解质量"""
    
    def __init__(self, model_manager: ModelManager):
        self.model = model_manager
    
    def evaluate(self, parent_task: str, subtasks: List[Dict]) -> Dict:
        """评估分解结果"""
        logger.info("🔍 开始评估分解质量...")
        
        try:
            # 构造子任务文本
            subtasks_text = "\n".join(
                [f"{i+1}. {task.get('description', task.get('task_description', ''))}"
                 for i, task in enumerate(subtasks)]
            )
            
            # 构造提示
            prompt = PROMPTS["evaluate_decompose"].format(
                parent_task=parent_task,
                subtasks_text=subtasks_text
            )
            
            # 生成评估
            response = self.model.generate(prompt, max_new_tokens=400)
            
            # 解析结果
            result = self._parse_evaluation(response)
            
            logger.info(f"📊 评估完成，总分: {result.get('total_score', 0):.2f}")
            return result
        
        except Exception as e:
            logger.error(f"❌ 评估失败: {e}")
            return {"total_score": 0.5, "error": str(e)}
    
    @staticmethod
    def _parse_evaluation(response: str) -> Dict:
        """解析评估结果"""
        try:
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
        except Exception:
            pass
        
        return {"total_score": 0.5}


# ==================== 人工反馈模块 ====================
class HumanFeedbackModule:
    """收集和管理人工反馈"""
    
    def __init__(self):
        self.feedback_history = []
        self.feedback_db = "human_feedback.json"
        self._load_feedback_history()
    
    def _load_feedback_history(self):
        """加载历史反馈"""
        try:
            with open(self.feedback_db, 'r', encoding='utf-8') as f:
                self.feedback_history = json.load(f)
                logger.info(f"✅ 加载了 {len(self.feedback_history)} 条历史反馈")
        except FileNotFoundError:
            logger.info("📝 初始化新的反馈数据库")
            self.feedback_history = []
    
    def collect_feedback(self, task_id: str, decomposition_result: Dict) -> Dict:
        """交互式收集用户反馈"""
        logger.info("\n" + "="*60)
        logger.info("👤 人工反馈收集")
        logger.info("="*60)
        
        print("\n当前分解结果：")
        print("-" * 50)
        for i, subtask in enumerate(decomposition_result.get("level1_subtasks", []), 1):
            desc = subtask.get('description', subtask.get('task_description', ''))
            print(f"{i}. {desc}")
        
        print("\n" + "-" * 50)
        
        # 收集多种反馈
        feedback_data = {
            "task_id": task_id,
            "timestamp": datetime.now().isoformat(),
            "original_decomposition": decomposition_result.get("level1_subtasks", []),
            "user_feedback": {},
            "ratings": {}
        }
        
        # 1. 完整性评分
        try:
            completeness = float(input("\n请评分分解的完整性 (1-10): "))
            feedback_data["ratings"]["completeness"] = min(10, max(1, completeness))
        except ValueError:
            feedback_data["ratings"]["completeness"] = 5
        
        # 2. 逻辑性评分
        try:
            logical = float(input("请评分分解的逻辑性 (1-10): "))
            feedback_data["ratings"]["logical"] = min(10, max(1, logical))
        except ValueError:
            feedback_data["ratings"]["logical"] = 5
        
        # 3. 粒度评分
        try:
            granularity = float(input("请评分任务粒度 (1-10): "))
            feedback_data["ratings"]["granularity"] = min(10, max(1, granularity))
        except ValueError:
            feedback_data["ratings"]["granularity"] = 5
        
        # 4. 建议文本反馈
        suggestions = input("\n请输入改进建议（按Enter跳过）: ").strip()
        if suggestions:
            feedback_data["user_feedback"]["suggestions"] = suggestions
        
        # 5. 问题反馈
        problems = input("请输入发现的问题（按Enter跳过）: ").strip()
        if problems:
            feedback_data["user_feedback"]["problems"] = problems
        
        # 6. 是否需要重新分解
        redo = input("\n是否需要重新分解？ (y/n, 默认n): ").strip().lower()
        feedback_data["user_feedback"]["need_redo"] = redo == 'y'
        
        # 保存反馈
        self.feedback_history.append(feedback_data)
        self._save_feedback()
        
        logger.info("✅ 反馈已保存")
        return feedback_data
    
    def analyze_feedback(self, feedback_data: Dict) -> Dict:
        """分析反馈数据"""
        analysis = {
            "avg_completeness": feedback_data["ratings"].get("completeness", 5) / 10,
            "avg_logical": feedback_data["ratings"].get("logical", 5) / 10,
            "avg_granularity": feedback_data["ratings"].get("granularity", 5) / 10,
            "suggestions": feedback_data["user_feedback"].get("suggestions", ""),
            "problems": feedback_data["user_feedback"].get("problems", ""),
            "need_redo": feedback_data["user_feedback"].get("need_redo", False)
        }
        
        # 计算综合反馈分数
        analysis["feedback_score"] = (
            analysis["avg_completeness"] * 0.4 +
            analysis["avg_logical"] * 0.35 +
            analysis["avg_granularity"] * 0.25
        )
        
        logger.info(f"📊 反馈分析: 综合分数 {analysis['feedback_score']:.2f}")
        return analysis
    
    def _save_feedback(self):
        """保存反馈到文件"""
        try:
            with open(self.feedback_db, 'w', encoding='utf-8') as f:
                json.dump(self.feedback_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"❌ 反馈保存失败: {e}")
    
    def get_feedback_statistics(self) -> Dict:
        """获取反馈统计"""
        if not self.feedback_history:
            return {"total_feedbacks": 0}
        
        ratings = [
            f["ratings"] for f in self.feedback_history if "ratings" in f
        ]
        
        if not ratings:
            return {"total_feedbacks": len(self.feedback_history)}
        
        stats = {
            "total_feedbacks": len(self.feedback_history),
            "avg_completeness": sum(r.get("completeness", 5) for r in ratings) / len(ratings),
            "avg_logical": sum(r.get("logical", 5) for r in ratings) / len(ratings),
            "avg_granularity": sum(r.get("granularity", 5) for r in ratings) / len(ratings),
            "redo_count": sum(1 for f in self.feedback_history 
                            if f.get("user_feedback", {}).get("need_redo", False))
        }
        
        return stats


# ==================== 优化智能体 ====================
class Optimizer:
    """优化分解结果"""
    
    def __init__(self, model_manager: ModelManager):
        self.model = model_manager
    
    def optimize(self, subtasks: List[Dict], evaluation: Dict, feedback: str) -> Dict:
        """优化分解结果"""
        logger.info("⚙️ 开始优化分解结果...")
        
        try:
            # 构造原始子任务文本
            original_subtasks = "\n".join(
                [f"{i+1}. {task.get('description', task.get('task_description', ''))}"
                 for i, task in enumerate(subtasks)]
            )
            
            score = evaluation.get("total_score", 0.5)
            
            # 构造提示
            prompt = PROMPTS["optimize_decompose"].format(
                score=score,
                original_subtasks=original_subtasks,
                feedback=feedback
            )
            
            # 生成优化
            response = self.model.generate(prompt, max_new_tokens=500)
            
            # 解析结果
            result = self._parse_optimization(response)
            
            logger.info(f"✅ 优化完成")
            return result
        
        except Exception as e:
            logger.error(f"❌ 优化失败: {e}")
            return {"optimized_subtasks": subtasks, "error": str(e)}
    
    @staticmethod
    def _parse_optimization(response: str) -> Dict:
        """解析优化结果"""
        try:
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
        except Exception:
            pass
        
        return {"optimized_subtasks": []}


# ==================== 系统协调器 ====================
class HierarchicalDecompositionSystem:
    """多智能体分层任务拆解系统"""
    
    def __init__(self, use_model: bool = True, enable_human_feedback: bool = False):
        self.use_model = use_model
        self.enable_human_feedback = enable_human_feedback
        self.model = None
        self.rag = RAGModule()
        self.decomposer = None
        self.evaluator = None
        self.optimizer = None
        self.human_feedback_module = HumanFeedbackModule() if enable_human_feedback else None
        
        if use_model:
            self._init_agents()
    
    def _init_agents(self):
        """初始化智能体"""
        logger.info("🚀 初始化多智能体系统...")
        
        self.model = ModelManager()
        self.decomposer = TaskDecomposer(self.model, self.rag)
        self.evaluator = Evaluator(self.model)
        self.optimizer = Optimizer(self.model)
        
        logger.info("✅ 多智能体系统初始化完成")
    
    def decompose(self, task: str, enable_optimization: bool = True, collect_feedback: bool = None) -> Dict:
        """执行完整的任务分解流程"""
        # 如果未指定，使用系统默认设置
        if collect_feedback is None:
            collect_feedback = self.enable_human_feedback
        
        logger.info(f"\n{'='*60}")
        logger.info(f"开始处理主任务: {task[:80]}...")
        logger.info(f"{'='*60}\n")
        
        result = {
            "main_task": task,
            "timestamp": datetime.now().isoformat(),
            "level1_subtasks": [],
            "level2_subtasks": [],
            "evaluation": None,
            "optimization": None,
            "human_feedback": None,
            "feedback_analysis": None,
        }
        
        try:
            # ==================== 一级分解 ====================
            level1_result = self.decomposer.decompose_level1(task)
            result["level1_subtasks"] = level1_result.get("subtasks", [])
            
            if not result["level1_subtasks"]:
                logger.warning("⚠️ 一级分解失败，返回空结果")
                return result
            
            # ==================== 评估一级结果 ====================
            evaluation = self.evaluator.evaluate(task, result["level1_subtasks"])
            result["evaluation"] = evaluation
            
            total_score = evaluation.get("total_score", 0.5)
            logger.info(f"\n📊 一级分解评估分数: {total_score:.2f}")
            
            # ==================== 二级分解 ====================
            level2_subtasks = {}
            need_further_indices = evaluation.get("further_decompose_indices", [])
            
            if need_further_indices or total_score < DECOMPOSITION_CONFIG["need_decompose_threshold"]:
                logger.info(f"\n🔄 需要进行二级分解，涉及子任务: {need_further_indices}")
                
                for idx, subtask in enumerate(result["level1_subtasks"]):
                    if not need_further_indices or idx in need_further_indices:
                        subtask_desc = subtask.get('description', subtask.get('task_description', ''))
                        level2_result = self.decomposer.decompose_level2(task, subtask_desc)
                        
                        if level2_result.get("need_further_decompose", False):
                            level2_subtasks[idx] = level2_result.get("subtasks", [])
                            logger.info(f"✅ 子任务 {idx+1} 进一步分解为 {len(level2_result.get('subtasks', []))} 个操作步骤")
                
                result["level2_subtasks"] = level2_subtasks
            
            # ==================== 人工反馈收集 ====================
            if collect_feedback and self.human_feedback_module:
                task_id = f"{task[:30]}_{datetime.now().timestamp()}"
                feedback_data = self.human_feedback_module.collect_feedback(task_id, result)
                result["human_feedback"] = feedback_data
                
                # 分析反馈
                feedback_analysis = self.human_feedback_module.analyze_feedback(feedback_data)
                result["feedback_analysis"] = feedback_analysis
                
                # 如果用户标记需要重新分解
                if feedback_analysis["need_redo"]:
                    logger.info("\n🔄 用户反馈需要重新分解，执行反馈融合优化...")
                    feedback_text = f"""用户反馈:
                    - 完整性: {feedback_analysis['avg_completeness']:.2f}
                    - 逻辑性: {feedback_analysis['avg_logical']:.2f}
                    - 粒度: {feedback_analysis['avg_granularity']:.2f}
                    - 建议: {feedback_analysis['suggestions']}
                    - 问题: {feedback_analysis['problems']}"""
                    
                    optimization_result = self.optimizer.optimize(
                        result["level1_subtasks"],
                        evaluation,
                        feedback_text
                    )
                    result["optimization"] = optimization_result
                    
                    optimized_subtasks = optimization_result.get("optimized_subtasks", [])
                    if optimized_subtasks:
                        result["level1_subtasks"] = optimized_subtasks
                        logger.info(f"✅ 基于用户反馈的优化完成！")
            
            # ==================== 自动优化处理 ====================
            elif enable_optimization and total_score < 0.85:
                logger.info(f"\n⚙️ 分数 {total_score:.2f} < 0.85，执行自动优化...")
                
                feedback = evaluation.get("reason", "需要改进分解质量")
                optimization_result = self.optimizer.optimize(
                    result["level1_subtasks"],
                    evaluation,
                    feedback
                )
                result["optimization"] = optimization_result
                
                optimized_subtasks = optimization_result.get("optimized_subtasks", [])
                if optimized_subtasks:
                    result["level1_subtasks"] = optimized_subtasks
                    logger.info(f"✅ 优化完成，使用优化后的结果")
            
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
            output.append(f"  总分: {evaluation.get('total_score', 'N/A')}")
            output.append(f"  完整性: {evaluation.get('completeness_score', 'N/A')}")
            output.append(f"  逻辑性: {evaluation.get('logical_score', 'N/A')}")
            output.append(f"  粒度: {evaluation.get('granularity_score', 'N/A')}")
        
        # 人工反馈
        if result.get("human_feedback"):
            feedback_analysis = result.get("feedback_analysis", {})
            output.append(f"\n👤 人工反馈:")
            output.append(f"  完整性评分: {feedback_analysis.get('avg_completeness', 0):.2f}/1.0")
            output.append(f"  逻辑性评分: {feedback_analysis.get('avg_logical', 0):.2f}/1.0")
            output.append(f"  粒度评分: {feedback_analysis.get('avg_granularity', 0):.2f}/1.0")
            output.append(f"  综合反馈分数: {feedback_analysis.get('feedback_score', 0):.2f}/1.0")
            
            if feedback_analysis.get('suggestions'):
                output.append(f"  建议: {feedback_analysis['suggestions']}")
            if feedback_analysis.get('problems'):
                output.append(f"  问题: {feedback_analysis['problems']}")
        
        # 优化结果
        if result.get("optimization"):
            output.append(f"\n⚙️ 优化结果: 已执行优化")
        
        output.append("\n" + "="*70 + "\n")
        
        return "\n".join(output)
