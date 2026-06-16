# -*- coding: utf-8 -*-
"""
基于 LangGraph Evaluator-Optimizer 模式的 GIS 工具智能选择系统
"""
import json
import logging
import gc
import re
from typing import Dict, List, Optional, Literal
from datetime import datetime

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from peft import PeftModel
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict

from config import MODEL_CONFIG, TOOL_SELECTION_CONFIG, PROMPTS
from rag import get_tool_examples, get_tool_examples_by_name

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("tool_selection.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


# ==================== State ====================
class ToolSelectionState(TypedDict):
    subtask: str                       # 输入子任务
    rag_examples: str                  # RAG 检索到的参考示例
    generated_tool: str                # 当前生成的工具名
    tool_description: str              # 当前工具的描述（用于适配性评估）
    s_valid: int                       # 0 或 1，工具名是否在 RAG 知识库中存在
    s_match: float                     # 适配性评分 (0~1)
    passed: bool                       # s_valid==1 AND s_match>=threshold
    feedback: str                      # 评估失败时的反馈指令
    iteration: int                     # 当前迭代次数
    best_tool: Optional[str]           # 迭代过程中评分最高的工具名
    best_score: float                  # 迭代过程中的最高适配性评分
    final_tool: Optional[str]          # 最终输出工具名


# ==================== LocalModelManager ====================
class LocalModelManager:
    def __init__(self):
        self.tokenizer = None
        self.model = None
        self._init_model()

    def _init_model(self):
        logger.info("📦 加载本地微调模型...")
        model_path = MODEL_CONFIG["model_path"]
        lora_path = MODEL_CONFIG["lora_path"]
        device = MODEL_CONFIG["device"]
        dtype = getattr(torch, MODEL_CONFIG["torch_dtype"])

        # 统一 device 为 "cuda:N" 字符串格式
        device_str = f"cuda:{device}" if isinstance(device, int) else str(device)
        device_idx = int(device_str.split(":")[-1])

        torch.cuda.set_device(device_idx)
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_path, padding_side="left", trust_remote_code=True
        )
        base_model = AutoModelForCausalLM.from_pretrained(
            model_path,
            device_map={"": device_str},
            torch_dtype=dtype,
            trust_remote_code=True,
            low_cpu_mem_usage=True,
        )
        set_seed(2024)
        # 必须显式传 torch_device，否则 PEFT 内部 infer_device() 返回 "cuda"
        # 在 safetensors Rust 层会被解析为 cuda:0 而非当前设备
        self.model = PeftModel.from_pretrained(
            base_model, lora_path, torch_device=device_str
        )
        self.model.eval()
        logger.info("✅ 模型加载完成")

    def generate(self, prompt: str, max_new_tokens: int = 200) -> str:
        gc.collect()
        torch.cuda.empty_cache()
        inputs = self.tokenizer(
            prompt, return_tensors="pt", truncation=True, max_length=8192
        )
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
        with torch.cuda.device(self.model.device):
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=0.2,
                    do_sample=True,
                    top_p=0.85,
                    repetition_penalty=1.1,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                )
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        generated = response[len(prompt):].strip()
        del inputs, outputs
        torch.cuda.empty_cache()
        torch.cuda.synchronize()
        gc.collect()
        return generated


# ==================== 工具列表加载 ====================
def _load_rag_tools() -> tuple:
    """从 RAG 知识库加载工具名和描述，去重后作为验证源和 feedback 描述来源。"""
    path = "/home/wzy/大论文实验补齐/RAG/toolRAG/data/toolCorpus_with_content.json"
    with open(path, "r", encoding="utf-8") as f:
        corpus = json.load(f)

    names = set()
    names_lower = {}
    data = {}
    for item in corpus:
        name = item["Tool"]
        desc = item.get("Tool_description", "")
        if name not in names:
            names.add(name)
            names_lower[name.lower()] = name
            data[name] = {"shortDescription": desc}
    return names, names_lower, data


RAG_TOOL_NAMES, RAG_TOOL_NAMES_LOWER, RAG_TOOL_DATA = _load_rag_tools()
logger.info(f"✅ 加载 RAG 知识库工具列表，共 {len(RAG_TOOL_NAMES)} 个唯一工具名")


