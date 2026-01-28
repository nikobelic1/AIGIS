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


# ==================== Agent 1: Level-1 Task Decomposition (Evaluator-Optimizer) ====================
def level1_decompose_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    Agent 1: Level-1 task decomposition
    智能体1: 一级任务分解 - 使用Evaluator-Optimizer模式，基于准确性和完整性评估
    
    Uses Evaluator-Optimizer pattern, evaluating based on accuracy and completeness
    """
    logger.info("=" * 80)
    logger.info("🤖 Agent 1: Level-1 Task Decomposition (Evaluator-Optimizer)")
    logger.info("=" * 80)
    
    original_task = state["original_task"]
    iteration = state.get("iteration_count", 0)
    
    # Step 1: Use RAG tool to retrieve examples
    logger.info("📚 Calling RAG tool to retrieve task examples...")
    rag_examples = rag_retrieve_task_examples.invoke({"question": original_task})
    
    # Step 2: Use local model for level-1 task decomposition
    logger.info("🔄 Using local model for level-1 task decomposition...")
    prompt = PROMPTS["level1_decompose"].format(
        task=original_task,
        examples=rag_examples
    )
    
    response = model_manager.generate(prompt, max_new_tokens=500)
    logger.info(f"📝 Model output: {response[:200]}...")
    
    # Step 3: Parse JSON result
    try:
        # Try to extract JSON - support both object and array formats
        json_start = response.find('{')
        array_start = response.find('[')
        
        # Determine which format to parse
        if array_start != -1 and (json_start == -1 or array_start < json_start):
            # Array format: [{"id": 1, ...}, {"id": 2, ...}]
            # Find the matching closing bracket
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
                level1_subtasks = json.loads(json_str)
            else:
                raise ValueError("No matching closing bracket found")
        elif json_start != -1:
            # Object format: {"subtasks": [...]}
            json_end = response.rfind('}') + 1
            if json_end > json_start:
                json_str = response[json_start:json_end]
                result = json.loads(json_str)
                level1_subtasks = result.get("subtasks", [])
        else:
            raise ValueError("No valid JSON format found")
        
        logger.info(f"✅ Successfully parsed {len(level1_subtasks)} level-1 subtasks")
        
    except Exception as e:
        logger.error(f"❌ JSON parsing failed: {e}")
        logger.info(f"🔍 Raw response: {response[:500]}")
        level1_subtasks = []
    
    # Step 4: Evaluator - Evaluate accuracy and completeness
    logger.info("📊 Evaluator: Evaluating accuracy and completeness of level-1 tasks...")
    evaluation_score = evaluate_level1_quality(level1_subtasks, original_task)
    logger.info(f"📈 Evaluation score: {evaluation_score:.2f}")
    
    # Step 5: Optimizer - If score is insufficient, perform optimization
    if evaluation_score < DECOMPOSITION_CONFIG["optimization_target_score"] and iteration < 2:
        logger.warning(f"⚠️ Score {evaluation_score:.2f} below target {DECOMPOSITION_CONFIG['optimization_target_score']}")
        logger.info("🔄 Optimizer: Entering optimization process...")
        
        # Generate improvement prompt
        improvement_prompt = f"""
Please improve the following level-1 task decomposition. Current score: {evaluation_score:.2f}

Original Task: {original_task}

Current Subtasks:
{json.dumps(level1_subtasks, indent=2, ensure_ascii=False)}

Issues:
- Completeness: Does it cover all aspects of the original task?
- Accuracy: Are the subtasks correctly defined?
- Independence: Are subtasks independent enough?

