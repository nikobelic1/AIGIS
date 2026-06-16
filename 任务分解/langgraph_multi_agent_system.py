# -*- coding: utf-8 -*-
import json
import logging
import gc
from typing import Dict, List, Optional, TypedDict, Annotated
from datetime import datetime
import operator

# LangGraph and LangChain imports
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool

# Local model imports
try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
    from peft import PeftModel
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

from config import (MODEL_CONFIG, DECOMPOSITION_CONFIG, PROMPTS,
                     FORMAT_L1, FORMAT_L2,
                     DecompositionOutput, GranularityItem)
from RAG import get_rag_examples_task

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
    
    def generate(self, prompt: str, max_new_tokens: int = 500, seed: int = 2026) -> str:
        """Generate response. Fixed seed ensures reproducibility with sampling."""
        try:
            gc.collect()
            torch.cuda.empty_cache()
            torch.manual_seed(seed)
            torch.cuda.manual_seed_all(seed)

            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=4096
            )

            actual_length = inputs['input_ids'].shape[1]
            logger.info(f"📊 Token length: {actual_length}")

            inputs = {k: v.to(self.model.device) for k, v in inputs.items()}

            with torch.cuda.device(self.model.device):
                with torch.no_grad():
                    outputs = self.model.generate(
                        **inputs,
                        max_new_tokens=max_new_tokens,
                        temperature=0.7,
                        do_sample=True,
                        top_p=0.9,
                        pad_token_id=self.tokenizer.eos_token_id,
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
        examples=rag_examples,
        format_instructions=FORMAT_L1,
    )

    response = model_manager.generate(prompt, max_new_tokens=2000)
    logger.info(f"📝 L1 output: {response[:300]}...")

    # Step 3: Parse with Pydantic (fallback to manual JSON extraction)
    level1_subtasks = _parse_with_pydantic(response, DecompositionOutput, "level1")
    state["level1_subtasks"] = level1_subtasks
    state["messages"].append(AIMessage(content=f"Agent 1: Generated {len(level1_subtasks)} level-1 subtasks"))
    logger.info(f"✅ L1 decomposition complete: {len(level1_subtasks)} subtasks")

    return state


def _clean_response(response: str) -> str:
    """Strip common markdown/code-block noise from model output."""
    import re
    cleaned = response.strip()
    # Remove common prefixes
    for prefix in ["**response:**", "**answer:**", "**solution", "response>",
                   "```json", "```", "'''", '"""', "Output:", "Response:",
                   "<|end|>", "[END]", "[end]", "[Output]", "[output]",
                   "[DecompositionOutput]", "[SubtaskItem]"]:
        if cleaned.lower().startswith(prefix.lower()):
            cleaned = cleaned[len(prefix):].strip()
    # Remove **Solution N:** pattern
    cleaned = re.sub(r'^\*\*Solution\s+\d+\*\*:?\s*', '', cleaned, flags=re.IGNORECASE).strip()
    # Remove trailing markers
    for suffix in ["```", "'''", '"""', "<|end|>", "[END]", "[end]"]:
        if cleaned.lower().endswith(suffix.lower()):
            cleaned = cleaned[:-len(suffix)].strip()
    # Fix double-brace escaping (model sometimes outputs {{ instead of {)
    cleaned = cleaned.replace('{{', '{').replace('}}', '}')
    return cleaned


def _extract_json(cleaned: str) -> str:
    """Extract the largest JSON array or object using bracket/brace counting.
    Scans the ENTIRE text to find all candidates, then returns the largest one.
    This handles models that generate multiple JSON blocks (hallucinations + real answer)."""
    candidates = []
    for start_char, end_char in [('[', ']'), ('{', '}')]:
        pos = 0
        while True:
            start = cleaned.find(start_char, pos)
            if start == -1:
                break
            count = 0
            for i in range(start, len(cleaned)):
                if cleaned[i] == start_char: count += 1
                elif cleaned[i] == end_char:
                    count -= 1
                    if count == 0:
                        candidates.append(cleaned[start:i + 1])
                        pos = i + 1  # Continue scanning after this match
                        break
            else:
                break  # No matching close found
    if not candidates:
        return ""
    candidates.sort(key=len, reverse=True)
    return candidates[0]


def _extract_all_json(cleaned: str) -> List[str]:
    """Extract ALL valid JSON arrays/objects from text. Used for merging fragmented model output."""
    candidates = []
    for start_char, end_char in [('[', ']'), ('{', '}')]:
        pos = 0
        while True:
            start = cleaned.find(start_char, pos)
            if start == -1:
                break
            count = 0
            for i in range(start, len(cleaned)):
                if cleaned[i] == start_char: count += 1
                elif cleaned[i] == end_char:
                    count -= 1
                    if count == 0:
                        candidates.append(cleaned[start:i + 1])
                        pos = i + 1
                        break
            else:
                break
    return candidates