# ==================== JSON 解析工具函数 ====================
def _parse_json_tool(generated_text: str) -> str:
    """从模型输出中提取工具名，健壮解析。"""
    for suffix in ["<|eot_id|>", "[/INST]", "'''", "```", "<|end|>", "<|endoftext|>"]:
        if suffix in generated_text:
            generated_text = generated_text.split(suffix)[0]
    generated_text = generated_text.strip()

    # 只保留第一个完整 JSON 对象
    if generated_text.count("{") > 1:
        first = generated_text.find("{")
        depth = 0
        for i, ch in enumerate(generated_text[first:], first):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    generated_text = generated_text[first : i + 1]
                    break

    # 移除前缀噪声
    for pattern in [
        r"^Example\s*\d*\s*:\s*",
        r"^Here\s+is\s+.*?:\s*",
        r"^Response\s*:\s*",
        r"^Output\s*:\s*",
    ]:
        generated_text = re.sub(pattern, "", generated_text, flags=re.IGNORECASE)

    if "{" in generated_text and "}" in generated_text:
        start = generated_text.find("{")
        depth = 0
        end = start
        for i, ch in enumerate(generated_text[start:], start):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        json_str = generated_text[start:end]
        for attempt in [
            lambda s: json.loads(s),
            lambda s: json.loads(s.replace("'", '"')),
            lambda s: json.loads(re.sub(r"(\{|,)\s*([a-zA-Z_]\w*)\s*:", r'\1"\2":', s)),
        ]:
            try:
                parsed = attempt(json_str)
                tool_name = (
                    parsed.get("Tool")
                    or parsed.get("tool")
                    or parsed.get("ToolName")
                    or parsed.get("Selected_Tool")
                )
                if tool_name:
                    return str(tool_name).strip().strip('"').strip("'")
            except Exception:
                continue

    logger.warning(f"⚠️ JSON 解析失败，返回原始文本: {generated_text[:100]}")
    return generated_text


def _parse_json_score(generated_text: str) -> float:
    """从模型输出中提取适配性评分。"""
    for suffix in ["<|eot_id|>", "[/INST]", "```", "<|end|>", "<|endoftext|>"]:
        if suffix in generated_text:
            generated_text = generated_text.split(suffix)[0]
    if "{" in generated_text and "}" in generated_text:
        start = generated_text.find("{")
        end = generated_text.rfind("}") + 1
        try:
            parsed = json.loads(generated_text[start:end])
            score = float(parsed.get("D1", parsed.get("d1", 0.0)))
            return max(0.0, min(1.0, score))
        except Exception:
            pass
    return 0.0


# ==================== Feedback 生成 ====================
def _detect_data_type_mismatch(subtask: str, tool: str) -> str:
    """检测工具与 subtask 的数据类型（栅格/矢量）是否不匹配。"""
    tool_lower = tool.lower()
    subtask_lower = subtask.lower()

    # 纯矢量工具（绝不能处理栅格）
    vector_only_tools = {
        "dissolve", "buffer", "union", "intersection", "clip",
        "fix geometries", "select by expression", "extract by expression",
        "field calculator", "reverse line direction", "split lines",
        "concave hull", "boundary", "export to spreadsheet",
        "join attributes by nearest",
    }
    # 纯栅格工具
    raster_only_tools = {
        "raster calculator", "slope", "aspect", "hillshade",
        "proximity (raster distance)", "fill nodata",
        "rasterize", "polygonize", "align rasters",
        "clip raster by mask layer", "dtm filter",
    }

    mentions_raster = "raster" in subtask_lower
    is_raster_tool = tool_lower in raster_only_tools
    is_vector_tool = tool_lower in vector_only_tools

    if mentions_raster and is_vector_tool:
        return (
            f"FATAL DATA TYPE MISMATCH: Subtask mentions 'raster' but you selected '{tool}', "
            f"which is a vector-only tool that CANNOT process raster data. "
            f"You MUST select a raster tool (e.g. Raster calculator, Proximity, Fill NoData) instead."
        )
    if not mentions_raster and is_raster_tool and ("vector" in subtask_lower or "polygon" in subtask_lower):
        return (
            f"DATA TYPE MISMATCH: Subtask mentions vector/polygon data but you selected '{tool}', "
            f"which is a raster-only tool. Select a vector tool instead."
        )
    return ""


