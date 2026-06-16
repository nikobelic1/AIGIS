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
    "s_match_threshold": 0.8,    # 适配性阈值
    "max_iterations": 3,          # 最大迭代次数
    "qgis_tools_path": "/home/wzy/大论文实验补齐/model/parameter/data/qgis_tools_full.json",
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

    # 适配性评估（微调模型打 function_match 单维分）
    "evaluate_match": """You are a GIS tool selection quality evaluator.

Subtask: {subtask}
Selected Tool: {tool}
Tool Description: {tool_description}

Reference tools that RAG retrieval found relevant to this subtask (the selected tool may or may not appear here):
{examples}

Evaluate whether the selected tool's function matches what the subtask requires (0.0–1.0):
- 0.9–1.0: The tool is clearly correct — it directly fulfills the subtask, OR it appears in the reference tools above as a relevant match
- 0.7–0.9: The tool is reasonable but may not be the most specialized option
- 0.4–0.7: The tool has some relevance but a better tool likely exists
- 0.0–0.4: The tool is clearly wrong for this subtask

IMPORTANT:
- If the selected tool appears in the reference tools above, it is very likely correct (score >= 0.85)
- Compare the selected tool against the reference tools' functionality, not just their names
- Flow control / scripting tools are valid answers for scripting subtasks

Output ONLY valid JSON:
{{"D1": <score>}}

JSON:""",
}