def _parse_with_pydantic(response: str, model_class, context: str = "") -> List[Dict]:
    """Parse model output with Pydantic validation, with manual fallback."""
    cleaned = _clean_response(response)
    json_str = _extract_json(cleaned)
    if not json_str:
        logger.warning(f"⚠️ No JSON found in {context} response: {response[:200]}")
        return []

    # Detect format: array vs object
    json_str_stripped = json_str.strip()
    is_array = json_str_stripped.startswith('[')
    is_object = json_str_stripped.startswith('{')

    if is_object:
        try:
            if model_class == DecompositionOutput:
                result = DecompositionOutput.model_validate_json(json_str)
                items = [item.model_dump() for item in result.subtasks]
                logger.info(f"✅ Pydantic parsed {len(items)} items ({context})")
                return items
            else:
                item = GranularityItem.model_validate_json(json_str)
                logger.info(f"✅ Granularity parsed ({context})")
                return [item.model_dump()]
        except Exception:
            pass
        # Object fallback: look for subtasks key or treat as single item
        try:
            data = json.loads(json_str)
            if "subtasks" in data:
                return data["subtasks"]
            if "task_id" in data:
                return [data]
        except Exception:
            pass

    elif is_array:
        try:
            data = json.loads(json_str)
            if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                items = data
                # Collect all array candidates and merge with dedup
                all_candidates = _extract_all_json(cleaned)
                seen = set()
                merged = []
                for c in all_candidates:
                    try:
                        d = json.loads(c)
                        items_in_c = d if isinstance(d, list) else ([d] if isinstance(d, dict) else [])
                        for it in items_in_c:
                            key = it.get("description", str(it))[:60]
                            if key not in seen:
                                seen.add(key)
                                merged.append(it)
                    except Exception:
                        pass
                # Use merged result (with dedup) if it has more items, cap at 8
                if merged:
                    items = merged[:8]
                if len(items) < len(data) and len(merged) > len(items):
                    items = merged[:8]
                if len(all_candidates) > 1:
                    logger.info(f"✅ Merged {len(items)} unique items from {len(all_candidates)} candidates ({context})")
                logger.info(f"✅ Array parsed {len(items)} items ({context})")
                return items
        except Exception as e:
            logger.warning(f"⚠️ Array parsing failed for {context}: {e}")

    # Last resort: parse numbered text list (e.g. "1. Do something \n 2. Do something else")
    try:
        import re
        lines = cleaned.split('\n')
        items = []
        for line in lines:
            line = line.strip()
            # Remove trailing tool annotations like " → Raster Calculator"
            line = re.sub(r'\s*[→\-]\s*\w[\w\s]*$', '', line).strip()
            match = re.match(r'^\s*(\d+)[\.\)]\s*(.+)$', line)
            if match:
                items.append({"id": int(match.group(1)), "description": match.group(2).strip()})
        if items:
            # Cap at 8 items to prevent hallucination cascade
            items = items[:8]
            logger.info(f"✅ Text list fallback parsed {len(items)} items ({context})")
            return items
    except Exception:
        pass

    logger.warning(f"🔍 Raw response ({context}): {response[:500]}")
    return []


# ==================== Agent 2: Granularity Evaluation (RAG-based) ====================
def _parse_rag_relevance(rag_text: str) -> float:
    """Extract relevance score from RAG retrieval result text."""
    import re
    match = re.search(r'Relevance:\s*([\d.]+)', rag_text)
    return float(match.group(1)) if match else 0.0