def _build_feedback(
    subtask: str,
    generated_tool: str,
    s_valid: int,
    s_match: float,
    rag_examples: str = "",
) -> str:
    """根据失败原因生成反馈：名称不存在 → 候选列表，适配性低 → 功能缺口分析。"""
    threshold = TOOL_SELECTION_CONFIG["s_match_threshold"]

    # --- 名称不存在：提供 RAG 候选 ---
    if s_valid == 0:
        candidates = []
        seen = {generated_tool.lower()}
        if rag_examples:
            import re
            rag_tools = re.findall(r'^Tool:\s*(.+?)\s*(?:\(Relevance|$)', rag_examples, re.MULTILINE)
            for t in rag_tools:
                t_lower = t.strip().lower()
                if t_lower in RAG_TOOL_NAMES_LOWER and t_lower not in seen:
                    candidates.append(RAG_TOOL_NAMES_LOWER[t_lower])
                    seen.add(t_lower)

        if candidates:
            candidate_lines = "\n".join(
                f"  - \"{c}\": {RAG_TOOL_DATA[c]['shortDescription']}"
                for c in candidates
            )
            return (
                f"The tool name '{generated_tool}' does not exist in the RAG knowledge base. "
                f"Please select from these valid tools:\n{candidate_lines}"
            )
        else:
            return (
                f"The tool name '{generated_tool}' does not exist in the RAG knowledge base. "
                "Please generate a valid tool name."
            )

    # --- 名称存在但适配性低：功能缺口分析 ---
    if s_match < threshold:
        # 检查数据类型不匹配
        type_mismatch_feedback = _detect_data_type_mismatch(subtask, generated_tool)
        if type_mismatch_feedback:
            return type_mismatch_feedback

        return (
            f"The selected tool '{generated_tool}' has low functional match (score: {s_match:.2f}).\n"
            f"Task requirement: {subtask}\n"
            f"Please select a different tool that better fulfills this requirement."
        )

    return "The selected tool does not meet quality requirements. Please select a more appropriate tool."


# ==================== Node 1: Tool Generator ====================
def tool_generator_node(state: ToolSelectionState, model_manager: LocalModelManager) -> ToolSelectionState:
    logger.info("=" * 70)
    logger.info(f"🤖 Tool Generator (iteration {state['iteration'] + 1})")

    subtask = state["subtask"]

    # RAG 检索（首次）或复用（已有 examples）
    if not state.get("rag_examples"):
        state["rag_examples"] = get_tool_examples(subtask)

    examples = state["rag_examples"]
    feedback = state.get("feedback", "")

    if feedback:
        prompt = PROMPTS["tool_regenerate"].format(
            subtask=subtask, examples=examples, feedback=feedback
        )
        logger.info("🔄 使用 feedback 重新生成工具")
    else:
        prompt = PROMPTS["tool_generate"].format(subtask=subtask, examples=examples)
        logger.info("🔄 首次生成工具")

    raw = model_manager.generate(prompt, max_new_tokens=200)
    # prompt 以 `{` 结尾，补回来
    if not raw.startswith("{"):
        raw = "{" + raw

    tool_name = _parse_json_tool(raw)
    logger.info(f"📝 生成工具: {tool_name}")

    # 获取工具描述（用于适配性评估）
    tool_lower = tool_name.lower()
    if tool_lower in RAG_TOOL_NAMES_LOWER:
        standard_name = RAG_TOOL_NAMES_LOWER[tool_lower]
        tool_description = RAG_TOOL_DATA.get(standard_name, {}).get("shortDescription", "")
    else:
        tool_description = "No description available."

    state["generated_tool"] = tool_name
    state["tool_description"] = tool_description
    state["iteration"] = state.get("iteration", 0) + 1

    return state


