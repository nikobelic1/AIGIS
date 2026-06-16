# -*- coding: utf-8 -*-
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
    decomposable_tasks: List[Dict]  # Tasks flagged for L2 decomposition by granularity evaluator
    final_result: Optional[Dict]  # Final result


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


# ==================== Text Similarity Utility ====================
def _compute_text_similarity(text1: str, text2: str) -> float:
    """
    Compute simple Jaccard word-overlap similarity between two short texts.
    Used to detect duplicate steps across L1/L2 decomposition levels.
    """
    # Tokenize: lowercase, split on whitespace, remove very short words
    words1 = {w.lower().strip('.,;:()-[]') for w in text1.split() if len(w) > 2}
    words2 = {w.lower().strip('.,;:()-[]') for w in text2.split() if len(w) > 2}

    if not words1 or not words2:
        return 0.0

    intersection = words1 & words2
    union = words1 | words2
    return len(intersection) / len(union)


def _deduplicate_l2_steps(l2_steps: List[Dict], sibling_tasks: List[Dict],
                           current_task_id: str, threshold: float = 0.45) -> List[Dict]:
    """
    Remove L2 steps that duplicate sibling L1 tasks.

    Compares each L2 step description against ALL sibling L1 task descriptions.
    If Jaccard word-overlap similarity exceeds threshold, the step is removed
    (it's likely regurgitating a sibling task rather than decomposing the current one).

    Args:
        l2_steps: Generated L2 steps
        sibling_tasks: All L1 subtasks (used as reference for dedup)
        current_task_id: The L1 task being decomposed (excluded from comparison)
        threshold: Jaccard similarity threshold for dedup (default 0.45)

    Returns:
        Filtered L2 steps with duplicates removed
    """
    if not l2_steps or not sibling_tasks:
        return l2_steps

    # Build list of sibling descriptions (exclude the current task itself)
    sibling_descs = []
    for t in sibling_tasks:
        sid = str(t.get("id") or t.get("task_id", ""))
        if sid != current_task_id:
            sibling_descs.append(t.get("description", ""))

    if not sibling_descs:
        return l2_steps

    filtered = []
    removed = []
    for step in l2_steps:
        step_desc = step.get("description", "")
        max_sim = 0.0
        best_match = ""
        for sib_desc in sibling_descs:
            sim = _compute_text_similarity(step_desc, sib_desc)
            if sim > max_sim:
                max_sim = sim
                best_match = sib_desc

        if max_sim >= threshold:
            removed.append(f"  ✂️  Removed: \"{step_desc[:80]}...\" (similarity={max_sim:.2f} with sibling: \"{best_match[:60]}...\")")
        else:
            filtered.append(step)

    if removed:
        logger.info(f"🔍 L2 Dedup for Task {current_task_id}: removed {len(removed)}/{len(l2_steps)} duplicate steps:")
        for r in removed:
            logger.info(r)
    else:
        logger.info(f"✅ L2 Dedup for Task {current_task_id}: no duplicates found among {len(l2_steps)} steps")

    return filtered


