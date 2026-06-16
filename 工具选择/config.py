# -*- coding: utf-8 -*-

# ==================== 模型配置 ====================
MODEL_CONFIG = {
    "model_path": "/mnt/data/Model/Meta-Llama-3.1-8B-Instruct",
    "lora_path": "/mnt/data/Model/Finetuning/llama-3-checkpoint-1600",
    "device": 6,
    "torch_dtype": "bfloat16",
}

# ==================== RAG 配置 ====================
RAG_CONFIG = {
    "openai_base_url": "https://yunwu.ai/v1",
    "openai_api_key": "sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf",
    "embedding_model": "text-embedding-3-small",
    "milvus_uri": "http://10.195.196.211:19530",
    "milvus_db_name": "toolRAG",
    "milvus_collection": "toolRAG_collection",
    "reranker_model": "BAAI/bge-reranker-v2-m3",
    "reranker_device": "cuda:3",
    "recall_limit": 10,
    "top_k": 3,
}

# ==================== 工具选择配置 ====================
TOOL_SELECTION_CONFIG = {
    "max_iterations": 2,          # 最大迭代次数
    "s_match_threshold": 0.85,    # 适配性阈值
}

# ==================== Prompt 模板 ====================
PROMPTS = {
    # 工具生成（首次，无 feedback）
    "tool_generate": """Task: Select the most appropriate GIS tool for the following subtask.

Input Subtask: {subtask}

Reference tool mappings (sorted by relevance):
{examples}

WARNING — The reference tools above are suggestions only and may include wrong or opposite tools. Verify against the subtask before selecting.

Instructions:
1. Identify the core operation the subtask requires — check data type FIRST:
   - DATA TYPE: "raster" in subtask → MUST select a raster tool (e.g. Raster calculator, Proximity). Vector tools (Dissolve, Buffer, Union) are WRONG for raster inputs.
   - DATA TYPE: "vector" or "polygon" without "raster" in subtask → select a vector tool
   - DATA TYPE: "convert ... raster to vector" → select a conversion tool (e.g. Polygonize)
2. Then check OPERATION: "merge" combines / "split" divides; "greater than" selects above-threshold / "less than" selects below-threshold; "concave" creates indented boundary / "convex" creates minimum enclosing shape
3. If none of the reference tools match the subtask, select a more suitable tool from your knowledge
4. Do not provide explanations — output only the JSON format

Output format: {{"Tool": "Complete Tool Name"}}

Output:
{{""",

    # 工具重新生成（携带 feedback）
    "tool_regenerate": """Task: Select the most appropriate GIS tool for the following subtask.

Input Subtask: {subtask}

Reference tool mappings (sorted by relevance):
{examples}

Your previous selection was rejected. Read this feedback carefully:
{feedback}

Instructions:
1. Understand why the previous tool failed, then select a different tool
2. DATA TYPE CHECK: if subtask mentions "raster", choose only from raster tools (Raster calculator, Proximity, Fill NoData, Rasterize, Polygonize, Slope, Aspect, Hillshade) — vector tools like Dissolve, Buffer, Union are WRONG
3. DIRECTION CHECK: verify greater/less, concave/convex, merge/split direction matches the subtask
4. If valid candidates are listed in the feedback, pick the one that functionally best matches
5. Do not provide explanations — output only the JSON format

Output format: {{"Tool": "Complete Tool Name"}}

Output:
{{""",

    # 适配性评估（微调模型打分，Chain-of-Thought 推理）
    "evaluate_match": """Evaluate how well the selected GIS tool functionally matches the subtask requirement.

Subtask: {subtask}
Selected Tool: {tool}
Tool Description: {tool_description}

Step 1 — Analyze the tool description:
- What operation does this tool perform? (e.g., buffer, clip, calculate, convert, select)
- What data type does it operate on? (raster, vector, table, or multiple)
- What input does it expect and what output does it produce?

Step 2 — Compare against the subtask requirement:
- Does the tool's operation type align with what the subtask asks for?
- Is the tool's data type compatible with the data implied by the subtask?
- Would the tool's output fulfill the subtask's stated or implied goal?

Step 3 — Score on a continuous scale from 0.0 to 1.0:
- 0.9–1.0: The tool description describes exactly the operation the subtask requires; input, output, and data type all match.
- 0.7–0.9: Functionally very similar; the tool could accomplish the task with minor adjustments or workarounds.
- 0.4–0.7: Related category of operation, but a significant functional gap exists (e.g., different data type, different output form).
- 0.1–0.4: Different operation type or incompatible data type; the tool is unlikely to solve the task as described.
- 0.0–0.1: Completely unrelated; the tool description and subtask describe fundamentally different GIS operations.

Important: Base your score on the tool description provided above, not on the tool name alone. A tool name may be misleading; the description defines what the tool actually does.

Output ONLY: {{"D1": <score>}}
JSON:""",
}

# "evaluate_match": """Score whether the selected GIS tool matches the subtask requirement.

# Subtask: {subtask}
# Selected Tool: {tool}
# Tool Description: {tool_description}

# Scoring criteria:
# - 0.95: The tool performs EXACTLY the operation the subtask describes
# - 0.75: Functionally similar but a better tool may exist
# - 0.50: Partial or tangential relevance only
# - 0.25: Fundamentally different from what the subtask needs
# - 0.10: FATAL DATA TYPE MISMATCH — subtask mentions "raster" but a vector-only tool is selected, or vice versa

# DIRECTION CHECK — opposite operations are NOT a match:
# - subtask says "below a threshold" → "greater than" tools score 0.25
# - subtask says "minimum enclosing area" → "concave" tools score 0.25
# - subtask says "merge into one" → "split" tools score 0.25

# DATA TYPE CHECK — raster vs vector mismatch is FATAL:
# - subtask contains "raster" → vector-only tools (Dissolve, Buffer, Union, Intersection, Fix geometries, Extract by expression, Select by expression, Field calculator) score at most 0.10
# - subtask contains "vector" or "polygon" without "raster" → raster-only tools (Raster calculator, Slope, Aspect, Proximity, Fill NoData, Rasterize, Polygonize, Hillshade) score at most 0.10

# Output ONLY: {{"D1": <score>}}
# JSON:""",