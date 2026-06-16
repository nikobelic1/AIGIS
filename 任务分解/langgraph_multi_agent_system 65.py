# -*- coding: utf-8 -*-
"""
Multi-Agent Hierarchical Task Decomposition System based on LangGraph
基于LangGraph的多智能体分层任务拆解系统 - 使用Supervisor模式协调三个智能体节点
"""

import json
import logging
import gc
from typing import Dict, List, Optional, TypedDict, Annotated
from datetime import datetime
import operator

# LangGraph and LangChain imports
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

# Local model imports
try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
    from peft import PeftModel
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

from config import MODEL_CONFIG, RAG_CONFIG, DECOMPOSITION_CONFIG, PROMPTS
from RAG import get_rag_examples_task, get_rag_examples_tool

# ==================== Logging Configuration ====================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('langgraph_multi_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ==================== RAG Tool Definitions ====================
@tool
def rag_retrieve_task_examples(question: str) -> str:
    """
    Retrieve relevant examples from task knowledge base
    从任务知识库检索相关示例
    
    Args:
        question: Task description for retrieval
    
    Returns:
        Retrieved relevant task examples
    """
    try:
        examples = get_rag_examples_task(question)
        logger.info(f"✅ RAG task retrieval succeeded: {len(examples)} characters")
        return examples if examples else "No relevant examples"
    except Exception as e:
        logger.warning(f"⚠️ RAG task retrieval failed: {e}")
        return "Retrieval failed, using default process"


@tool
def rag_retrieve_tool_examples(subtask: str) -> str:
    """
    Retrieve relevant tool examples from tool knowledge base
    从工具知识库检索相关工具示例
    
    Args:
        subtask: Subtask description for retrieval
    
    Returns:
        Retrieved relevant tool examples
    """
    try:
        examples = get_rag_examples_tool(subtask)
        logger.info(f"✅ RAG tool retrieval succeeded: {len(examples)} characters")
        return examples if examples else "No relevant tool examples"
    except Exception as e:
        logger.warning(f"⚠️ RAG tool retrieval failed: {e}")
        return "Retrieval failed, using default process"


# ==================== State Definition ====================
class AgentState(TypedDict):
    """
    Multi-agent system state
    多智能体系统状态定义
    """
    messages: Annotated[List, operator.add]  # Message history
    original_task: str  # Original task
    level1_subtasks: List[Dict]  # Level-1 subtask list
    level2_subtasks: Dict[str, List[Dict]]  # Level-2 subtasks (keyed by level-1 task ID)
    evaluation_results: Dict  # Evaluation results
    next_agent: str  # Next agent to execute
    final_result: Optional[Dict]  # Final result
    iteration_count: int  # Iteration counter


# ==================== Local Model Manager ====================
class LocalModelManager:
    """
    Local fine-tuned model manager
    本地微调模型管理器
    """
    
    def __init__(self):
        self.tokenizer = None
        self.model = None
        self._init_model()
    
    def _init_model(self):
        """Initialize local model - 初始化本地模型"""
        if not TORCH_AVAILABLE:
            logger.error("❌ PyTorch not installed, cannot load local model")
            raise RuntimeError("PyTorch is required")
        
        try:
            logger.info("📦 Loading local fine-tuned model...")
            model_path = MODEL_CONFIG["model_path"]
            lora_path = MODEL_CONFIG["lora_path"]
            device_str = MODEL_CONFIG["device"]  # e.g. "cuda:7"
            device_idx = int(str(device_str).split(":")[-1]) if ":" in str(device_str) else int(device_str)
            torch.cuda.set_device(device_idx)

            self.tokenizer = AutoTokenizer.from_pretrained(
                model_path,
                padding_side='left',
                trust_remote_code=True
            )

            base_model = AutoModelForCausalLM.from_pretrained(
                model_path,
                device_map={"": device_str},
                torch_dtype=getattr(torch, MODEL_CONFIG["torch_dtype"]),
                trust_remote_code=True,
                low_cpu_mem_usage=True,
            )

            set_seed(2024)
            # 必须显式传 torch_device，否则 PEFT 内部 infer_device() 返回 "cuda"
            # 在 safetensors Rust 层会被解析为 cuda:0 而非当前设备
            self.model = PeftModel.from_pretrained(base_model, lora_path, torch_device=device_str)
            self.model.eval()
            logger.info("✅ Local model loaded successfully!")
        
        except Exception as e:
            logger.error(f"❌ Model loading failed: {e}")
            raise
    
    def generate(self, prompt: str, max_new_tokens: int = 500) -> str:
        """Generate response - 生成响应"""
        try:
            # Clean cache before generation
            gc.collect()
            torch.cuda.empty_cache()
            
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=4096
            )
            
            # Check input length
            actual_length = inputs['input_ids'].shape[1]
            logger.info(f"📊 Token length: {actual_length}")
            
            inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
            
            # Use explicit device context
            with torch.cuda.device(self.model.device):
                with torch.no_grad():
                    outputs = self.model.generate(
                        **inputs,
                        max_new_tokens=max_new_tokens,
                        temperature=0.7,
                        do_sample=True,
                        top_p=0.9,
                        pad_token_id=self.tokenizer.eos_token_id
                    )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            generated_text = response[len(prompt):].strip()
            
            # Aggressive cleanup
            del inputs, outputs
            torch.cuda.empty_cache()
            torch.cuda.synchronize()
            gc.collect()
            
            return generated_text
        
        except Exception as e:
            logger.error(f"❌ Generation failed: {e}")
            torch.cuda.empty_cache()
            torch.cuda.synchronize()
            gc.collect()
            raise


