# -*- coding: utf-8 -*-
"""
基于 LangGraph Evaluator-Optimizer 模式的 GIS 工具智能选择系统
"""
import json
import logging
import gc
import re
import difflib
from typing import Dict, List, Optional, Literal
from datetime import datetime

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from peft import PeftModel
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict

from config import MODEL_CONFIG, TOOL_SELECTION_CONFIG, PROMPTS
from rag import get_tool_examples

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
    tool_description: str              # 工具描述（从 RAG 结果或工具列表获取）
    d_scores: Dict[str, float]         # {"d1": x, "d2": x, "d3": x}
    s_match: float                     # (d1+d2+d3)/3
    s_valid: int                       # 0 或 1
    passed: bool                       # (s_match>=0.8) AND (s_valid==1)
    feedback: str                      # 评估失败时的反馈指令
    iteration: int                     # 当前迭代次数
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


# ==================== QGIS 工具列表加载 ====================
def _load_qgis_tools() -> tuple:
    path = TOOL_SELECTION_CONFIG["qgis_tools_path"]
    with open(path, "r", encoding="utf-8") as f:
        tools = json.load(f)
    names = {t["displayName"] for t in tools}
    data = {
        t["displayName"]: {
            "shortDescription": t.get("shortDescription", ""),
            "group": t.get("group", ""),
        }
        for t in tools
    }
    return names, data


QGIS_TOOL_NAMES, QGIS_TOOL_DATA = _load_qgis_tools()
logger.info(f"✅ 加载 QGIS 工具列表，共 {len(QGIS_TOOL_NAMES)} 个工具")


# ==================== 模糊匹配候选工具 ====================
def _fuzzy_candidates(tool_name: str, n: int = 3) -> List[str]:
    return difflib.get_close_matches(tool_name, QGIS_TOOL_NAMES, n=n, cutoff=0.3)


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


def _parse_json_scores(generated_text: str) -> Dict[str, float]:
    """从模型输出中提取 D1/D2/D3 评分，解析失败返回全 0。"""
    for suffix in ["<|eot_id|>", "[/INST]", "```", "<|end|>", "<|endoftext|>"]:
        if suffix in generated_text:
            generated_text = generated_text.split(suffix)[0]

    if "{" in generated_text and "}" in generated_text:
        start = generated_text.find("{")
        end = generated_text.rfind("}") + 1
        json_str = generated_text[start:end]
        try:
            parsed = json.loads(json_str)
            d1 = float(parsed.get("D1", parsed.get("d1", 0.0)))
            d2 = float(parsed.get("D2", parsed.get("d2", 0.0)))
            d3 = float(parsed.get("D3", parsed.get("d3", 0.0)))
            # 归一化到 [0, 1]
            d1 = max(0.0, min(1.0, d1))
            d2 = max(0.0, min(1.0, d2))
            d3 = max(0.0, min(1.0, d3))
            return {"d1": d1, "d2": d2, "d3": d3}
        except Exception as e:
            logger.warning(f"⚠️ 评分 JSON 解析失败: {e}")

    return {"d1": 0.0, "d2": 0.0, "d3": 0.0}