# ==================== Node 2: Evaluator ====================
def evaluator_node(state: ToolSelectionState, model_manager: LocalModelManager) -> ToolSelectionState:
    logger.info("=" * 70)
    logger.info("🔍 Evaluator")

    subtask = state["subtask"]
    tool = state["generated_tool"]
    threshold = TOOL_SELECTION_CONFIG["s_match_threshold"]
    rag_examples = state.get("rag_examples", "")

    # --- 阶段 1: 名称验证 ---
    s_valid = 1 if tool.lower() in RAG_TOOL_NAMES_LOWER else 0
    logger.info(f"{'✅' if s_valid else '❌'} S_valid={s_valid} (工具名: {tool})")

    s_match = 0.0

    if s_valid == 0:
        # 名称不存在：用工具名做 RAG 检索补充候选
        extra = get_tool_examples_by_name(tool)
        if extra:
            merged = rag_examples
            if merged:
                merged = merged + "\n\n" + extra
            else:
                merged = extra
            state["rag_examples"] = merged
            rag_examples = merged
            logger.info(f"🔍 基于工具名 RAG 检索，补充候选")
        passed = False

    else:
        # 名称存在：评估适配性
        tool_description = state.get("tool_description", "No description available.")
        eval_prompt = PROMPTS["evaluate_match"].format(
            subtask=subtask, tool=tool, tool_description=tool_description,
        )
        raw_scores = model_manager.generate(eval_prompt, max_new_tokens=100)
        s_match = _parse_json_score(raw_scores)
        logger.info(f"📊 S_match={s_match:.2f}")

        passed = (s_match >= threshold)

    logger.info(f"{'✅ 评估通过' if passed else '❌ 评估未通过'}")

    feedback = "" if passed else _build_feedback(
        subtask=subtask, generated_tool=tool,
        s_valid=s_valid, s_match=s_match, rag_examples=rag_examples,
    )

    state["s_valid"] = s_valid
    state["s_match"] = s_match
    state["passed"] = passed
    state["feedback"] = feedback

    # 跟踪评分最高的工具
    best_score = state.get("best_score", 0.0)
    if s_valid == 1 and s_match > best_score:
        state["best_tool"] = tool
        state["best_score"] = s_match

    return state


# ==================== Node 3: Finalize ====================
def finalize_node(state: ToolSelectionState) -> ToolSelectionState:
    best_tool = state.get("best_tool") or state["generated_tool"]
    best_score = state.get("best_score", 0.0)
    logger.info("=" * 70)
    logger.info(f"✅ Finalize — best tool: {best_tool} (score: {best_score:.2f})  iterations: {state['iteration']}")
    state["final_tool"] = best_tool
    return state


# ==================== 条件路由 ====================
def should_continue(state: ToolSelectionState) -> Literal["tool_generator", "finalize"]:
    max_iter = TOOL_SELECTION_CONFIG["max_iterations"]
    if state["passed"] or state["iteration"] >= max_iter:
        return "finalize"
    return "tool_generator"


# ==================== 图构建 ====================
def create_tool_selection_graph(model_manager: LocalModelManager):
    workflow = StateGraph(ToolSelectionState)

    workflow.add_node(
        "tool_generator",
        lambda state: tool_generator_node(state, model_manager),
    )
    workflow.add_node(
        "evaluator",
        lambda state: evaluator_node(state, model_manager),
    )
    workflow.add_node("finalize", finalize_node)

    workflow.set_entry_point("tool_generator")
    workflow.add_edge("tool_generator", "evaluator")
    workflow.add_conditional_edges(
        "evaluator",
        should_continue,
        {"tool_generator": "tool_generator", "finalize": "finalize"},
    )
    workflow.add_edge("finalize", END)

    return workflow.compile()


