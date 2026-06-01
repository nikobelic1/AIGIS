# Tool Selection Evaluator-Optimizer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 `工具选择/` 目录下实现基于 LangGraph Evaluator-Optimizer 模式的 GIS 工具智能选择系统，通过"生成→评估→反馈→重新生成"迭代机制解决微调模型的工具幻觉问题。

**Architecture:** `config.py` 管理所有配置与 Prompt；`rag.py` 封装 Milvus 混合搜索 + BGE rerank；`tool_selection_system.py` 包含 LangGraph 图定义、三个节点（tool_generator / evaluator / finalize）、条件路由函数 `should_continue`，以及批量评测入口。单条 subtask 经过最多 3 次迭代循环后输出 final_tool。

**Tech Stack:** Python 3.11, LangGraph, PyTorch, transformers + PEFT (Llama-3.1-8B + LoRA), pymilvus, openai SDK (embeddings), sentence-transformers (BGE reranker), langgraph

---

## File Map

| 文件 | 职责 |
|------|------|
| `工具选择/config.py` | 模型路径、RAG 参数、阈值常量、所有 Prompt 模板 |
| `工具选择/rag.py` | `get_tool_examples(subtask) -> str`：混合搜索 + BGE rerank，返回 top-3 示例字符串 |
| `工具选择/tool_selection_system.py` | State 定义、LocalModelManager、三节点、路由函数、图构建、`run_single`、`run_batch_evaluation` |

---

## Task 1: config.py

**Files:**
- Create: `工具选择/config.py`

- [ ] **Step 1: 创建 config.py，写入模型配置、RAG 配置、工具选择配置和 Prompt 模板**

```python
# -*- coding: utf-8 -*-

# ==================== 模型配置 ====================
MODEL_CONFIG = {
    "model_path": "/mnt/data/Model/Meta-Llama-3.1-8B-Instruct",
    "lora_path": "/mnt/data/Model/Finetuning/llama-3-checkpoint-1600",
    "device": 2,
    "torch_dtype": "bfloat16",
}

# ==================== RAG 配置 ====================
RAG_CONFIG = {
    "openai_base_url": "https://yunwu.ai/v1",
    "openai_api_key": "sk-wRkSoTxmFWoovIFyZHPxQOoqI1cYBTnVr6nUwHHRKXCWm4ZZ",
    "embedding_model": "text-embedding-3-small",
    "milvus_uri": "http://localhost:19530",
    "milvus_db_name": "toolRAG",
    "milvus_collection": "toolRAG_collection",
    "reranker_model": "BAAI/bge-reranker-v2-m3",
    "reranker_device": "cuda:3",
    "recall_limit": 10,
    "top_k": 3,
}

# ==================== 工具选择配置 ====================
TOOL_SELECTION_CONFIG = {
    "s_match_threshold": 0.8,    # 适配性阈值
    "max_iterations": 3,          # 最大迭代次数
    "qgis_tools_path": "../model/parameter/data/qgis_tools_simplified.json",
}

# ==================== Prompt 模板 ====================
PROMPTS = {
    # 工具生成（首次，无 feedback）
    "tool_generate": """Task: Select the most appropriate GIS tool for the following subtask.

Input Subtask: {subtask}

Reference tool mappings (sorted by relevance):
{examples}

Instructions:
1. Analyze the core requirement of the input subtask (e.g., data type, operation type, output format)
2. Consider which tool's functionality best matches these requirements
3. The reference tools are suggestions - if none fit well, you can select a more suitable GIS tool based on your knowledge
4. Select the most suitable tool based on your analysis
5. Do not provide explanations - output only the JSON format

Output format: {{"Tool": "Complete Tool Name"}}

Output:
{{""",

    # 工具重新生成（携带 feedback）
    "tool_regenerate": """Task: Select the most appropriate GIS tool for the following subtask.

Input Subtask: {subtask}

Reference tool mappings (sorted by relevance):
{examples}

Previous selection was incorrect. Correction feedback:
{feedback}

Instructions:
1. Carefully read the feedback above and address the specific issues mentioned
2. Select a different, more appropriate GIS tool
3. Do not provide explanations - output only the JSON format

Output format: {{"Tool": "Complete Tool Name"}}

Output:
{{""",

    # 适配性评估（微调模型打 D1/D2/D3 三维分）
    "evaluate_match": """You are a GIS tool selection quality evaluator.

Subtask: {subtask}
Selected Tool: {tool}
Tool Description: {tool_description}

Score each dimension from 0.0 to 1.0:
- D1 (function_match): Does the tool's function match what the subtask requires?
- D2 (data_type): Does the tool handle the correct data type (raster/vector) for this subtask?
- D3 (operation_logic): Is the tool appropriate for the GIS analysis scenario described?

Output ONLY valid JSON:
{{"D1": <score>, "D2": <score>, "D3": <score>}}

JSON:""",
}
```