# ==================== Feedback 生成 ====================
def _build_feedback(
    subtask: str,
    generated_tool: str,
    d_scores: Dict[str, float],
    s_valid: int,
) -> str:
    """
    根据失败原因生成针对性反馈指令。
    多条失败原因合并为一条 feedback。
    """
    parts = []

    if s_valid == 0:
        candidates = _fuzzy_candidates(generated_tool)
        if candidates:
            candidate_lines = "\n".join(
                f"  - \"{c}\" [{QGIS_TOOL_DATA[c]['group']}]: {QGIS_TOOL_DATA[c]['shortDescription']}"
                for c in candidates
            )
            parts.append(
                f"The tool name '{generated_tool}' does not exist in the QGIS tool list. "
                f"Please select from these similar valid tools:\n{candidate_lines}"
            )
        else:
            parts.append(
                f"The tool name '{generated_tool}' does not exist in the QGIS tool list. "
                "Please generate a valid QGIS tool name."
            )

    threshold = TOOL_SELECTION_CONFIG["s_match_threshold"]

    if d_scores.get("d1", 1.0) < threshold:
        parts.append(
            "D1 (function match) score is too low: the tool's function does not match "
            f"the subtask requirement. The task needs a tool that can perform the specific "
            "operation described. Please select a tool whose core function aligns with the task."
        )

    if d_scores.get("d2", 1.0) < threshold:
        subtask_lower = subtask.lower()
        if any(w in subtask_lower for w in ["raster", "dem", "tif", "grid", "elevation", "slope", "aspect"]):
            data_type = "raster"
        elif any(w in subtask_lower for w in ["vector", "polygon", "line", "point", "shapefile", "layer"]):
            data_type = "vector"
        else:
            data_type = "raster/vector"
        parts.append(
            f"D2 (data type) score is too low: the tool does not support the correct data type. "
            f"The current task involves {data_type} data. "
            "Please select a tool that handles this data type."
        )

    if d_scores.get("d3", 1.0) < threshold:
        subtask_lower = subtask.lower()
        if any(w in subtask_lower for w in ["slope", "aspect", "hillshade", "dem", "elevation", "terrain"]):
            scenario = "terrain analysis"
        elif any(w in subtask_lower for w in ["network", "route", "path", "road", "shortest"]):
            scenario = "network analysis"
        elif any(w in subtask_lower for w in ["buffer", "clip", "intersect", "union", "overlay"]):
            scenario = "spatial overlay/proximity analysis"
        elif any(w in subtask_lower for w in ["query", "select", "filter", "attribute"]):
            scenario = "spatial query"
        else:
            scenario = "GIS spatial analysis"
        parts.append(
            f"D3 (operation logic) score is too low: the tool is not appropriate for this scenario. "
            f"The current task belongs to {scenario}. "
            "Please select a tool specialized for this domain."
        )

    return " | ".join(parts) if parts else "The selected tool does not meet quality requirements. Please select a more appropriate QGIS tool."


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

    state["generated_tool"] = tool_name
    state["iteration"] = state.get("iteration", 0) + 1

    # 尝试从 RAG 结果中获取工具描述（用于评估）
    tool_description = ""
    examples_text = state["rag_examples"]
    lines = examples_text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("Tool:") and tool_name in line and i + 1 < len(lines):
            tool_description = lines[i + 1].replace("Description:", "").strip()
            break
    state["tool_description"] = tool_description

    return state


# ==================== Node 2: Evaluator ====================
def evaluator_node(state: ToolSelectionState, model_manager: LocalModelManager) -> ToolSelectionState:
    logger.info("=" * 70)
    logger.info("🔍 Evaluator")

    subtask = state["subtask"]
    tool = state["generated_tool"]
    tool_description = state.get("tool_description", "No description available.")

    # --- 阶段 1: 适配性评估（微调模型打分）---
    eval_prompt = PROMPTS["evaluate_match"].format(
        subtask=subtask,
        tool=tool,
        tool_description=tool_description,
    )
    raw_scores = model_manager.generate(eval_prompt, max_new_tokens=100)
    d_scores = _parse_json_scores(raw_scores)
    s_match = sum(d_scores.values()) / 3.0

    logger.info(f"📊 D1={d_scores['d1']:.2f} D2={d_scores['d2']:.2f} D3={d_scores['d3']:.2f} S_match={s_match:.2f}")

    # --- 阶段 2: 可用性验证（精确名称匹配）---
    s_valid = 1 if tool in QGIS_TOOL_NAMES else 0
    logger.info(f"{'✅' if s_valid else '❌'} S_valid={s_valid} (工具名: {tool})")

    threshold = TOOL_SELECTION_CONFIG["s_match_threshold"]
    passed = (s_match >= threshold) and (s_valid == 1)
    logger.info(f"{'✅ 评估通过' if passed else '❌ 评估未通过'}")

    feedback = "" if passed else _build_feedback(subtask, tool, d_scores, s_valid)

    state["d_scores"] = d_scores
    state["s_match"] = s_match
    state["s_valid"] = s_valid
    state["passed"] = passed
    state["feedback"] = feedback

    return state


# ==================== Node 3: Finalize ====================
def finalize_node(state: ToolSelectionState) -> ToolSelectionState:
    logger.info("=" * 70)
    logger.info(f"✅ Finalize — tool: {state['generated_tool']}  iterations: {state['iteration']}")
    state["final_tool"] = state["generated_tool"]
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
        "d_scores": {},
        "s_match": 0.0,
        "s_valid": 0,
        "passed": False,
        "feedback": "",
        "iteration": 0,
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