# ==================== Agent 1: Universal Task Decomposition (Generator Only) ====================
def level1_decompose_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    Agent 1: Universal task decomposition (Generator only)
    智能体1: 通用任务分解 - 支持一级和二级分解，只负责生成，不做评估和优化
    
    Only responsible for generation, evaluation and optimization handled by Supervisor
    Supports both level-1 and level-2 decomposition based on state
    """
    logger.info("=" * 80)
    
    # 判断当前是一级还是二级分解
    current_stage = state.get("next_agent", "level1_decomposer")
    is_level2 = (current_stage == "level2_decomposer")
    
    if is_level2:
        logger.info("🤖 Agent 1: Level-2 Task Decomposition (Generator)")
        logger.info("=" * 80)
        
        # 二级分解：处理需要细化的一级任务
        decomposable_tasks = state["evaluation_results"]["decomposable_tasks"]
        level2_subtasks = {}
        level2_iteration = state.get("level2_iteration_count", 0)
        optimization_mode = state.get("optimization_mode", False)
        
        # 如果是优化模式，添加优化提示（含交叉检查的具体反馈）
        optimization_hint = ""
        if optimization_mode and level2_iteration > 0:
            prev_scores = state.get("evaluation_results", {}).get("level2_scores", {})
            overlap_feedback = state.get("overlap_feedback", "")
            optimization_hint = (
                f"\n\n【优化要求】上一次分解的评估分数较低。请注意：\n"
                f"1. 确保子任务完整覆盖父任务\n"
                f"2. 子任务之间应该相互独立\n"
                f"3. 保持逻辑顺序清晰\n"
                f"4. 粒度适当，不要过细或过粗\n"
                f"5. 不要重复其他任务已覆盖的内容\n"
                f"上一次分数: {prev_scores}"
            )
            if overlap_feedback:
                optimization_hint += overlap_feedback
            logger.info(f"🔄 Agent1 running in optimization mode (iteration {level2_iteration})")
        
        # 构建所有一级任务的完整列表（含未被选中做L2分解的任务）
        all_level1_tasks = state.get("level1_subtasks", [])

        for task_info in decomposable_tasks:
            task_id = task_info["task_id"]
            task_desc = task_info["description"]

            logger.info(f"🔄 Decomposing task: {task_id}")

            # Step 1: Use RAG tool to retrieve examples
            logger.info("📚 Calling RAG tool for retrieval...")
            rag_examples = rag_retrieve_task_examples.invoke({"question": task_desc})

            # Step 2: 构建兄弟任务上下文（告诉模型其他任务做了什么，避免重复）
            sibling_lines = []
            for t in all_level1_tasks:
                sibling_id = t.get("id") or t.get("task_id", "")
                if str(sibling_id) != str(task_id):
                    sibling_lines.append(
                        f"  - Task {sibling_id}: {t.get('description', '')}"
                    )

            if sibling_lines:
                sibling_context = (
                    "Other Level-1 Subtasks (DO NOT repeat what they already cover):\n"
                    + "\n".join(sibling_lines)
                    + "\n\nYour CURRENT task is Task " + str(task_id)
                    + ". Only decompose THIS task — do not duplicate steps from other tasks."
                )
            else:
                sibling_context = ""

            # Step 3: Use local model for level-2 task decomposition
            prompt = PROMPTS.get("level2_decompose", PROMPTS["level1_decompose"]).format(
                parent_task=state.get("original_task", ""),
                current_task=task_desc,
                sibling_tasks=sibling_context,
                examples=rag_examples
            ) + optimization_hint
            
            # 限制生成长度，避免过度生成
            response = model_manager.generate(prompt, max_new_tokens=1000)
            logger.info(f"📝 Agent 1 model output: {response[:300]}...")
            
            # Parse JSON (复用下面的解析逻辑)
            subtasks = _parse_decomposition_json(response, task_id)
            level2_subtasks[task_id] = subtasks
            logger.info(f"✅ Agent 1: Generated {len(subtasks)} level-2 subtasks for {task_id}")
        
        # Update state
        state["level2_subtasks"] = level2_subtasks
        state["messages"].append(AIMessage(
            content=f"Agent 1: Generated level-2 decomposition for {len(decomposable_tasks)} tasks"
        ))
        state["next_agent"] = "supervisor_level2"  # 返回 Supervisor 评估
        
    else:
        logger.info("🤖 Agent 1: Level-1 Task Decomposition (Generator)")
        logger.info("=" * 80)
        
        # 一级分解：处理原始任务
        original_task = state["original_task"]
        
        # Step 1: Use RAG tool to retrieve examples
        logger.info("📚 Calling RAG tool to retrieve task examples...")
        rag_examples = rag_retrieve_task_examples.invoke({"question": original_task})
        
        # Step 2: Use local model for level-1 task decomposition
        logger.info("🔄 Using local model for level-1 task decomposition...")
        prompt = PROMPTS["level1_decompose"].format(
            task=original_task,
            examples=rag_examples
        )
        
        response = model_manager.generate(prompt, max_new_tokens=2000)
        logger.info(f"📝 Model output: {response[:200]}...")
        
        # Step 3: Parse JSON result
        level1_subtasks = _parse_decomposition_json(response, "level1")
        
        # Update state (no evaluation, let Supervisor handle it)
        state["level1_subtasks"] = level1_subtasks
        state["messages"].append(AIMessage(content=f"Agent 1: Generated {len(level1_subtasks)} level-1 subtasks"))
        state["next_agent"] = "supervisor"  # 返回 Supervisor 进行评估
    
    return state


def _parse_decomposition_json(response: str, context: str = "") -> List[Dict]:
    """
    Parse JSON from decomposition response with intelligent format detection
    智能解析分解响应的JSON（支持数组、对象、纯文本格式）
    
    Args:
        response: Model response text
        context: Context info for logging (task_id or level)
    
    Returns:
        List of parsed subtasks
    """
    try:
        # Try to extract JSON - support both object and array formats
        json_start = response.find('{')
        array_start = response.find('[')
        
        # Determine which format to parse
        if array_start != -1 and (json_start == -1 or array_start < json_start):
            # Array format: [{"id": 1, ...}, {"id": 2, ...}]
            bracket_count = 0
            json_end = -1
            for i in range(array_start, len(response)):
                if response[i] == '[':
                    bracket_count += 1
                elif response[i] == ']':
                    bracket_count -= 1
                    if bracket_count == 0:
                        json_end = i + 1
                        break
            
            if json_end > array_start:
                json_str = response[array_start:json_end]
                subtasks = json.loads(json_str)
                if not isinstance(subtasks, list):
                    subtasks = [subtasks]
                logger.info(f"✅ Successfully parsed {len(subtasks)} subtasks (array format)")
                return subtasks
            else:
                raise ValueError("No matching closing bracket found")
                
        elif json_start != -1:
            # Object format: {"subtasks": [...]}
            brace_count = 0
            json_end = json_start
            for i in range(json_start, len(response)):
                if response[i] == '{':
                    brace_count += 1
                elif response[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        json_end = i + 1
                        break
            
            if json_end > json_start:
                json_str = response[json_start:json_end]
                result = json.loads(json_str)
                # Support multiple field names
                subtasks = result.get("subtasks") or result.get("subtask") or result.get("steps") or []
                logger.info(f"✅ Successfully parsed {len(subtasks)} subtasks (object format)")
                return subtasks
            else:
                raise ValueError("No matching closing brace found")
        
        else:
            # 备用：解析纯文本列表格式
            logger.info("🔍 No JSON found, trying text list format")
            import re
            
            # 清理多余的空白行和前缀文本
            lines = response.strip().split('\n')
            clean_lines = []
            for line in lines:
                if line.strip() and not line.strip().startswith(('Example', 'Solution', 'Output', 'Response')):
                    clean_lines.append(line)
            
            cleaned_text = '\n'.join(clean_lines)
            
            # 匹配模式：每行一个任务项
            pattern = r'^\s*(\d+)[\.\)]\s*(.+?)$'
            matches = re.findall(pattern, cleaned_text, re.MULTILINE)
            
            if matches:
                subtasks = [
                    {"id": int(num), "description": desc.strip()}
                    for num, desc in matches
                    if desc.strip()
                ]
                
                # # 限制最多3个任务
                # if len(subtasks) > 3:
                #     logger.warning(f"⚠️ Parsed {len(subtasks)} subtasks, truncating to first 3")
                #     subtasks = subtasks[:3]
                
                # 移除任务数量限制，允许生成完整的任务分解
                # 对于复杂任务（如多条件GIS分析），可能需要更多步骤
                logger.info(f"✅ Parsed {len(subtasks)} subtasks from text list format")
                return subtasks
            else:
                logger.warning("⚠️ Failed to parse text list")
                return []
                
    except Exception as e:
        logger.error(f"❌ {context} decomposition parsing failed: {e}")
        logger.warning(f"🔍 Raw response: {response[:500]}")
        return []

def evaluate_task_quality_by_model(subtasks: List[Dict], original_task: str, model_manager: LocalModelManager, level: str = "level1", max_retries: int = 3, min_acceptable_score: float = 0.3, sibling_context: str = "", rag_examples: str = "") -> float:
    """
    Evaluate task decomposition quality using model-based evaluation with retry mechanism
    使用模型评估任务分解质量（准确性、完整性、逻辑性），支持重试机制

    Args:
        subtasks: List of decomposed subtasks
        original_task: Original task description
        model_manager: Model manager instance
        level: "level1" or "level2" to indicate decomposition level
        max_retries: Maximum number of evaluation attempts (default: 3)
        min_acceptable_score: Minimum acceptable score to avoid retries (default: 0.3)
        sibling_context: Optional context about other tasks at the same level
                         (used to detect cross-task content duplication)
        rag_examples: Optional RAG-retrieved reference examples for similar tasks.
                      Used as quality benchmarks to calibrate scoring.

    Returns:
        Quality score (0-1)
    """
    if not subtasks:
        return 0.0

    # Format subtasks for evaluation
    subtasks_text = "\n".join([
        f"{i+1}. {task.get('description', str(task))}"
        for i, task in enumerate(subtasks)
    ])

    # RAG reference examples section (quality benchmarks)
    rag_section = ""
    if rag_examples and rag_examples.strip():
        rag_section = f"""
