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
            
            # 生成（优化参数以提升格式遵循性）
            with torch.cuda.device(self.model.device):
                with torch.no_grad():
                    outputs = self.model.generate(
                        **inputs,
                        max_new_tokens=max_new_tokens,
                        temperature=0.3,  # 降低温度提升格式稳定性
                        do_sample=True,   # 启用采样以配合温度设置
                        top_p=0.8,        # 稍微降低以提升质量
                        repetition_penalty=1.1,  # 减少重复
                        pad_token_id=self.tokenizer.eos_token_id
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
            
            # 生成分解（优化参数以提升JSON格式遵循性）
            response = self.model.generate(prompt, max_new_tokens=300)
            
            # 调试：输出原始模型响应
            logger.info(f"🔍 模型原始输出（前500字符）:")
            logger.info(f"{response[:500]}")
            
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
            
            # 生成分解（使用更宽松的参数以鼓励生成）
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
        """解析JSON响应，支持多种格式"""
        import re
        
        # 方法1：尝试直接解析JSON
        try:
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                result = json.loads(json_str)
                logger.info(f"✅ 标准JSON解析成功，得到 {len(result.get('subtasks', []))} 个子任务")
                return result
        except Exception:
            pass
        
        # 方法2：解析数组格式 [{"id": 1, "description": "..."}] - 改进：只取第一个完整数组
        try:
            array_start = response.find('[')
            
            if array_start != -1:
                # 找到第一个完整的数组（匹配的第一对[]）
                bracket_count = 0
                array_end = array_start
                
                for i in range(array_start, len(response)):
                    if response[i] == '[':
                        bracket_count += 1
                    elif response[i] == ']':
                        bracket_count -= 1
                        if bracket_count == 0:
                            array_end = i + 1
                            break
                
                if array_end > array_start:
                    array_str = response[array_start:array_end]
                    subtasks_list = json.loads(array_str)
                    logger.info(f"✅ 数组格式解析成功，得到 {len(subtasks_list)} 个子任务")
                    return {"subtasks": subtasks_list}
        except Exception as e:
            logger.debug(f"数组解析失败: {e}")
        
        # 方法3：智能解析自然语言列表格式
        try:
            logger.info("🔧 使用智能解析模式...")
            
            # 清理响应文本
            cleaned_response = re.sub(r'```|json|JSON', '', response)
            cleaned_response = re.sub(r'\\"', '"', cleaned_response)  # 处理转义引号
            
            # 提取编号列表项 (1. xxx, 2. xxx, ...) - 改进：只匹配到换行或下一个编号
            pattern = r'(\d+)\s*\.\s*([^\n]+?)(?=\s*\d+\s*\.|$)'
            matches = re.findall(pattern, cleaned_response, re.MULTILINE)
            
            if matches:
                subtasks = []
                for i, (num, desc) in enumerate(matches[:5], 1):  # 限制最多5个任务
                    cleaned_desc = desc.strip().rstrip('.').rstrip(',')
                    # 清理JSON片段和多余的"id: X, description:"格式
                    cleaned_desc = re.sub(r'^\{.*?\}', '', cleaned_desc)
                    cleaned_desc = re.sub(r'[\[\]{}"]', '', cleaned_desc)
                    
                    # 如果包含"id: X, description:"格式，只提取第一个description
                    id_desc_match = re.match(r'id\s*:\s*\d+\s*,\s*description\s*:\s*([^,]+?)(?=\s*,?\s*id\s*:|$)', cleaned_desc, re.IGNORECASE)
                    if id_desc_match:
                        cleaned_desc = id_desc_match.group(1).strip()
                    
                    cleaned_desc = cleaned_desc.strip()
                    
                    # 限制长度，避免多任务混在一起
                    if 10 < len(cleaned_desc) < 200:  
                        subtasks.append({
                            "id": i,
                            "description": cleaned_desc
                        })
                
                if subtasks:
                    logger.info(f"✅ 智能解析成功，提取到 {len(subtasks)} 个子任务")
                    return {"subtasks": subtasks}
        
        except Exception as e:
            logger.warning(f"⚠️ 智能解析失败: {e}")
        
        # 方法4：关键词提取兜底
        try:
            logger.info("🔧 使用关键词提取模式...")
            lines = response.split('\n')
            subtasks = []
            
            for line in lines[:15]:  # 检查前15行
                line = line.strip()
                # 查找包含关键动作词的行
                if any(keyword in line.lower() for keyword in [
                    'load', 'extract', 'calculate', 'classify', 'generate', 
                    'process', 'analyze', 'obtain', 'apply', 'identify',
                    'filter', 'vectorize', 'estimate', 'verify'
                ]):
                    if len(line) > 15 and len(subtasks) < 5:
                        # 检查是否是"id: X, description: Y"格式（只取第一个匹配，避免多任务混在一起）
                        id_match = re.match(r'id\s*:\s*(\d+)\s*,\s*description\s*:\s*([^,]+?)(?=\s*,?\s*id\s*:|$)', line, re.IGNORECASE)
                        if id_match:
                            task_id = int(id_match.group(1))
                            description = id_match.group(2).strip()
                            # 只取第一个有效的任务描述，避免一行中多个任务被合并
                            if 10 < len(description) < 200:  # 限制长度，过长说明可能混合了多个任务
                                subtasks.append({
                                    "id": task_id,
                                    "description": description
                                })
                        else:
                            # 清理行内容
                            cleaned_line = re.sub(r'^\d+\.\s*', '', line)
                            cleaned_line = re.sub(r'[\[\]{}"]', '', cleaned_line)
                            cleaned_line = cleaned_line.strip().rstrip(',').rstrip('.')
                            
                            # 避免超长描述（可能是多个任务混在一起）
                            if 10 < len(cleaned_line) < 200:
                                task_id = len(subtasks) + 1
                                description = cleaned_line
                                subtasks.append({
                                    "id": task_id,
                                    "description": description
                                })
            
            if subtasks:
                logger.info(f"✅ 关键词提取成功，获得 {len(subtasks)} 个子任务")
                return {"subtasks": subtasks}
        
        except Exception as e:
            logger.warning(f"⚠️ 关键词提取失败: {e}")
        
        logger.warning("⚠️ 所有解析方法均失败，返回空结果")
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
    @staticmethod
    def _parse_evaluation(response: str) -> Dict:
        """解析评估结果，支持多种格式"""
        import re
        
        # 方法1：标准JSON解析
        try:
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                result = json.loads(json_str)
                logger.info("✅ 标准JSON解析成功")
                return result
        except Exception as e:
            logger.info(f"🔧 标准JSON解析失败: {e}")
        
        # 方法2：智能提取评估分数
        try:
            logger.info("🔧 使用智能评估解析模式...")
            
            # 提取各项分数
            completeness_match = re.search(r'"?completeness_score"?\s*:\s*([0-9.]+)', response)
            logical_match = re.search(r'"?logical_score"?\s*:\s*([0-9.]+)', response)
            granularity_match = re.search(r'"?granularity_score"?\s*:\s*([0-9.]+)', response)
            total_match = re.search(r'"?total_score"?\s*:\s*([0-9.]+)', response)
            
            # 提取其他字段
            need_further_match = re.search(r'"?need_further_decompose"?\s*:\s*(true|false)', response)
            reason_match = re.search(r'"?reason"?\s*:\s*"([^"]+)"', response)
            
            # 提取 further_decompose_indices 数组
            indices_match = re.search(r'"?further_decompose_indices"?\s*:\s*\[([^\]]*)\]', response)
            further_indices = []
            if indices_match:
                indices_str = indices_match.group(1).strip()
                if indices_str:
                    # 提取所有数字
                    further_indices = [int(x.strip()) for x in re.findall(r'\d+', indices_str)]
            
            result = {}
            
            if completeness_match:
                result["completeness_score"] = float(completeness_match.group(1))
            if logical_match:
                result["logical_score"] = float(logical_match.group(1))
            if granularity_match:
                result["granularity_score"] = float(granularity_match.group(1))
            if total_match:
                result["total_score"] = float(total_match.group(1))
            elif all([completeness_match, logical_match, granularity_match]):
                # 如果有各项分数但没有总分，计算总分
                result["total_score"] = (
                    result["completeness_score"] + 
                    result["logical_score"] + 
                    result["granularity_score"]
                ) / 3
                
            if need_further_match:
                result["need_further_decompose"] = need_further_match.group(1) == "true"
            if reason_match:
                result["reason"] = reason_match.group(1)
            
            # 添加进一步分解的索引
            result["further_decompose_indices"] = further_indices
            
            # 尝试提取每个子任务的评分（subtask_scores数组）
            try:
                subtask_scores_match = re.search(r'"?subtask_scores"?\s*:\s*\[([^\]]*)\]', response, re.DOTALL)
                if subtask_scores_match:
                    subtask_scores_str = subtask_scores_match.group(1)
                    # 简单解析每个子任务的granularity分数
                    subtask_scores = []
                    # 匹配 {"id": X, "granularity": Y, "reason": "..."}
                    subtask_patterns = re.findall(
                        r'\{\s*"?id"?\s*:\s*(\d+)\s*,\s*"?granularity"?\s*:\s*([0-9.]+)\s*,?\s*"?reason"?\s*:\s*"([^"]*)"?\s*\}',
                        subtask_scores_str
                    )
                    for sid, score, reason in subtask_patterns:
                        subtask_scores.append({
                            "id": int(sid),
                            "granularity": float(score),
                            "reason": reason
                        })
                    if subtask_scores:
                        result["subtask_scores"] = subtask_scores
                        logger.info(f"✅ 提取到 {len(subtask_scores)} 个子任务的评分")
            except Exception as e:
                logger.debug(f"子任务评分提取失败: {e}")
            
            if result:
                logger.info(f"✅ 智能评估解析成功，提取了 {len(result)} 个字段")
                return result
                
        except Exception as e:
            logger.warning(f"⚠️ 智能评估解析失败: {e}")
        
        # 兜底方案：尝试从文本中提取数字分数
        try:
            logger.info("🔧 使用简单数字提取模式...")
            numbers = re.findall(r'(\d+\.?\d*)', response)
            if numbers:
                # 假设前3个数字是完整性、逻辑性、粒度分数
                scores = [float(n) for n in numbers[:3]]
                # 将分数归一化到0-1范围
                scores = [min(1.0, max(0.0, s/10.0 if s > 1.0 else s)) for s in scores]
                
                if len(scores) >= 3:
                    total_score = sum(scores) / len(scores)
                    result = {
                        "completeness_score": round(scores[0], 2),
                        "logical_score": round(scores[1], 2), 
                        "granularity_score": round(scores[2], 2),
                        "total_score": round(total_score, 2),
                        "need_further_decompose": total_score < 0.75,
                        "reason": f"从文本提取的分数: {scores[:3]}"
                    }
                    logger.info(f"✅ 数字提取成功，分数: {scores[:3]}")
                    return result
        except Exception as e:
            logger.warning(f"⚠️ 数字提取失败: {e}")
        
        # 默认返回
        logger.warning("⚠️ 所有评估解析方法均失败，返回默认分数")
        return {
            "total_score": 0.5,
            "completeness_score": 0.5,
            "logical_score": 0.5,
            "granularity_score": 0.5,
            "need_further_decompose": False,
            "reason": "评估解析失败，使用默认分数"
        }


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
        
        print("\n📋 当前分解结果：")
        print("-" * 50)
        print(f"主任务: {decomposition_result.get('main_task', 'N/A')}")
        print("\n一级子任务:")
        for i, subtask in enumerate(decomposition_result.get("level1_subtasks", []), 1):
            desc = subtask.get('description', subtask.get('task_description', ''))
            print(f"  {i}. {desc}")
        
        # 显示二级子任务（如果有）
        level2 = decomposition_result.get("level2_subtasks", {})
        if level2:
            print("\n二级子任务:")
            for idx, l2_tasks in level2.items():
                idx_int = int(idx) if isinstance(idx, str) else idx
                if idx_int < len(decomposition_result.get("level1_subtasks", [])):
                    parent = decomposition_result["level1_subtasks"][idx_int]
                    parent_desc = parent.get('description', parent.get('task_description', ''))
                    print(f"\n  └─ 子任务{idx_int+1}的细化: {parent_desc}")
                    for j, l2 in enumerate(l2_tasks, 1):
                        print(f"      {j}. {l2.get('description', 'N/A')}")
        
        # 显示自动评估结果（如果有）
        if decomposition_result.get("evaluation"):
            eval_data = decomposition_result["evaluation"]
            print("\n📊 自动评估:")
            print(f"  完整性: {eval_data.get('completeness_score', 'N/A')}")
            print(f"  逻辑性: {eval_data.get('logical_score', 'N/A')}")
            print(f"  粒度: {eval_data.get('granularity_score', 'N/A')}")
            print(f"  总分: {eval_data.get('total_score', 'N/A')}")
        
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
            "optimization_history": [],  # 新增：记录迭代优化历史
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
            
            # 确定需要进行二级分解的子任务
            should_decompose = False
            indices_to_decompose = []
            
            if need_further_indices:
                # 评估器明确指出需要分解的子任务
                should_decompose = True
                indices_to_decompose = need_further_indices
                logger.info(f"\n🔄 评估器指定需要二级分解的子任务索引: {need_further_indices}")
            elif total_score < DECOMPOSITION_CONFIG["need_decompose_threshold"]:
                # 总分低于阈值，对所有子任务进行分解
                should_decompose = True
                indices_to_decompose = list(range(len(result["level1_subtasks"])))
                logger.info(f"\n🔄 总分({total_score:.2f})低于阈值({DECOMPOSITION_CONFIG['need_decompose_threshold']})，对所有子任务进行二级分解")
            
            if should_decompose:
                for idx, subtask in enumerate(result["level1_subtasks"]):
                    if idx in indices_to_decompose:
                        subtask_desc = subtask.get('description', subtask.get('task_description', ''))
                        level2_result = self.decomposer.decompose_level2(task, subtask_desc)
                        
                        # 如果有有效的子任务，就保存（不管need_further_decompose的值）
                        if level2_result.get("subtasks") and len(level2_result.get("subtasks", [])) > 0:
                            # 使用 subtask 的 id 作为键，而不是 enumerate 的索引
                            subtask_id = subtask.get('id', idx + 1)  # 如果没有id，则使用索引+1作为兜底
                            level2_subtasks[str(subtask_id)] = level2_result.get("subtasks", [])
                            logger.info(f"✅ 子任务 {subtask_id} 进一步分解为 {len(level2_result.get('subtasks', []))} 个操作步骤")
                
                result["level2_subtasks"] = level2_subtasks
            
            # ==================== 人工反馈迭代循环 ====================
            if collect_feedback and self.human_feedback_module:
                task_id = f"{task[:30]}_{datetime.now().timestamp()}"
                max_feedback_iterations = DECOMPOSITION_CONFIG.get("max_feedback_iterations", 5)  # 默认最多5轮
                
                current_subtasks = result["level1_subtasks"]
                feedback_iteration = 0
                all_feedback_data = []  # 记录所有轮次的反馈
                
                while feedback_iteration < max_feedback_iterations:
                    feedback_iteration += 1
                    logger.info(f"\n{'='*60}")
                    logger.info(f"👤 第 {feedback_iteration} 轮人工反馈")
                    logger.info(f"{'='*60}")
                    
                    # 构建当前分解结果（用于展示）- 始终包含最新的evaluation
                    current_result = {
                        "main_task": result["main_task"],
                        "level1_subtasks": current_subtasks,
                        "level2_subtasks": result.get("level2_subtasks", {}),
                        "evaluation": evaluation  # ✅ 每轮都显示最新的evaluation
                    }
                    
                    # 收集用户反馈
                    feedback_data = self.human_feedback_module.collect_feedback(
                        f"{task_id}_iter{feedback_iteration}", 
                        current_result
                    )
                    all_feedback_data.append(feedback_data)
                    
                    # 分析反馈
                    feedback_analysis = self.human_feedback_module.analyze_feedback(feedback_data)
                    
                    # 用户满意度检查
                    if not feedback_analysis["need_redo"]:
                        logger.info(f"✅ 用户满意当前分解结果（第{feedback_iteration}轮），结束反馈循环")
                        result["human_feedback"] = all_feedback_data
                        result["feedback_analysis"] = feedback_analysis
                        result["feedback_iterations"] = feedback_iteration
                        result["level1_subtasks"] = current_subtasks
                        break
                    
                    # 用户不满意，执行优化
                    logger.info(f"\n🔄 用户要求重新优化（第{feedback_iteration}轮）...")
                    feedback_text = f"""第{feedback_iteration}轮用户反馈:
                    - 完整性: {feedback_analysis['avg_completeness']:.2f}/1.0
                    - 逻辑性: {feedback_analysis['avg_logical']:.2f}/1.0
                    - 粒度: {feedback_analysis['avg_granularity']:.2f}/1.0
                    - 综合评分: {feedback_analysis['feedback_score']:.2f}/1.0
                    - 改进建议: {feedback_analysis['suggestions'] or '无'}
                    - 发现的问题: {feedback_analysis['problems'] or '无'}"""
                    
                    # 执行优化
                    optimization_result = self.optimizer.optimize(
                        current_subtasks,
                        evaluation,
                        feedback_text
                    )
                    
                    # 记录优化历史
                    result["optimization_history"].append({
                        "iteration": feedback_iteration,
                        "type": "human_feedback",
                        "before_score": feedback_analysis['feedback_score'],
                        "feedback": feedback_text,
                        "optimization_notes": optimization_result.get("optimization_notes", "")
                    })
                    
                    # 更新当前子任务（准备下一轮反馈）
                    optimized_subtasks = optimization_result.get("optimized_subtasks", [])
                    if not optimized_subtasks:
                        logger.warning(f"⚠️ 第{feedback_iteration}轮优化未生成有效结果，使用原结果")
                        result["human_feedback"] = all_feedback_data
                        result["feedback_analysis"] = feedback_analysis
                        result["feedback_iterations"] = feedback_iteration
                        result["level1_subtasks"] = current_subtasks
                        break
                    
                    current_subtasks = optimized_subtasks
                    
                    # 重新评估优化后的结果
                    logger.info(f"🔍 重新评估第{feedback_iteration}轮优化后的结果...")
                    evaluation = self.evaluator.evaluate(task, current_subtasks)
                    after_score = evaluation.get("total_score", 0.5)
                    
                    # 更新优化历史记录中的优化后分数
                    result["optimization_history"][-1]["after_score"] = after_score
                    result["optimization_history"][-1]["improvement"] = after_score - feedback_analysis['feedback_score']
                    
                    logger.info(f"✅ 第{feedback_iteration}轮优化完成")
                    logger.info(f"   优化前评分: {feedback_analysis['feedback_score']:.2f}")
                    logger.info(f"   优化后评分: {after_score:.2f}")
                    logger.info(f"   提升幅度: {after_score - feedback_analysis['feedback_score']:+.2f}")
                    
                    # 如果达到最大迭代次数
                    if feedback_iteration >= max_feedback_iterations:
                        logger.warning(f"⚠️ 已达到最大反馈轮次（{max_feedback_iterations}），强制结束")
                        result["human_feedback"] = all_feedback_data
                        result["feedback_analysis"] = feedback_analysis
                        result["feedback_iterations"] = feedback_iteration
                        result["level1_subtasks"] = current_subtasks
                        break
            
            # ==================== 迭代自动优化处理 ====================
            elif enable_optimization:
                target_score = DECOMPOSITION_CONFIG["optimization_target_score"]
                max_iterations = DECOMPOSITION_CONFIG["max_optimization_iterations"]
                
                current_subtasks = result["level1_subtasks"]
                current_evaluation = evaluation
                current_score = total_score
                
                iteration = 0
                while current_score < target_score and iteration < max_iterations:
                    iteration += 1
                    logger.info(f"\n⚙️ 第{iteration}次优化迭代: 当前分数 {current_score:.2f} < 目标 {target_score}")
                    
                    # 执行优化
                    feedback = current_evaluation.get("reason", "需要改进分解质量")
                    optimization_result = self.optimizer.optimize(
                        current_subtasks,
                        current_evaluation,
                        feedback
                    )
                    
                    # 记录优化历史
                    iteration_record = {
                        "iteration": iteration,
                        "type": "automatic",
                        "before_score": current_score,
                        "feedback": feedback,
                        "optimization_notes": optimization_result.get("optimization_notes", "")
                    }
                    
                    optimized_subtasks = optimization_result.get("optimized_subtasks", [])
                    if not optimized_subtasks:
                        logger.warning(f"⚠️ 第{iteration}次优化未生成有效结果，终止迭代")
                        iteration_record["status"] = "failed"
                        result["optimization_history"].append(iteration_record)
                        break
                    
                    # 更新子任务
                    current_subtasks = optimized_subtasks
                    
                    # 重新评估优化后的结果
                    current_evaluation = self.evaluator.evaluate(task, current_subtasks)
                    current_score = current_evaluation.get("total_score", 0.5)
                    
                    iteration_record["after_score"] = current_score
                    iteration_record["status"] = "success"
                    result["optimization_history"].append(iteration_record)
                    
                    logger.info(f"✅ 第{iteration}次优化完成，新分数: {current_score:.2f}")
                    
                    # 达标退出
                    if current_score >= target_score:
                        logger.info(f"🎉 分数已达标 ({current_score:.2f} >= {target_score})，停止迭代")
                        break
                
                # 保存最终结果
                if iteration > 0:
                    result["level1_subtasks"] = current_subtasks
                    result["evaluation"] = current_evaluation  # 更新为最后一次评估
                    result["optimization"] = {
                        "total_iterations": iteration,
                        "final_score": current_score,
                        "target_achieved": current_score >= target_score
                    }
                    logger.info(f"\n📊 优化总结: 执行{iteration}次迭代，最终分数 {current_score:.2f}")
            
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
                # 确保idx是整数类型
                idx_int = int(idx) if isinstance(idx, str) else idx
                if idx_int < len(result.get("level1_subtasks", [])):
                    parent_desc = result["level1_subtasks"][idx_int].get(
                        'description', result["level1_subtasks"][idx_int].get('task_description', '')
                    )
                    output.append(f"\n  一级子任务 {idx_int+1}: {parent_desc}")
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
            feedback_iterations = result.get("feedback_iterations", 1)
            output.append(f"\n👤 人工反馈 (共{feedback_iterations}轮):")
            output.append(f"  最终完整性评分: {feedback_analysis.get('avg_completeness', 0):.2f}/1.0")
            output.append(f"  最终逻辑性评分: {feedback_analysis.get('avg_logical', 0):.2f}/1.0")
            output.append(f"  最终粒度评分: {feedback_analysis.get('avg_granularity', 0):.2f}/1.0")
            output.append(f"  最终综合分数: {feedback_analysis.get('feedback_score', 0):.2f}/1.0")
            
            if feedback_analysis.get('suggestions'):
                output.append(f"  建议: {feedback_analysis['suggestions']}")
            if feedback_analysis.get('problems'):
                output.append(f"  问题: {feedback_analysis['problems']}")
            
            # 显示反馈迭代历史
            if feedback_iterations > 1:
                output.append(f"\n  📜 反馈历史:")
                for i, fb in enumerate(result.get("human_feedback", []), 1):
                    fb_analysis = self.human_feedback_module.analyze_feedback(fb) if hasattr(self, 'human_feedback_module') else {}
                    output.append(f"    第{i}轮: 综合{fb_analysis.get('feedback_score', 0):.2f} | 需重做: {'是' if fb_analysis.get('need_redo') else '否'}")
        
        # 优化结果
        if result.get("optimization"):
            output.append(f"\n⚙️ 优化结果: 已执行优化")
        
        output.append("\n" + "="*70 + "\n")
        
        return "\n".join(output)