- [ ] **Step 2: 验证文件语法**

```bash
cd /home/wzy/大论文实验补齐/工具选择 && python3 -c "import config; print('OK')"
```

Expected: `OK`

- [ ] **Step 3: Commit**

```bash
cd /home/wzy/大论文实验补齐 && git add 工具选择/config.py && git commit -m "feat: add tool selection config"
```

---

## Task 2: rag.py

**Files:**
- Create: `工具选择/rag.py`

- [ ] **Step 1: 创建 rag.py，封装混合搜索 + BGE rerank 逻辑**

```python
# -*- coding: utf-8 -*-
import logging
from openai import OpenAI
from pymilvus import MilvusClient, AnnSearchRequest, Function, FunctionType
from sentence_transformers import CrossEncoder
from config import RAG_CONFIG

logger = logging.getLogger(__name__)

# 全局客户端（模块级初始化一次）
_openai_client = None
_milvus_client = None
_bge_reranker = None


def _get_clients():
    global _openai_client, _milvus_client, _bge_reranker
    if _openai_client is None:
        _openai_client = OpenAI(
            base_url=RAG_CONFIG["openai_base_url"],
            api_key=RAG_CONFIG["openai_api_key"],
        )
    if _milvus_client is None:
        _milvus_client = MilvusClient(
            uri=RAG_CONFIG["milvus_uri"],
            db_name=RAG_CONFIG["milvus_db_name"],
        )
    if _bge_reranker is None:
        _bge_reranker = CrossEncoder(
            RAG_CONFIG["reranker_model"],
            max_length=512,
            device=RAG_CONFIG["reranker_device"],
        )
    return _openai_client, _milvus_client, _bge_reranker


def _emb_text(text: str, openai_client: OpenAI) -> list:
    return (
        openai_client.embeddings.create(
            input=text, model=RAG_CONFIG["embedding_model"]
        )
        .data[0]
        .embedding
    )


def get_tool_examples(subtask: str) -> str:
    """
    混合搜索 + BGE rerank，返回 top-3 工具示例字符串。
    失败时返回兜底字符串，不抛出异常。
    """
    try:
        openai_client, milvus_client, bge_reranker = _get_clients()
        recall_limit = RAG_CONFIG["recall_limit"]
        top_k = RAG_CONFIG["top_k"]

        search_param_1 = {
            "data": [_emb_text(subtask, openai_client)],
            "anns_field": "Content_dense",
            "param": {"nprobe": 10, "metric_type": "COSINE"},
            "limit": recall_limit,
        }
        search_param_2 = {
            "data": [subtask],
            "anns_field": "Tool_sparse",
            "param": {"drop_ratio_search": 0.2},
            "limit": recall_limit,
        }
        search_param_3 = {
            "data": [subtask],
            "anns_field": "Subtask_sparse",
            "param": {"drop_ratio_search": 0.2},
            "limit": recall_limit,
        }

        rrf_ranker = Function(
            name="rrf",
            input_field_names=[],
            function_type=FunctionType.RERANK,
            params={"reranker": "rrf", "k": 100},
        )

        res = milvus_client.hybrid_search(
            collection_name=RAG_CONFIG["milvus_collection"],
            reqs=[
                AnnSearchRequest(**search_param_1),
                AnnSearchRequest(**search_param_2),
                AnnSearchRequest(**search_param_3),
            ],
            ranker=rrf_ranker,
            limit=recall_limit,
            output_fields=["Subtask", "Tool", "Tool_description", "Content"],
        )

        candidates = [item["entity"]["Content"] for item in res[0]]
        scores = bge_reranker.predict([[subtask, c] for c in candidates])
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]

        examples = []
        for idx in top_indices:
            entity = res[0][idx]["entity"]
            examples.append(
                f"Tool: {entity['Tool']} (Relevance Score: {scores[idx]:.4f})\n"
                f"Description: {entity['Tool_description']}\n"
                f"Application scenarios of the GIS tool: {entity['Subtask']}"
            )

        logger.info(f"✅ RAG 检索成功，返回 {len(examples)} 个示例")
        return "\n\n".join(examples)

    except Exception as e:
        logger.warning(f"⚠️ RAG 检索失败: {e}")
        return "Reference: Use appropriate GIS tool for spatial analysis."
```