# ==================== Agent 1: Level-1 Task Decomposition ====================
def level1_decompose_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    Agent 1: Level-1 task decomposition.
    Decomposes the original task into 3-8 relatively independent subtasks.
    """
    logger.info("=" * 80)
    logger.info("🤖 Agent 1: Level-1 Task Decomposition")
    logger.info("=" * 80)

    original_task = state["original_task"]

    # Step 1: RAG retrieve examples
    logger.info("📚 RAG retrieval for L1 decomposition...")
    rag_examples = rag_retrieve_task_examples.invoke({"question": original_task})

    # Step 2: Generate L1 decomposition
    logger.info("🔄 Generating L1 decomposition...")
    prompt = PROMPTS["level1_decompose"].format(
        task=original_task,
        examples=rag_examples
    )

    response = model_manager.generate(prompt, max_new_tokens=2000)
    logger.info(f"📝 L1 output: {response[:200]}...")

    # Step 3: Parse JSON result
    level1_subtasks = _parse_decomposition_json(response, "level1")

    state["level1_subtasks"] = level1_subtasks
    state["messages"].append(AIMessage(content=f"Agent 1: Generated {len(level1_subtasks)} level-1 subtasks"))
    logger.info(f"✅ L1 decomposition complete: {len(level1_subtasks)} subtasks")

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


# ==================== Agent 2: Granularity Evaluation (RAG-based) ====================
def _parse_rag_relevance(rag_text: str) -> float:
    """Extract relevance score from RAG retrieval result text."""
    import re
    match = re.search(r'Relevance:\s*([\d.]+)', rag_text)
    return float(match.group(1)) if match else 0.0


def granularity_evaluator_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    RAG-based granularity evaluation agent.
    Uses RAG retrieval with relevance threshold to decide if L1 subtasks need L2 decomposition.
    RAG relevance >= threshold → trust retrieved evidence
    RAG relevance < threshold → model uses own judgment
    """
    logger.info("=" * 80)
    logger.info("\U0001f50d Granularity Evaluation Agent (RAG-based)")
    logger.info("=" * 80)

    level1_subtasks = state["level1_subtasks"]
    main_task = state.get("original_task", "")
    threshold = DECOMPOSITION_CONFIG["rag_relevance_threshold"]

    # Step 1: RAG retrieve for each subtask, parse relevance scores
    rag_results = {}  # task_id -> {"relevance": float, "example_text": str}
    for task in level1_subtasks:
        task_id = str(task.get("id") or task.get("task_id", ""))
        task_desc = task.get("description", "")

        logger.info(f"\U0001f4da RAG retrieval for Task {task_id}: {task_desc[:60]}...")
        rag_text = rag_retrieve_task_examples.invoke({"question": task_desc})
        relevance = _parse_rag_relevance(rag_text)

        rag_results[task_id] = {"relevance": relevance, "example_text": rag_text}
        status = "\u2705 above threshold" if relevance >= threshold else "\u26a0\ufe0f below threshold"
        logger.info(f"  Relevance: {relevance:.4f} {status}")

    # Step 2: Build prompt with subtasks and RAG evidence
    subtasks_text = "\n".join([
        f"{task.get('id') or task.get('task_id', f'task_{i+1}')}. {task.get('description', '')}"
        for i, task in enumerate(level1_subtasks)
    ])

    rag_section_parts = []
    for task_id, rag_info in rag_results.items():
        rag_section_parts.append(
            f"--- RAG Results for Task {task_id} ---\n"
            f"Relevance Score: {rag_info['relevance']:.4f} "
            f"({'HIGH - trust this evidence for decision' if rag_info['relevance'] >= threshold else 'LOW - use your own judgment'})\n"
            f"Retrieved Example:\n{rag_info['example_text']}\n"
        )
    rag_section = "\n".join(rag_section_parts)

    prompt = PROMPTS["granularity_evaluate"].format(
        main_task=main_task,
        subtasks_text=subtasks_text,
        rag_section=rag_section,
        threshold=threshold,
    )

    # Step 3: Call model
    response = model_manager.generate(prompt, max_new_tokens=800)
    logger.info(f"📝 Granularity evaluation full output:\n{response}")

    # Step 4: Parse JSON response (bracket-counting to avoid extra-text pollution)
    decomposable_tasks = []
    try:
        cleaned = response
        for prefix in ["```json", "```", "Output:", "Response:"]:
            if cleaned.strip().startswith(prefix):
                cleaned = cleaned.strip()[len(prefix):].strip()

        array_start = cleaned.find("[")
        json_end = -1
        if array_start != -1:
            # Bracket counting: find the matching closing bracket
            bracket_count = 0
            for i in range(array_start, len(cleaned)):
                if cleaned[i] == '[':
                    bracket_count += 1
                elif cleaned[i] == ']':
                    bracket_count -= 1
                    if bracket_count == 0:
                        json_end = i + 1
                        break

        if json_end > array_start:
            json_str = cleaned[array_start:json_end]
            evaluations = json.loads(json_str)

            # Post-process: use model judgment (RAG relevance is supplementary, not a hard gate)
            # The L2 dedup + forbidden steps mechanism handles quality control downstream
            for eval_item in evaluations:
                if not isinstance(eval_item, dict):
                    continue
                tid = str(eval_item.get("task_id", ""))
                rag_rel = float(eval_item.get("rag_relevance", 0.0))
                model_says_decompose = eval_item.get("needs_decomposition", False)
                model_reason = eval_item.get("reason", "")

                # Log confidence tier (RAG relevance is supplementary info, not a hard gate)
                if rag_rel >= threshold:
                    confidence = "HIGH" if model_says_decompose else "HIGH (model says no)"
                else:
                    confidence = "LOW (RAG below threshold, trusting model judgment)"

                if model_says_decompose:
                    for task in level1_subtasks:
                        current_id = str(task.get("id") or task.get("task_id", ""))
                        if current_id == tid:
                            decomposable_tasks.append({
                                "task_id": current_id,
                                "description": task.get("description", ""),
                                "reason": model_reason,
                                "rag_relevance": rag_rel,
                                "rag_based": rag_rel >= threshold,
                            })
                            logger.info(
                                f"  \u2705 Task {tid} needs L2 [{confidence}]: {model_reason} "
                                f"(RAG relevance={rag_rel:.2f})"
                            )
                            break
                else:
                    logger.info(
                        f"  \u274c Task {tid}: model says no decomposition [{confidence}]. "
                        f"({model_reason})"
                    )
        else:
            raise ValueError("No JSON array found in response")
    except Exception as e:
        logger.error(f"\u274c Granularity evaluation parsing failed: {e}")
        logger.info("\U0001f504 Fallback: parsing failed, defaulting to NO decomposition (conservative)")
        decomposable_tasks = []  # No decomposition when we can't reliably evaluate

    state["decomposable_tasks"] = decomposable_tasks
    state["messages"].append(AIMessage(
        content=f"Granularity evaluation: {len(decomposable_tasks)}/{len(level1_subtasks)} tasks need L2 decomposition"
    ))
    logger.info(f"\u27a1\ufe0f {len(decomposable_tasks)} tasks flagged for L2 decomposition")
    return state