Please output improved subtasks in JSON format.
"""
        
        improved_response = model_manager.generate(improvement_prompt, max_new_tokens=500)
        
        try:
            json_start = improved_response.find('{')
            json_end = improved_response.rfind('}') + 1
            if json_start != -1:
                improved_result = json.loads(improved_response[json_start:json_end])
                level1_subtasks = improved_result.get("subtasks", level1_subtasks)
                logger.info("✅ Optimization completed")
        except:
            logger.warning("⚠️ Optimization failed, using original result")
    
    # Update state
    state["level1_subtasks"] = level1_subtasks
    state["evaluation_results"] = {"level1_score": evaluation_score}
    state["iteration_count"] = iteration + 1
    state["messages"].append(AIMessage(content=f"Level-1 decomposition completed, {len(level1_subtasks)} subtasks, score: {evaluation_score:.2f}"))
    state["next_agent"] = "granularity_evaluator"
    
    return state


def evaluate_level1_quality(subtasks: List[Dict], original_task: str) -> float:
    """
    Evaluate the quality of level-1 task decomposition (accuracy and completeness)
    评估一级任务分解的质量（准确性和完整性）
    """
    if not subtasks:
        return 0.0
    
    score = 0.5  # Base score
    
    # Check quantity (2-5 is optimal)
    if 2 <= len(subtasks) <= 5:
        score += 0.2
    
    # Check if each subtask has description
    if all("description" in task for task in subtasks):
        score += 0.2
    
    # Check if dependencies are defined
    if any("dependencies" in task for task in subtasks):
        score += 0.1
    
    return min(score, 1.0)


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
        
        # Remove lines with only dots/ellipsis (common model placeholder)
        import re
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
    
    if decomposable_tasks:
        state["next_agent"] = "level2_decomposer"
        logger.info(f"➡️ Routing to Agent 3: {len(decomposable_tasks)} tasks need level-2 decomposition")
    else:
        state["next_agent"] = "finalize"
        logger.info("➡️ Routing to finalize: No tasks need further decomposition")
    
    return state


# ==================== Agent 3: Level-2 Task Decomposition (Evaluator-Optimizer) ====================
def level2_decompose_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    Agent 3: Level-2 task decomposition
    智能体3: 二级任务分解 - 使用Evaluator-Optimizer模式，对可分的一级子任务进行二级拆分
    
    Uses Evaluator-Optimizer pattern to perform level-2 decomposition on decomposable level-1 subtasks
    """
    logger.info("=" * 80)
    logger.info("🤖 Agent 3: Level-2 Task Decomposition (Evaluator-Optimizer)")
    logger.info("=" * 80)
    
    decomposable_tasks = state["evaluation_results"]["decomposable_tasks"]
    level2_subtasks = {}
    
    for task_info in decomposable_tasks:
        task_id = task_info["task_id"]
        task_desc = task_info["description"]
        
        logger.info(f"🔄 Decomposing task: {task_id}")
        
        # Step 1: Use RAG tool to retrieve examples
        logger.info("📚 Calling RAG tool for retrieval...")
        rag_examples = rag_retrieve_task_examples.invoke({"question": task_desc})
        
        # Step 2: Use local model for level-2 task decomposition
        prompt = PROMPTS.get("level2_decompose", PROMPTS["level1_decompose"]).format(
            parent_task=state.get("original_task", ""),
            current_task=task_desc,
            examples=rag_examples
        )
        
        response = model_manager.generate(prompt, max_new_tokens=500)
        logger.info(f"📝 Agent 3 model output: {response[:300]}...")
        
        # Step 3: Parse JSON with intelligent format detection
        try:
            # Detect array format [...] or object format {...}
            array_start = response.find('[')
            json_start = response.find('{')
            
            subtasks = []
            
            # Check if array format appears before object format
            if array_start != -1 and (json_start == -1 or array_start < json_start):
                logger.info("🔍 Detected array format JSON for Level-2 decomposition")
                # Array format: [{...}, {...}]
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
                    subtasks = json.loads(response[array_start:array_end])
                    if not isinstance(subtasks, list):
                        subtasks = [subtasks]
            
            elif json_start != -1:
                logger.info("🔍 Detected object format JSON for Level-2 decomposition")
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
                    result = json.loads(response[json_start:json_end])
                    # Support multiple field names
                    subtasks = result.get("subtasks") or result.get("subtask") or result.get("steps") or []
            
            if not subtasks:
                logger.warning("⚠️ No subtasks found in response, skipping evaluation")
            else:
                # Step 4: Evaluator - Evaluate quality with max iterations
                max_iterations = 2
                current_iteration = 0
                
                while current_iteration < max_iterations:
                    eval_score = evaluate_level1_quality(subtasks, task_desc)
                    logger.info(f"📊 Level-2 evaluation score: {eval_score:.2f} (iteration {current_iteration + 1}/{max_iterations})")
                    
                    # Step 5: Optimizer - Perform optimization if needed
                    if eval_score < 0.6:
                        logger.info(f"🔄 Performing optimization (score {eval_score:.2f} < 0.6)...")
                        
                        improvement_prompt = f"""
Please improve the following level-2 task decomposition. Current score: {eval_score:.2f}

Parent Task: {state.get("original_task", "")}
Current Subtask: {task_desc}

Current Level-2 Steps:
{json.dumps(subtasks, indent=2, ensure_ascii=False)}

Issues to address:
- Are the steps specific and actionable?
- Do they cover all aspects of the subtask?
- Are they in the correct execution order?

Output improved steps in JSON format: {{"subtasks": [...]}}
"""
                        
                        try:
                            improved_response = model_manager.generate(improvement_prompt, max_new_tokens=400)
                            logger.info(f"📝 Agent 3 optimization output: {improved_response[:300]}...")
                            
                            # Parse improved response
                            array_start_opt = improved_response.find('[')
                            json_start_opt = improved_response.find('{')
                            
                            optimized_subtasks = subtasks
                            
                            if array_start_opt != -1 and (json_start_opt == -1 or array_start_opt < json_start_opt):
                                # Array format
                                bracket_count = 0
                                array_end_opt = array_start_opt
                                for i in range(array_start_opt, len(improved_response)):
                                    if improved_response[i] == '[':
                                        bracket_count += 1
                                    elif improved_response[i] == ']':
                                        bracket_count -= 1
                                        if bracket_count == 0:
                                            array_end_opt = i + 1
                                            break
                                
                                if array_end_opt > array_start_opt:
                                    optimized_subtasks = json.loads(improved_response[array_start_opt:array_end_opt])
                                    if not isinstance(optimized_subtasks, list):
                                        optimized_subtasks = [optimized_subtasks]
                            elif json_start_opt != -1:
                                # Object format
                                brace_count = 0
                                json_end_opt = json_start_opt
                                for i in range(json_start_opt, len(improved_response)):
                                    if improved_response[i] == '{':
                                        brace_count += 1
                                    elif improved_response[i] == '}':
                                        brace_count -= 1
                                        if brace_count == 0:
                                            json_end_opt = i + 1
                                            break
                                
                                if json_end_opt > json_start_opt:
                                    improved_result = json.loads(improved_response[json_start_opt:json_end_opt])
                                    optimized_subtasks = improved_result.get("subtasks") or improved_result.get("subtask") or improved_result.get("steps") or subtasks
                            
                            # Re-evaluate optimized result
                            new_score = evaluate_level1_quality(optimized_subtasks, task_desc)
                            logger.info(f"📈 Optimized score: {new_score:.2f}")
                            
                            if new_score > eval_score:
                                subtasks = optimized_subtasks
                                logger.info("✅ Optimization successful, using improved result")
                                if new_score >= 0.6:
                                    logger.info("✅ Score now meets threshold, stopping optimization")
                                    break
                            else:
                                logger.info("⚠️ Optimization did not improve score, keeping original")
                            
                            current_iteration += 1
                            
                        except Exception as opt_error:
                            logger.warning(f"⚠️ Optimization failed: {opt_error}, using original result")
                            break
                    else:
                        # Score meets threshold, no optimization needed
                        logger.info("✅ Score meets threshold, no optimization needed")
                        break
            
            level2_subtasks[task_id] = subtasks
            logger.info(f"✅ {task_id} decomposed into {len(subtasks)} level-2 subtasks")
        
        except Exception as e:
            logger.error(f"❌ {task_id} decomposition failed: {e}")
            level2_subtasks[task_id] = []
    
    # Update state
    state["level2_subtasks"] = level2_subtasks
    state["messages"].append(AIMessage(
        content=f"Level-2 decomposition completed, processed {len(decomposable_tasks)} tasks"
    ))
    state["next_agent"] = "finalize"
    
    return state