Reference Examples of Good Decompositions for Similar Tasks:
{rag_examples}

Use the reference examples above as quality benchmarks. Compare the model's
decomposition against these references:
- If the model's steps are conceptually similar to the reference, score higher.
- If the model's steps are clearly wrong or belong to a different domain, score lower.
- The reference shows what "correct" looks like for this type of task.

"""

    # 兄弟任务上下文部分（用于检测跨任务污染）
    sibling_section = ""
    if sibling_context:
        sibling_section = f"""
Other Tasks at the Same Level (handled by SEPARATE decompositions):
{sibling_context}

CRITICAL: Check if any subtask above duplicates content that belongs to the other tasks listed.
If a subtask is clearly the responsibility of another task (not this one), mark Accuracy as 0
and explain which other task should cover it.

"""

    all_attempts = []  # 记录所有尝试的结果

    for attempt in range(max_retries):
        logger.info(f"🔄 Model evaluation attempt {attempt + 1}/{max_retries}...")

        # Construct evaluation prompt (add more strict requirements for retries)
        if attempt == 0:
            evaluation_prompt = f"""You are a professional task decomposition quality evaluator.

Original Task: {original_task}
{rag_section}{sibling_section}
Decomposed Subtasks to Evaluate:
{subtasks_text}

Please evaluate the decomposition quality based on these criteria:
1. **Completeness** (0-1): Do subtasks cover all aspects of the original task? Compare coverage against reference examples if provided.
2. **Accuracy** (0-1): Are subtasks correctly defined and relevant to THIS task? (If sibling tasks are listed above, check for cross-task duplication — duplicated content = low Accuracy. If reference examples are provided and the model's output is unrelated, Accuracy should be low.)
3. **Logical Order** (0-1): Are subtasks in proper execution sequence?
4. **Granularity** (0-1): Is the detail level appropriate for {level}?
5. **Independence** (0-1): Are subtasks reasonably independent?

Output ONLY a JSON object with scores:
{{"completeness": <score>, "accuracy": <score>, "logical_order": <score>, "granularity": <score>, "independence": <score>, "total_score": <average>}}

JSON:"""
        else:
            # 重试时添加更明确的指导
            evaluation_prompt = f"""You are a professional task decomposition quality evaluator. This is evaluation attempt {attempt + 1}.

Original Task: {original_task}
{rag_section}{sibling_section}
Decomposed Subtasks to Evaluate:
{subtasks_text}

IMPORTANT: Be strict and objective in your evaluation. Use reference examples (if provided) as calibration benchmarks.

Evaluate based on these criteria (0-1 score for each):
1. **Completeness**: Do subtasks cover ALL aspects of the original task? Use references to check for missing steps.
2. **Accuracy**: Are subtasks correctly defined and directly relevant? (If sibling tasks are listed above, cross-task duplication MUST result in Accuracy < 0.3. If references show a different approach and the model's output is unrelated to the task domain, Accuracy should be near 0.)
3. **Logical Order**: Are subtasks in proper execution sequence?
4. **Granularity**: Is the detail level appropriate for {level}?
5. **Independence**: Are subtasks reasonably independent?

Calculate total_score as the average of the 5 criteria.

Output ONLY valid JSON (no extra text):
{{"completeness": <0-1>, "accuracy": <0-1>, "logical_order": <0-1>, "granularity": <0-1>, "independence": <0-1>, "total_score": <average>}}

JSON:"""
        
        try:
            response = model_manager.generate(evaluation_prompt, max_new_tokens=200)
            logger.info(f"📊 Attempt {attempt + 1} response: {response[:150]}...")
            
            # 智能JSON提取：清理后缀噪声
            # 常见模式: {...} ## Response: xxx 或 {...}\n\n[...] 等
            cleaned_response = response
            
            # 移除常见的后缀模式
            for suffix in ['##', '\n\n[', '\n\n**', '<|end|>', '<|eot_id|>', '[/INST]']:
                if suffix in cleaned_response:
                    cleaned_response = cleaned_response.split(suffix)[0]
            
            # Parse JSON
            json_start = cleaned_response.find('{')
            json_end = cleaned_response.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = cleaned_response[json_start:json_end]
                
                # 尝试解析
                try:
                    eval_result = json.loads(json_str)
                except json.JSONDecodeError as e:
                    # 如果有多个JSON对象，只取第一个
                    if json_str.count('{') > 1:
                        brace_count = 0
                        first_end = json_start
                        for i, char in enumerate(json_str):
                            if char == '{':
                                brace_count += 1
                            elif char == '}':
                                brace_count -= 1
                                if brace_count == 0:
                                    first_end = i + 1
                                    break
                        eval_result = json.loads(json_str[:first_end])
                    else:
                        raise e
                
                total_score = float(eval_result.get("total_score", 0.0))
                
                # 验证分数范围
                if not (0 <= total_score <= 1):
                    logger.warning(f"⚠️ Invalid score {total_score}, normalizing to [0,1]")
                    total_score = max(0.0, min(1.0, total_score))
                
                attempt_result = {
                    "attempt": attempt + 1,
                    "total_score": total_score,
                    "details": eval_result
                }
                all_attempts.append(attempt_result)
                
                logger.info(f"✅ Attempt {attempt + 1} evaluation completed:")
                logger.info(f"   - Completeness: {eval_result.get('completeness', 0):.2f}")
                logger.info(f"   - Accuracy: {eval_result.get('accuracy', 0):.2f}")
                logger.info(f"   - Logical Order: {eval_result.get('logical_order', 0):.2f}")
                logger.info(f"   - Granularity: {eval_result.get('granularity', 0):.2f}")
                logger.info(f"   - Independence: {eval_result.get('independence', 0):.2f}")
                logger.info(f"   - Total Score: {total_score:.2f}")
                
                # 如果分数可接受，直接返回
                if total_score >= min_acceptable_score:
                    logger.info(f"✅ Score {total_score:.2f} is acceptable (>= {min_acceptable_score}), using this result")
                    return total_score
                else:
                    logger.warning(f"⚠️ Score {total_score:.2f} below acceptable threshold {min_acceptable_score}, will retry if attempts remain")
            else:
                logger.warning(f"⚠️ Attempt {attempt + 1}: Failed to parse JSON response")
                all_attempts.append({"attempt": attempt + 1, "error": "JSON parsing failed"})
        
        except json.JSONDecodeError as e:
            logger.warning(f"⚠️ Attempt {attempt + 1}: JSON decode error - {e}")
            all_attempts.append({"attempt": attempt + 1, "error": f"JSON decode error: {e}"})
        
        except Exception as e:
            logger.warning(f"⚠️ Attempt {attempt + 1}: Evaluation error - {e}")
            all_attempts.append({"attempt": attempt + 1, "error": str(e)})
    
    # 所有尝试完成后，选择最佳结果
    successful_attempts = [a for a in all_attempts if "total_score" in a]
    
    if successful_attempts:
        # 取最高分的结果
        best_result = max(successful_attempts, key=lambda x: x["total_score"])
        logger.info(f"📊 Using best score from {len(successful_attempts)} successful attempts: {best_result['total_score']:.2f} (attempt {best_result['attempt']})")
        return best_result["total_score"]
    else:
        # 所有尝试都失败，使用 fallback
        logger.error(f"❌ All {max_retries} evaluation attempts failed, using fallback")
        fallback_score = evaluate_task_quality_fallback(subtasks, original_task)
        logger.info(f"📊 Fallback score: {fallback_score:.2f}")
        return fallback_score


def evaluate_task_quality_fallback(subtasks: List[Dict], original_task: str) -> float:
    """
    Fallback rule-based evaluation when model evaluation fails
    当模型评估失败时的备用规则评估
    """
    if not subtasks:
        return 0.0
    
    score = 0.5  # Base score
    
    # Check quantity (2-10 is reasonable for complex tasks)
    # 复杂任务（如多条件GIS分析）可能需要更多步骤
    if 2 <= len(subtasks) <= 10:
        score += 0.2
    
    # Check if each subtask has description
    if all("description" in task or isinstance(task, dict) for task in subtasks):
        score += 0.2
    
    # Check if dependencies are defined
    if any("dependencies" in task for task in subtasks if isinstance(task, dict)):
        score += 0.1
    
    return min(score, 1.0)


# ==================== Cross-Task Overlap Detection ====================
def detect_cross_task_overlap(level2_subtasks: Dict[str, List[Dict]], level1_subtasks: List[Dict]) -> Dict:
    """
    Heuristic cross-task overlap detection using word-level Jaccard similarity.
    启发式交叉检查：检测不同L1任务的L2子任务之间是否存在内容重叠（如Task 4抄袭Task 1）

    Args:
        level2_subtasks: {task_id: [subtask_dicts]} — all level-2 decompositions
        level1_subtasks: List of level-1 task dicts (for description lookup)

    Returns:
        Dict with:
        - overlap_pairs: list of (task_a, task_b, overlapping_descriptions, similarity_score)
        - penalty_applied: bool
        - per_task_penalties: {task_id: penalty_score} where penalty is (0-1, higher = more overlap)
    """
    import re

    def _tokenize(text: str) -> set:
        """Simple word tokenization for similarity comparison"""
        text = text.lower()
        # Remove punctuation and split
        tokens = set(re.findall(r'[a-z0-9]+', text))
        # Add bigrams for better matching
        words = re.findall(r'[a-z0-9]+', text)
        bigrams = set(zip(words, words[1:]))
        tokens.update(bigrams)
        return tokens

    def _jaccard(set_a: set, set_b: set) -> float:
        if not set_a or not set_b:
            return 0.0
        return len(set_a & set_b) / len(set_a | set_b)

    # Build flat list of (task_id, step_description) for all level-2 subtasks
    # Handle both flat list and nested object formats
    task_descriptions = {}  # task_id -> list of step description strings
    for task_id, subtasks in level2_subtasks.items():
        descs = []
        for item in subtasks:
            if isinstance(item, dict):
                # Handle nested format: {"need_further_decompose": true, "subtasks": [...]}
                if "subtasks" in item and isinstance(item["subtasks"], list):
                    for inner in item["subtasks"]:
                        if isinstance(inner, dict):
                            descs.append(inner.get("description", ""))
                # Handle flat format: {"id": 1, "description": "..."}
                elif "description" in item:
                    descs.append(item["description"])
        task_descriptions[task_id] = descs

    # Compare each pair of different tasks
    overlap_pairs = []
    task_ids = list(task_descriptions.keys())

    for i in range(len(task_ids)):
        for j in range(i + 1, len(task_ids)):
            tid_a, tid_b = task_ids[i], task_ids[j]
            descs_a, descs_b = task_descriptions[tid_a], task_descriptions[tid_b]

            # Compare each step from task A against each step from task B
            max_sim = 0.0
            matched_pairs = []
            for da in descs_a:
                for db in descs_b:
                    tokens_a = _tokenize(da)
                    tokens_b = _tokenize(db)
                    sim = _jaccard(tokens_a, tokens_b)
                    if sim > max_sim:
                        max_sim = sim
                    if sim > 0.4:  # Threshold for flagging overlap
                        matched_pairs.append((da, db, sim))

            if matched_pairs or max_sim > 0.4:
                overlap_pairs.append({
                    "task_a": tid_a,
                    "task_b": tid_b,
                    "max_similarity": max_sim,
                    "matched_pairs": matched_pairs,
                })

    # Calculate per-task penalties based on max overlap with any other task
    per_task_penalties = {}
    for tid in task_ids:
        max_overlap = 0.0
        for pair in overlap_pairs:
            if pair["task_a"] == tid or pair["task_b"] == tid:
                max_overlap = max(max_overlap, pair["max_similarity"])
        # Penalty proportional to max overlap, capped at 0.5
        per_task_penalties[tid] = min(0.5, max_overlap)

    result = {
        "overlap_pairs": overlap_pairs,
        "penalty_applied": len(overlap_pairs) > 0,
        "per_task_penalties": per_task_penalties,
    }

    if overlap_pairs:
        logger.warning("⚠️ Cross-task overlap detected!")
        for pair in overlap_pairs:
            logger.warning(
                f"   Task {pair['task_a']} <-> Task {pair['task_b']}: "
                f"max similarity = {pair['max_similarity']:.3f}"
            )
            for da, db, sim in pair["matched_pairs"]:
                logger.warning(f"     [{sim:.3f}] \"{da[:60]}...\" <-> \"{db[:60]}...\"")

    return result


# ==================== Agent 2: Granularity Evaluation (Model-based) ====================
def granularity_evaluator_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    Agent 2: Granularity evaluation agent
    智能体2: 细粒度评估智能体 - 使用模型评估每个一级子任务是否需要进一步拆分
    
    Uses model to evaluate whether each level-1 subtask needs further decomposition
    """
    logger.info("=" * 80)
    logger.info("🤖 Agent 2: Granularity Evaluation (Model-based)")
    logger.info("=" * 80)
    
    level1_subtasks = state["level1_subtasks"]
    main_task = state.get("original_task", "")
    
    # Prepare subtasks text for prompt
    subtasks_text = "\n".join([
        f"{i+1}. {task.get('description', '')} (ID: {task.get('id', task.get('task_id', f'task_{i+1}'))})"
        for i, task in enumerate(level1_subtasks)
    ])
    
    # Call model for granularity evaluation
    logger.info("🧠 Calling local model for granularity evaluation...")
    prompt = PROMPTS["granularity_evaluate"].format(
        main_task=main_task,
        subtasks_text=subtasks_text
    )
    
    response = model_manager.generate(prompt, max_new_tokens=800)
    logger.info(f"📝 Agent 2 model output: {response[:300]}...")
    
    # Parse JSON response
    decomposable_tasks = []
    try:
        # Smart JSON extraction - support both array and object formats
        # First, clean the response by removing common invalid patterns
        cleaned_response = response
        
        # 清理常见的前缀噪声模式
        import re
        # 移除开头的代码块标记和前缀文本
        for prefix in ["'''", '"""', '```json', '```', '- [Support]:', '[Support]:', 'Output:', 'Response:']:
            if cleaned_response.strip().startswith(prefix):
                cleaned_response = cleaned_response.strip()[len(prefix):].strip()
        
        # Remove lines with only dots/ellipsis (common model placeholder)
        cleaned_response = re.sub(r'^\s*\.{3,}.*?\n', '', cleaned_response, flags=re.MULTILINE)
        cleaned_response = re.sub(r'^\s*…+.*?\n', '', cleaned_response, flags=re.MULTILINE)
        
        json_start = cleaned_response.find('{')
        array_start = cleaned_response.find('[')
        
        evaluations = []
        
        # Determine which format to parse
        if array_start != -1 and (json_start == -1 or array_start < json_start):
            # Array format: [{"task_id": 1, ...}, ...]
            logger.info("🔍 Detected array format JSON")
            bracket_count = 0
            json_end = -1
            for i in range(array_start, len(cleaned_response)):
                if cleaned_response[i] == '[':
                    bracket_count += 1
                elif cleaned_response[i] == ']':
                    bracket_count -= 1
                    if bracket_count == 0:
                        json_end = i + 1
                        break
            
            if json_end > array_start:
                json_str = cleaned_response[array_start:json_end]
                # Additional validation: check for placeholder patterns
                if '...' in json_str or '…' in json_str or 'evaluation results' in json_str.lower():
                    logger.warning(f"⚠️ JSON contains placeholders or template text: {json_str[:100]}")
                    raise ValueError("JSON contains placeholder patterns")
                # Try to parse
                try:
                    evaluations = json.loads(json_str)
                    # Validate that it's actually a list of evaluations
                    if not isinstance(evaluations, list):
                        raise ValueError("Parsed JSON is not a list")
                    if len(evaluations) == 0:
                        logger.warning("⚠️ Parsed empty array, trying to find next array...")
                        # Try to find the next array in the response
                        next_array_start = cleaned_response.find('[', json_end)
                        if next_array_start != -1:
                            logger.info(f"🔍 Found another array at position {next_array_start}, trying to parse it")
                            # Recursively try the next array
                            bracket_count = 0
                            next_json_end = -1
                            for i in range(next_array_start, len(cleaned_response)):
                                if cleaned_response[i] == '[':
                                    bracket_count += 1
                                elif cleaned_response[i] == ']':
                                    bracket_count -= 1
                                    if bracket_count == 0:
                                        next_json_end = i + 1
                                        break
                            if next_json_end > next_array_start:
                                next_json_str = cleaned_response[next_array_start:next_json_end]
                                if '...' not in next_json_str and '…' not in next_json_str:
                                    evaluations = json.loads(next_json_str)
                                    if len(evaluations) > 0:
                                        logger.info(f"✅ Successfully parsed second array with {len(evaluations)} items")
                        if len(evaluations) == 0:
                            raise ValueError("Parsed JSON is empty and no valid alternative found")
                    # Check first item has required fields
                    if len(evaluations) > 0 and not all(key in evaluations[0] for key in ['task_id', 'needs_decomposition']):
                        raise ValueError("Evaluation items missing required fields")
                except json.JSONDecodeError as je:
                    logger.error(f"JSON decode error: {je}")
                    raise
            else:
                raise ValueError("No matching closing bracket found")
                
        elif json_start != -1:
            # Object format: {"evaluations": [...]}
            logger.info("🔍 Detected object format JSON")
            brace_count = 0
            json_end = -1
            for i in range(json_start, len(cleaned_response)):
                if cleaned_response[i] == '{':
                    brace_count += 1
                elif cleaned_response[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        json_end = i + 1
                        break
            
            if json_end > json_start:
                json_str = cleaned_response[json_start:json_end]
                # Additional validation: check for placeholder patterns
                if '...' in json_str or '…' in json_str or 'evaluation results' in json_str.lower():
                    logger.warning(f"⚠️ JSON contains placeholders or template text: {json_str[:100]}")
                    raise ValueError("JSON contains placeholder patterns")
                result = json.loads(json_str)
                
                # Try different possible field names
                evaluations = result.get("evaluations") or result.get("evaluation") or result.get("tasks") or []
                
                # If result is a single evaluation, wrap it in a list
                if not evaluations and "task_id" in result:
                    evaluations = [result]
            else:
                raise ValueError("No matching closing brace found")
        else:
            raise ValueError("No JSON found")
        
        logger.info(f"✅ Parsed JSON with {len(evaluations)} evaluations")
        
        # Process evaluations
        if evaluations:
            for eval_item in evaluations:
                if eval_item.get("needs_decomposition", False):
                    # Find the corresponding task from level1_subtasks
                    task_id = eval_item.get("task_id")
                    for idx, task in enumerate(level1_subtasks):
                        current_id = task.get("id", task.get("task_id", f"task_{idx+1}"))
                        # Convert both to string for comparison to handle type mismatch
                        if str(current_id) == str(task_id):
                            decomposable_tasks.append({
                                "index": idx,
                                "task_id": current_id,
                                "description": task.get("description", ""),
                                "reason": eval_item.get("reason", ""),
                                "confidence": eval_item.get("confidence", 0.0)
                            })
                            logger.info(f"✅ {current_id} needs decomposition: {eval_item.get('reason', '')}")
                            break
                else:
                    logger.info(f"❌ {eval_item.get('task_id', 'Unknown')} does not need decomposition")
        else:
            logger.warning("⚠️ No evaluations found, using fallback logic")
            raise ValueError("Empty evaluations")
    
    except Exception as e:
        logger.error(f"❌ Granularity evaluation failed: {e}")
        logger.info("🔄 Using fallback logic: all tasks need decomposition")
        decomposable_tasks = [
            {
                "index": idx,
                "task_id": task.get("id", task.get("task_id", f"task_{idx+1}")),
                "description": task.get("description", "")
            }
            for idx, task in enumerate(level1_subtasks)
        ]
    
    # Update state
    state["evaluation_results"]["decomposable_tasks"] = decomposable_tasks
    state["messages"].append(AIMessage(
        content=f"Granularity evaluation completed: {len(decomposable_tasks)}/{len(level1_subtasks)} subtasks need further decomposition"
    ))
    
    # 返回监督者进行决策（纯监督者模式）
    state["next_agent"] = "supervisor"
    logger.info(f"➡️ Returning to Supervisor: {len(decomposable_tasks)} tasks evaluated")
    
    return state


# ==================== Supervisor Agent (Evaluator & Optimizer) ====================
def supervisor_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    Supervisor agent: Evaluates agent outputs and decides workflow
    监督者智能体：评估智能体输出并决定工作流程（纯监督者模式）
    
    Responsibilities:
    1. Evaluate Agent1's level-1 decomposition quality
    2. Decide whether to re-run Agent1 or proceed to Agent2
    3. Process Agent2's granularity evaluation and decide L2 decomposition
    4. Evaluate Agent1's level-2 decomposition quality (if applicable)
    5. Orchestrate overall workflow - ALL routing decisions made by Supervisor
    """
    logger.info("=" * 80)
    logger.info("👔 Supervisor: Evaluating and Coordinating Workflow")
    logger.info("=" * 80)
    
    current_stage = state.get("next_agent", "level1_decomposer")
    
    # ========== Stage 1: After Agent2 granularity evaluation (优先判断) ==========
    if current_stage == "supervisor" and "decomposable_tasks" in state.get("evaluation_results", {}) and "level1_score" in state.get("evaluation_results", {}):
        # Agent2 粒度评估完成后的决策
        decomposable_tasks = state["evaluation_results"]["decomposable_tasks"]
        
        if decomposable_tasks:
            logger.info(f"📍 Supervisor Decision: {len(decomposable_tasks)} tasks need L2 decomposition")
            logger.info("🔄 Routing to Agent1 (Level-2 Decomposition)")
            state["next_agent"] = "level2_decomposer"
        else:
            logger.info("📍 Supervisor Decision: No L2 decomposition needed")
            logger.info("✅ Routing to finalize")
            state["next_agent"] = "finalize"
    
    # ========== Stage 2: After Agent1 L1 execution ==========
    elif current_stage == "supervisor" and "level1_subtasks" in state and "level1_score" not in state.get("evaluation_results", {}):
        # Agent1 L1分解完成，但还未评估
        level1_subtasks = state["level1_subtasks"]
        iteration = state.get("iteration_count", 0)
        
        # Evaluate Agent1's output using model-based evaluation with retry
        logger.info("📊 Supervisor: Evaluating Agent1's level-1 decomposition using model...")

        # RAG retrieval: fetch reference examples as quality benchmarks
        logger.info("📚 Retrieving RAG reference examples for evaluation calibration...")
        rag_ref = rag_retrieve_task_examples.invoke({"question": state["original_task"]})

        evaluation_score = evaluate_task_quality_by_model(
            level1_subtasks,
            state["original_task"],
            model_manager,
            level="level1",
            max_retries=DECOMPOSITION_CONFIG["max_evaluation_retries"],
            min_acceptable_score=DECOMPOSITION_CONFIG["min_acceptable_evaluation_score"],
            rag_examples=rag_ref,
        )
        logger.info(f"📈 Final model evaluation score: {evaluation_score:.2f}")
        
        state["evaluation_results"] = {"level1_score": evaluation_score}
        
        # Decision: Optimize or proceed?
        if evaluation_score < DECOMPOSITION_CONFIG["optimization_target_score"] and iteration < 2:
            logger.warning(f"⚠️ Score {evaluation_score:.2f} below target {DECOMPOSITION_CONFIG['optimization_target_score']}")
            logger.info("🔄 Supervisor Decision: Re-run Agent1 with optimization prompt")
            
            state["iteration_count"] = iteration + 1
            state["next_agent"] = "level1_decomposer"  # 重新执行 Agent1
            state["optimization_mode"] = True  # 标记为优化模式
        else:
            logger.info("✅ Supervisor Decision: Proceed to Agent2 (Granularity Evaluation)")
            state["iteration_count"] = iteration + 1
            state["next_agent"] = "granularity_evaluator"
            state["optimization_mode"] = False
    
    # ========== Stage 3: Initial entry point ==========
    elif current_stage == "level1_decomposer":
        logger.info("📍 Supervisor: Routing to Agent1 (Level-1 Decomposition)")
        state["next_agent"] = "level1_decomposer"
    
    # ========== Stage 4: After Agent1 level-2 execution (if needed) ==========
    elif current_stage == "supervisor_level2" and "level2_subtasks" in state:
        logger.info("📊 Supervisor: Evaluating Agent1's level-2 decomposition...")

        level2_subtasks = state["level2_subtasks"]
        level2_iteration = state.get("level2_iteration_count", 0)
        all_level1_tasks = state.get("level1_subtasks", [])

        # ---- Step 1: 启发式交叉检查（词级别相似度检测跨任务内容重复）----
        overlap_result = detect_cross_task_overlap(level2_subtasks, all_level1_tasks)
        state["evaluation_results"]["cross_task_overlap"] = overlap_result

        # 构建每个task_id到其描述的映射，用于生成兄弟上下文
        task_desc_map = {}
        for t in all_level1_tasks:
            tid = t.get("id") or t.get("task_id", "")
            task_desc_map[str(tid)] = t.get("description", "")

        # ---- Step 2: 评估每个二级任务分解的质量 ----
        all_level2_scores = {}
        total_score = 0.0
        valid_count = 0

        for task_id, subtasks in level2_subtasks.items():
            if subtasks:  # 只评估非空的子任务
                # 找到对应的一级任务描述作为 original_task
                parent_task_desc = task_desc_map.get(str(task_id), "")

                if parent_task_desc:
                    # RAG retrieval for evaluation calibration
                    logger.info(f"📚 Retrieving RAG reference for evaluating {task_id}...")
                    rag_ref = rag_retrieve_task_examples.invoke({"question": parent_task_desc})

                    # 构建兄弟上下文（评估时也告诉模型其他任务做了什么）
                    eval_sibling_lines = []
                    for sid, sdesc in task_desc_map.items():
                        if str(sid) != str(task_id):
                            eval_sibling_lines.append(f"  - Task {sid}: {sdesc}")
                    eval_sibling_context = ""
                    if eval_sibling_lines:
                        eval_sibling_context = "\n".join(eval_sibling_lines)

                    score = evaluate_task_quality_by_model(
                        subtasks,
                        parent_task_desc,
                        model_manager,
                        level="level2",
                        max_retries=DECOMPOSITION_CONFIG["max_evaluation_retries"],
                        min_acceptable_score=DECOMPOSITION_CONFIG["min_acceptable_evaluation_score"],
                        sibling_context=eval_sibling_context,
                        rag_examples=rag_ref,
                    )

                    # 应用交叉检查惩罚: 若词级别检测到重叠 > 0.4，下调分数
                    overlap_penalty = overlap_result["per_task_penalties"].get(task_id, 0.0)
                    if overlap_penalty > 0.1:
                        adjusted_score = max(0.0, score - overlap_penalty)
                        logger.warning(
                            f"  - {task_id}: model score = {score:.2f}, "
                            f"overlap penalty = {overlap_penalty:.2f}, "
                            f"adjusted = {adjusted_score:.2f}"
                        )
                        score = adjusted_score

                    all_level2_scores[task_id] = score
                    total_score += score
                    valid_count += 1
                    logger.info(f"  - {task_id}: final score = {score:.2f}")

        # 计算平均分
        avg_score = total_score / valid_count if valid_count > 0 else 0.0
        logger.info(f"📈 Level-2 average evaluation score: {avg_score:.2f}")

        # 更新评估结果
        state["evaluation_results"]["level2_scores"] = all_level2_scores
        state["evaluation_results"]["level2_avg_score"] = avg_score

        # ---- Step 3: 决策 ----
        # 如果有跨任务重叠，生成具体反馈
        overlap_hint = ""
        if overlap_result["penalty_applied"]:
            overlap_hint = "\n\n【跨任务内容重复警告】检测到以下任务之间存在内容重叠:\n"
            for pair in overlap_result["overlap_pairs"]:
                overlap_hint += (
                    f"  - Task {pair['task_a']} 与 Task {pair['task_b']} "
                    f"内容高度相似 (similarity={pair['max_similarity']:.3f})\n"
                )
            overlap_hint += (
                "请确保每个任务只分解属于自己的步骤，不要重复其他任务已覆盖的内容。"
            )
            state["overlap_feedback"] = overlap_hint  # 存入 state 供优化轮次使用

        # 决策：是否需要优化 level2
        if avg_score < DECOMPOSITION_CONFIG["optimization_target_score"] and level2_iteration < 2:
            logger.warning(f"⚠️ Level-2 avg score {avg_score:.2f} below target {DECOMPOSITION_CONFIG['optimization_target_score']}")
            logger.info(f"🔄 Supervisor Decision: Re-run Agent1 (level-2) with optimization prompt (iteration {level2_iteration + 1}/2)")
            state["next_agent"] = "level2_decomposer"
            state["level2_iteration_count"] = level2_iteration + 1
            state["optimization_mode"] = True  # 标记为优化模式
        else:
            if level2_iteration >= 2:
                logger.info(f"⏸️ Max iterations (2) reached for level-2, finalizing with score {avg_score:.2f}")
            logger.info("✅ Supervisor Decision: Finalize results")
            state["next_agent"] = "finalize"
            state["optimization_mode"] = False
    
    else:
        # Default routing
        logger.info(f"📍 Supervisor: Default routing to {current_stage}")
    
    return state


def finalize_results(state: AgentState) -> AgentState:
    """
    Finalize results
    整合最终结果
    """
    logger.info("=" * 80)
    logger.info("✅ Final Result Integration")
    logger.info("=" * 80)
    
    # Count total level-2 subtasks
    total_level2 = sum(len(tasks) for tasks in state["level2_subtasks"].values())
    
    final_result = {
        "original_task": state["original_task"],
        "level1_subtasks": state["level1_subtasks"],
        "level2_subtasks": state["level2_subtasks"],
        "evaluation": state["evaluation_results"],
        "optimization_stats": {
            "level1_iterations": state.get("iteration_count", 1),
            "level1_target_score": DECOMPOSITION_CONFIG["optimization_target_score"],
            "level2_threshold": 0.6,
            "total_level1_tasks": len(state["level1_subtasks"]),
            "total_level2_tasks": total_level2
        },
        "timestamp": datetime.now().isoformat()
    }
    
    state["final_result"] = final_result
    state["next_agent"] = "END"
    
    logger.info("🎉 Task decomposition process completed!")
    
    return state


# ==================== Routing Function ====================
def route_agent(state: AgentState) -> str:
    """
    Determine next node based on state
    根据状态决定下一个节点
    """
    next_agent = state.get("next_agent", "END")
    
    route_map = {
        "level1_decomposer": "level1_decomposer",
        "supervisor": "supervisor",  # 新增：返回 Supervisor
        "supervisor_level2": "supervisor",  # 新增：level2 后返回 Supervisor
        "granularity_evaluator": "granularity_evaluator",
        "level2_decomposer": "level1_decomposer",  # 复用 Agent1 处理 level-2
        "finalize": "finalize",
        "END": END
    }
    
    return route_map.get(next_agent, END)


# ==================== Build LangGraph ====================
def create_multi_agent_graph(model_manager: LocalModelManager):
    """
    Create multi-agent workflow graph
    创建多智能体工作流图
    """
    
    # Create state graph
    workflow = StateGraph(AgentState)
    
    # Add nodes (Agent1 is reused for both level-1 and level-2)
    workflow.add_node("supervisor", lambda state: supervisor_agent(state, model_manager))
    workflow.add_node("level1_decomposer", lambda state: level1_decompose_agent(state, model_manager))
    workflow.add_node("granularity_evaluator", lambda state: granularity_evaluator_agent(state, model_manager))
    workflow.add_node("finalize", finalize_results)
    
    # Set entry point
    workflow.set_entry_point("supervisor")
    
    # Add edges (workflow with Supervisor control)
    workflow.add_conditional_edges(
        "supervisor",
        route_agent,
        {
            "level1_decomposer": "level1_decomposer",
            "granularity_evaluator": "granularity_evaluator",
            "supervisor": "supervisor",  # 允许 Supervisor 自循环
            "finalize": "finalize",
            END: END
        }
    )
    workflow.add_conditional_edges(
        "level1_decomposer",
        route_agent,
        {
            "supervisor": "supervisor",  # Agent1 完成后返回 Supervisor（L1和L2都适用）
            END: END
        }
    )
    workflow.add_conditional_edges(
        "granularity_evaluator",
        route_agent,
        {
            "supervisor": "supervisor",  # 返回监督者进行决策（纯监督者模式）
            END: END
        }
    )
    workflow.add_edge("finalize", END)
    
    # Compile graph
    app = workflow.compile()
    
    return app


# ==================== Main Function ====================
def run_multi_agent_decomposition(task: str) -> Dict:
    """
    Run multi-agent task decomposition system
    运行多智能体任务分解系统
    
    Args:
        task: Original GIS task description
    
    Returns:
        Complete decomposition result
    """
    logger.info("🚀 Starting LangGraph multi-agent task decomposition system")
    logger.info(f"📝 Original task: {task}")
    
    # Initialize model
    model_manager = LocalModelManager()
    
    # Create graph
    app = create_multi_agent_graph(model_manager)
    
    # Initial state
    initial_state: AgentState = {
        "messages": [HumanMessage(content=task)],
        "original_task": task,
        "level1_subtasks": [],
        "level2_subtasks": {},
        "evaluation_results": {},
        "next_agent": "level1_decomposer",
        "final_result": None,
        "iteration_count": 0
    }
    
    # Execute graph
    final_state = app.invoke(initial_state)
    
    # Return result
    return final_state["final_result"]


# ==================== Test Entry ====================
if __name__ == "__main__":
    test_task = "Given DEM file (DEM30.tif) and rainfall file (Rainfall30.tif) are already loaded, perform raster filtering to extract areas that satisfy ALL three conditions:1.The aspect is east-facing (between 45° and 135°).\n2.The slope is between 9° and 30°.\n3.The annual rainfall is greater than 1000 mm."
    
    result = run_multi_agent_decomposition(test_task)
    
    print("\n" + "=" * 80)
    print("📊 Final Decomposition Result:")
    print("=" * 80)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # Save result
    output_file = f"langgraph_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Result saved to: {output_file}")