def granularity_evaluator_agent(state: AgentState, model_manager: LocalModelManager) -> AgentState:
    """
    RAG-based granularity evaluation. Evaluates each L1 subtask individually:
    RAG retrieval \u2192 if relevance < threshold, skip. Otherwise call model to judge.
    """
    logger.info("=" * 80)
    logger.info("\U0001f50d Granularity Evaluation Agent (RAG + model, per-task)")
    logger.info("=" * 80)

    level1_subtasks = state["level1_subtasks"]
    main_task = state.get("original_task", "")
    threshold = DECOMPOSITION_CONFIG["rag_relevance_threshold"]
    decomposable_tasks = []

    for task in level1_subtasks:
        task_id = str(task.get("id") or task.get("task_id", ""))
        task_desc = task.get("description", "")

        # Step 1: RAG retrieval
        logger.info(f"\U0001f4da RAG for Task {task_id}: {task_desc[:60]}...")
        rag_text = rag_retrieve_task_examples.invoke({"question": task_desc})
        relevance = _parse_rag_relevance(rag_text)
        logger.info(f"  Relevance: {relevance:.4f}")

        # Step 2: Hard rule \u2014 below threshold, skip without calling model
        if relevance < threshold:
            logger.info(f"  \u274c Task {task_id}: RAG {relevance:.2f} < {threshold} \u2192 no decomposition")
            continue

        # Step 3: Build sibling context and prompt
        sibling_lines = []
        for t in level1_subtasks:
            sid = str(t.get("id") or t.get("task_id", ""))
            if sid != task_id:
                sibling_lines.append(f"  - Task {sid}: {t.get('description', '')}")
        sibling_info = "\n".join(sibling_lines) if sibling_lines else "(none)"

        prompt = PROMPTS["granularity_evaluate"].format(
            main_task=main_task,
            subtask_desc=task_desc,
            sibling_tasks=sibling_info,
            rag_context=f"RAG example (relevance={relevance:.2f}):\n{rag_text}\n",
        )
        response = model_manager.generate(prompt, max_new_tokens=300)
        if len(response.strip()) < 15:
            response = model_manager.generate(prompt, max_new_tokens=300, seed=2027)
        logger.info(f"\U0001f4dd Task {task_id} granularity: {response[:200]}")

        # Step 4: Parse answer \u2014 explicit YES/NO first, then infer from step listing
        import re
        answer = _clean_response(response).strip().upper()
        has_yes = "YES" in answer
        has_no = "NO" in answer
        step_count = len(re.findall(r'^\s*\d+[\.\)]', response, re.MULTILINE))

        if has_yes or (step_count > 1 and not has_no):
            decomposable_tasks.append({
                "task_id": task_id, "description": task_desc,
                "reason": f"Model indicates decomposition needed (RAG={relevance:.2f})",
                "rag_relevance": relevance, "rag_based": True,
            })
            logger.info(f"  \u2705 Task {task_id} needs L2 (RAG={relevance:.2f})")
        elif has_no and step_count <= 1:
            logger.info(f"  \u274c Task {task_id}: model says single action (RAG={relevance:.2f})")
        elif relevance >= 0.80:
            decomposable_tasks.append({
                "task_id": task_id, "description": task_desc,
                "reason": f"Fallback: ambiguous but RAG={relevance:.2f}\u22650.8",
                "rag_relevance": relevance, "rag_based": True,
            })
            logger.info(f"  \u26a0\ufe0f Task {task_id}: ambiguous answer, RAG={relevance:.2f}\u22650.8 \u2192 fallback to decompose")
        else:
            logger.info(f"  \u274c Task {task_id}: ambiguous answer, RAG={relevance:.2f}<0.8 \u2192 skipping")

    state["decomposable_tasks"] = decomposable_tasks
    state["messages"].append(AIMessage(
        content=f"Granularity: {len(decomposable_tasks)}/{len(level1_subtasks)} tasks need L2"
    ))
    logger.info(f"\u27a1\ufe0f {len(decomposable_tasks)} tasks flagged: {[t['task_id'] for t in decomposable_tasks]}")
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

        # Build sibling context: tell model what other L1 tasks cover
        sibling_lines = []
        for t in all_level1_tasks:
            sid = str(t.get("id") or t.get("task_id", ""))
            if sid != task_id:
                sibling_lines.append(f"  - Task {sid}: {t.get('description', '')}")

        if sibling_lines:
            sibling_context = (
                "Other Subtasks (DO NOT repeat what they already cover):\n"
                + "\n".join(sibling_lines)
                + f"\n\nYour CURRENT task is Task {task_id}."
                + " Only decompose THIS task — do not duplicate steps from other tasks."
            )
        else:
            sibling_context = ""

        # Generate L2 decomposition
        prompt = PROMPTS["level2_decompose"].format(
            parent_task=state.get("original_task", ""),
            current_task=task_desc,
            sibling_tasks=sibling_context,
            examples=rag_examples,
            format_instructions=FORMAT_L2,
        )

        response = model_manager.generate(prompt, max_new_tokens=1000)
        # Retry once if output is empty or just noise
        cleaned_check = _clean_response(response)
        if len(cleaned_check.strip()) < 10 or "[output]" in cleaned_check.lower():
            logger.info(f"  ⚠️ L2 Task {task_id}: bad output ({len(response)} chars), retrying with different seed...")
            response = model_manager.generate(prompt, max_new_tokens=1000, seed=2027)
        logger.info(f"\U0001f4dd L2 output for {task_id}: {response[:200]}...")

        subtasks = _parse_with_pydantic(response, DecompositionOutput, f"L2-{task_id}")
        level2_subtasks[task_id] = subtasks
        logger.info(f"\u2705 Generated {len(subtasks)} L2 steps for Task {task_id}")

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
    test_task = """In the Cape Peninsula region of South Africa, suitable habitat patches are being screened for a rare fynbos plant. This species is constrained by three types of environmental factors: topography, climate, and spatial conditions. Topographically, it requires east-facing slopes (aspect 45°–135°) with a gradient of 15%–60%; climatically, it requires annual rainfall greater than 1000 mm; spatially, patches must be located within rural areas and at least 250 m away from the edge of a village, with each continuous suitable patch covering an area of no less than 6000 m²."""
    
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