# ==================== 单条运行 ====================
def run_single(subtask: str, model_manager: LocalModelManager) -> Dict:
    """对单条 subtask 运行完整 Evaluator-Optimizer 流程。"""
    app = create_tool_selection_graph(model_manager)

    initial_state: ToolSelectionState = {
        "subtask": subtask,
        "rag_examples": "",
        "generated_tool": "",
        "tool_description": "",
        "s_valid": 0,
        "s_match": 0.0,
        "passed": False,
        "feedback": "",
        "iteration": 0,
        "best_tool": None,
        "best_score": 0.0,
        "final_tool": None,
    }

    final_state = app.invoke(initial_state)
    return {
        "subtask": subtask,
        "final_tool": final_state["final_tool"],
        "iterations": final_state["iteration"],
        "passed": final_state["passed"],
        "s_match": final_state["s_match"],
        "s_valid": final_state["s_valid"],
    }


# ==================== 批量评测 ====================
def run_batch_evaluation(
    test_file: str,
    output_file: str,
    model_manager: Optional[LocalModelManager] = None,
) -> List[Dict]:
    """
    批量评测入口。
    读取 test_file（JSON 列表，每条含 'Subtask' 字段），
    对每条运行完整 pipeline，结果写入 output_file。
    """
    if model_manager is None:
        model_manager = LocalModelManager()

    logger.info(f"📝 加载测试数据: {test_file}")
    with open(test_file, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    total = len(test_cases)
    logger.info(f"🎯 开始批量评测，共 {total} 条")

    results = []
    for i, case in enumerate(test_cases):
        subtask = case["Subtask"]
        logger.info(f"\n{'='*60}")
        logger.info(f"[{i+1}/{total}] {subtask[:70]}...")

        try:
            result = run_single(subtask, model_manager)
            results.append(result)
            logger.info(f"✅ final_tool={result['final_tool']}  iterations={result['iterations']}  passed={result['passed']}")
        except Exception as e:
            logger.error(f"❌ 错误: {e}")
            results.append({
                "subtask": subtask,
                "final_tool": f"Error: {e}",
                "iterations": 0,
                "passed": False,
                "s_match": 0.0,
                "s_valid": 0,
            })
            torch.cuda.empty_cache()
            gc.collect()

        if (i + 1) % 5 == 0:
            gc.collect()
            torch.cuda.empty_cache()

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    passed_count = sum(1 for r in results if r.get("passed"))
    logger.info(f"\n{'='*60}")
    logger.info(f"🎉 批量评测完成，结果保存到 {output_file}")
    logger.info(f"📊 通过率: {passed_count}/{total} ({100*passed_count/total:.1f}%)")

    return results


# ==================== 入口 ====================
if __name__ == "__main__":
    import sys

    # 用法1: python3 tool_selection_system.py
    #         → 交互模式，输入单条 subtask
    # 用法2: python3 tool_selection_system.py "subtask text"
    #         → 单条模式，直接输出结果
    # 用法3: python3 tool_selection_system.py test.json output.json
    #         → 批量模式，读文件跑所有 subtask

    model_manager = LocalModelManager()

    if len(sys.argv) == 1:
        # 交互模式
        print("GIS Tool Selection System (Evaluator-Optimizer)")
        print("输入 subtask 后回车，输入 'quit' 退出\n")
        while True:
            subtask = input("Enter subtask: ").strip()
            if subtask.lower() in ("quit", "exit", "q"):
                break
            if not subtask:
                continue
            result = run_single(subtask, model_manager)
            print(f"\n✅ Final Tool : {result['final_tool']}")
            print(f"   Iterations : {result['iterations']}")
            print(f"   Passed     : {result['passed']}")
            print(f"   S_match    : {result['s_match']:.2f}  S_valid: {result['s_valid']}\n")

    elif len(sys.argv) == 2 and not sys.argv[1].endswith(".json"):
        # 单条模式：python3 tool_selection_system.py "subtask text"
        subtask = sys.argv[1]
        result = run_single(subtask, model_manager)
        print(f"\n✅ Final Tool : {result['final_tool']}")
        print(f"   Iterations : {result['iterations']}")
        print(f"   Passed     : {result['passed']}")
        print(f"   S_match    : {result['s_match']:.2f}  S_valid: {result['s_valid']}")

    else:
        # 批量模式：python3 tool_selection_system.py test.json [output.json]
        test_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        run_batch_evaluation(test_file, output_file, model_manager)