# ==================== Agent 3: Level-2 Task Decomposition ====================
def level2_decompose_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    Level-2 task decomposition agent.
    Decomposes L1 subtasks flagged by granularity evaluator into specific operational steps.
    Includes sibling task context to prevent cross-task content duplication.
    """
    logger.info("=" * 80)
    logger.info("\U0001f527 Level-2 Task Decomposition Agent")
    logger.info("=" * 80)

    decomposable_tasks = state.get("decomposable_tasks", [])
    all_level1_tasks = state.get("level1_subtasks", [])
    level2_subtasks = {}

    if not decomposable_tasks:
        logger.info("No tasks flagged for L2 decomposition, skipping.")
        state["level2_subtasks"] = {}
        return state

    for task_info in decomposable_tasks:
        task_id = str(task_info["task_id"])
        task_desc = task_info.get("description", "")

        logger.info(f"\U0001f504 L2 decomposing Task {task_id}: {task_desc[:60]}...")

        # RAG retrieval
        rag_examples = rag_retrieve_task_examples.invoke({"question": task_desc})

        # Build full subtask context with current position marked
        all_lines = []
        sibling_descs = []
        for t in all_level1_tasks:
            sid = str(t.get("id") or t.get("task_id", ""))
            desc = t.get('description', '')
            if sid == task_id:
                all_lines.append(f"  -> Task {sid}: {desc}  <- YOU ARE HERE")
            else:
                all_lines.append(f"  - Task {sid}: {desc}")
                sibling_descs.append(desc)

        sibling_context = (
            "All Subtasks (your position is marked with ->):\n"
            + "\n".join(all_lines)
            + f"\n\nOnly decompose Task {task_id} — do not repeat what other tasks already cover."
        )

        # Build explicit forbidden steps list from sibling tasks
        if sibling_descs:
            forbidden_lines = [
                "FORBIDDEN STEPS \u2014 these belong to OTHER subtasks, DO NOT generate any of these:"
            ]
            for i, desc in enumerate(sibling_descs, 1):
                forbidden_lines.append(f"  \u274c DO NOT generate: \"{desc}\"")
            forbidden_steps = "\n".join(forbidden_lines)
        else:
            forbidden_steps = ""

        # Generate L2 decomposition
        prompt = PROMPTS["level2_decompose"].format(
            parent_task=state.get("original_task", ""),
            current_task=task_desc,
            sibling_tasks=sibling_context,
            forbidden_steps=forbidden_steps,
            examples=rag_examples,
        )

        response = model_manager.generate(prompt, max_new_tokens=1000)
        logger.info(f"\U0001f4dd L2 output for {task_id}: {response[:200]}...")

        subtasks = _parse_decomposition_json(response, task_id)

        # Post-processing: deduplicate against sibling L1 tasks
        subtasks = _deduplicate_l2_steps(subtasks, all_level1_tasks, task_id)

        level2_subtasks[task_id] = subtasks
        logger.info(f"\u2705 Generated {len(subtasks)} L2 steps for Task {task_id} (after dedup)")

    state["level2_subtasks"] = level2_subtasks
    state["messages"].append(AIMessage(
        content=f"L2 decomposition complete: {len(level2_subtasks)} tasks decomposed"
    ))
    return state


# ==================== Finalize Results ====================
def finalize_results(state: AgentState) -> AgentState:
    """
    Integrate final decomposition results.
    """
    logger.info("=" * 80)
    logger.info("\u2705 Final Result Integration")
    logger.info("=" * 80)

    total_l2 = sum(len(tasks) for tasks in state.get("level2_subtasks", {}).values())

    final_result = {
        "original_task": state["original_task"],
        "level1_subtasks": state["level1_subtasks"],
        "level2_subtasks": state.get("level2_subtasks", {}),
        "decomposable_tasks": state.get("decomposable_tasks", []),
        "stats": {
            "total_level1_tasks": len(state["level1_subtasks"]),
            "total_level2_flagged": len(state.get("decomposable_tasks", [])),
            "total_level2_steps": total_l2,
            "rag_threshold": DECOMPOSITION_CONFIG["rag_relevance_threshold"],
        },
        "timestamp": datetime.now().isoformat(),
    }

    state["final_result"] = final_result
    logger.info("\U0001f389 Task decomposition completed!")
    logger.info(f"   L1 tasks: {final_result['stats']['total_level1_tasks']}")
    logger.info(f"   L2 flagged: {final_result['stats']['total_level2_flagged']}")
    logger.info(f"   L2 steps: {final_result['stats']['total_level2_steps']}")

    return state


# ==================== Build LangGraph ====================
def create_multi_agent_graph(model_manager: LocalModelManager):
    """
    Create linear multi-agent workflow graph.
    L1 Decompose → Granularity Evaluate → L2 Decompose → Finalize
    """
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("level1_decomposer", lambda state: level1_decompose_agent(state, model_manager))
    workflow.add_node("granularity_evaluator", lambda state: granularity_evaluator_agent(state, model_manager))
    workflow.add_node("level2_decomposer", lambda state: level2_decompose_agent(state, model_manager))
    workflow.add_node("finalize", finalize_results)

    # Linear flow: no conditional routing needed
    workflow.set_entry_point("level1_decomposer")
    workflow.add_edge("level1_decomposer", "granularity_evaluator")
    workflow.add_edge("granularity_evaluator", "level2_decomposer")
    workflow.add_edge("level2_decomposer", "finalize")
    workflow.add_edge("finalize", END)

    return workflow.compile()


# ==================== Main Function ====================
def run_multi_agent_decomposition(task: str) -> Dict:
    """
    Run multi-agent task decomposition system.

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
        "decomposable_tasks": [],
        "final_result": None,
    }

    # Execute graph
    final_state = app.invoke(initial_state)

    # Return result
    return final_state["final_result"]


# ==================== Test Entry ====================
if __name__ == "__main__":
    test_task = """Habitat suitability screening for a rare fynbos plant species on the Cape Peninsula.
The species grows under specific cell-level terrain and climate conditions: east-facing
slopes with aspect between 45 and 135 degrees, slope between 15 and 60 percent, and
annual rainfall greater than 1000 millimeters.

Cells satisfying all three conditions are extracted as a raster, then converted to
vector polygons representing contiguous suitable patches. These patches must meet
additional spatial constraints — at least 250 meters from any human settlement, and
a minimum area of 6000 square meters."""
    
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