# ==================== Supervisor Agent ====================
def supervisor_agent(state: AgentState) -> AgentState:
    """
    Supervisor agent: Coordinates the workflow of three agents
    监管者智能体：协调三个智能体的工作流程
    """
    logger.info("=" * 80)
    logger.info("👔 Supervisor: Coordinating multi-agent workflow")
    logger.info("=" * 80)
    
    # Determine next step based on current state
    next_agent = state.get("next_agent", "level1_decomposer")
    
    logger.info(f"📍 Current state: next_agent = {next_agent}")
    
    # Supervisor only makes routing decisions, actual work is done by agents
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
        "granularity_evaluator": "granularity_evaluator",
        "level2_decomposer": "level2_decomposer",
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
    
    # Add nodes
    workflow.add_node("supervisor", supervisor_agent)
    workflow.add_node("level1_decomposer", lambda state: level1_decompose_agent(state, model_manager))
    workflow.add_node("granularity_evaluator", lambda state: granularity_evaluator_agent(state, model_manager))
    workflow.add_node("level2_decomposer", lambda state: level2_decompose_agent(state, model_manager))
    workflow.add_node("finalize", finalize_results)
    
    # Set entry point
    workflow.set_entry_point("supervisor")
    
    # Add edges (workflow)
    workflow.add_edge("supervisor", "level1_decomposer")
    workflow.add_conditional_edges(
        "level1_decomposer",
        route_agent,
        {
            "granularity_evaluator": "granularity_evaluator",
            END: END
        }
    )
    workflow.add_conditional_edges(
        "granularity_evaluator",
        route_agent,
        {
            "level2_decomposer": "level2_decomposer",
            "finalize": "finalize",
            END: END
        }
    )
    workflow.add_conditional_edges(
        "level2_decomposer",
        route_agent,
        {
            "finalize": "finalize",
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
    test_task = "分析某城市的人口密度分布并生成热力图"
    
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