- [ ] **Step 2: 验证语法（不连接服务）**

```bash
cd /home/wzy/大论文实验补齐/工具选择 && python3 -c "import rag; print('OK')"
```

Expected: `OK`（不会实际调用 Milvus，仅检查导入）

- [ ] **Step 3: Commit**

```bash
cd /home/wzy/大论文实验补齐 && git add 工具选择/rag.py && git commit -m "feat: add RAG retrieval module for tool selection"
```

---

## Task 3: tool_selection_system.py — State、LocalModelManager、工具列表加载

**Files:**
- Create: `工具选择/tool_selection_system.py`

- [ ] **Step 1: 写文件头、imports、State 定义、LocalModelManager**

```python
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

        self.tokenizer = AutoTokenizer.from_pretrained(
            model_path, padding_side="left", trust_remote_code=True
        )
        base_model = AutoModelForCausalLM.from_pretrained(
            model_path,
            device_map={"": device},
            torch_dtype=dtype,
            trust_remote_code=True,
        )
        set_seed(2024)
        self.model = PeftModel.from_pretrained(base_model, lora_path)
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
def _load_qgis_tool_names() -> set:
    path = TOOL_SELECTION_CONFIG["qgis_tools_path"]
    with open(path, "r", encoding="utf-8") as f:
        tools = json.load(f)
    return {t["displayName"] for t in tools}


QGIS_TOOL_NAMES: set = _load_qgis_tool_names()
logger.info(f"✅ 加载 QGIS 工具列表，共 {len(QGIS_TOOL_NAMES)} 个工具")
```

- [ ] **Step 2: 验证语法与工具列表加载**

```bash
cd /home/wzy/大论文实验补齐/工具选择 && python3 -c "
import tool_selection_system as s
print(f'工具数量: {len(s.QGIS_TOOL_NAMES)}')
print('OK')
"
```

Expected: `工具数量: 321` + `OK`

---

## Task 4: tool_selection_system.py — JSON 解析工具函数

**Files:**
- Modify: `工具选择/tool_selection_system.py`（在 QGIS_TOOL_NAMES 下方追加）

- [ ] **Step 1: 追加 `_parse_json_tool` 和 `_parse_json_scores` 两个解析函数**

```python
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
```

- [ ] **Step 2: 验证**

```bash
cd /home/wzy/大论文实验补齐/工具选择 && python3 -c "
from tool_selection_system import _parse_json_tool, _parse_json_scores
assert _parse_json_tool('{\"Tool\": \"Clip raster by mask layer\"}') == 'Clip raster by mask layer'
assert _parse_json_scores('{\"D1\": 0.9, \"D2\": 0.8, \"D3\": 0.7}') == {'d1': 0.9, 'd2': 0.8, 'd3': 0.7}
print('OK')
"
```

Expected: `OK`

---

## Task 5: tool_selection_system.py — feedback 生成函数

**Files:**
- Modify: `工具选择/tool_selection_system.py`（在解析函数下方追加）

- [ ] **Step 1: 追加 `_build_feedback` 函数**

```python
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
        # 简单启发：从 subtask 推断数据类型关键词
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
```

- [ ] **Step 2: 验证**

```bash
cd /home/wzy/大论文实验补齐/工具选择 && python3 -c "
from tool_selection_system import _build_feedback
fb = _build_feedback('Compute slope from DEM raster', 'FakeTool', {'d1': 0.5, 'd2': 0.9, 'd3': 0.9}, 0)
print(fb)
assert 'FakeTool' in fb
assert 'function match' in fb
print('OK')
"
```

Expected: feedback 字符串包含工具名和 function match，末尾打印 `OK`

---

## Task 6: tool_selection_system.py — 三个 LangGraph 节点

**Files:**
- Modify: `工具选择/tool_selection_system.py`（在 feedback 函数下方追加）

- [ ] **Step 1: 追加 `tool_generator_node`**

```python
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
    for line in examples_text.split("\n"):
        if line.startswith("Tool:") and tool_name in line:
            # 找到下一行 Description
            lines = examples_text.split("\n")
            for i, l in enumerate(lines):
                if l.startswith("Tool:") and tool_name in l and i + 1 < len(lines):
                    tool_description = lines[i + 1].replace("Description:", "").strip()
                    break
            break
    state["tool_description"] = tool_description

    return state
```

- [ ] **Step 2: 追加 `evaluator_node`**

```python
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
```

- [ ] **Step 3: 追加 `finalize_node`**

```python
# ==================== Node 3: Finalize ====================
def finalize_node(state: ToolSelectionState) -> ToolSelectionState:
    logger.info("=" * 70)
    logger.info(f"✅ Finalize — tool: {state['generated_tool']}  iterations: {state['iteration']}")
    state["final_tool"] = state["generated_tool"]
    return state
```

- [ ] **Step 4: 验证语法**

```bash
cd /home/wzy/大论文实验补齐/工具选择 && python3 -c "
from tool_selection_system import tool_generator_node, evaluator_node, finalize_node
print('OK')
"
```

Expected: `OK`

---

## Task 7: tool_selection_system.py — 条件路由、图构建、run_single

**Files:**
- Modify: `工具选择/tool_selection_system.py`（在 finalize_node 下方追加）

- [ ] **Step 1: 追加路由函数、图构建函数、run_single**

```python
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
```

- [ ] **Step 2: 验证图构建（不加载模型）**

```bash
cd /home/wzy/大论文实验补齐/工具选择 && python3 -c "
from tool_selection_system import should_continue, create_tool_selection_graph
print('should_continue imported OK')
# 不实例化 LocalModelManager，仅验证路由函数
state = {'passed': True, 'iteration': 1}
assert should_continue(state) == 'finalize'
state = {'passed': False, 'iteration': 1}
assert should_continue(state) == 'tool_generator'
state = {'passed': False, 'iteration': 3}
assert should_continue(state) == 'finalize'
print('routing logic OK')
"
```

Expected: `should_continue imported OK` + `routing logic OK`

---

## Task 8: tool_selection_system.py — 批量评测入口与 __main__

**Files:**
- Modify: `工具选择/tool_selection_system.py`（文件末尾追加）

- [ ] **Step 1: 追加 `run_batch_evaluation` 和 `__main__`**

```python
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

    test_file = sys.argv[1] if len(sys.argv) > 1 else "../model/tool/test_unified.json"
    output_file = sys.argv[2] if len(sys.argv) > 2 else f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    run_batch_evaluation(test_file, output_file)
```

- [ ] **Step 2: 验证完整文件语法**

```bash
cd /home/wzy/大论文实验补齐/工具选择 && python3 -c "
import ast, sys
with open('tool_selection_system.py') as f:
    src = f.read()
ast.parse(src)
print('语法检查通过 OK')
"
```

Expected: `语法检查通过 OK`

- [ ] **Step 3: Commit 完整系统**

```bash
cd /home/wzy/大论文实验补齐 && git add 工具选择/ && git commit -m "feat: implement tool selection evaluator-optimizer system with LangGraph"
```

---

## Self-Review

**Spec coverage:**
- ✅ RAG 检索 + 微调模型生成工具 → `tool_generator_node`
- ✅ 两阶段评估（语义打分 D1/D2/D3 + 精确名称匹配）→ `evaluator_node`
- ✅ S_match 阈值 0.8，S_valid 0/1，通过条件 AND → `evaluator_node`
- ✅ 失败原因分类 feedback → `_build_feedback`
- ✅ 最大迭代 3 次 → `should_continue` + `TOOL_SELECTION_CONFIG`
- ✅ 条件路由独立函数 `should_continue` → 方案 B
- ✅ 批量评测入口 → `run_batch_evaluation`
- ✅ 输出含 final_tool / iterations / passed

**Placeholder scan:** 无 TBD / TODO / 占位符

**Type consistency:**
- `ToolSelectionState` 在 Task 3 定义，Task 6/7/8 完全复用同一字段名
- `_parse_json_tool` / `_parse_json_scores` / `_build_feedback` 在 Task 4/5 定义，Task 6 调用签名一致
- `LocalModelManager.generate()` 签名：`(prompt: str, max_new_tokens: int) -> str`，Task 6 调用一致
- `QGIS_TOOL_NAMES` 在 Task 3 定义为 `set`，Task 6 用 `in` 运算符访问，正确
