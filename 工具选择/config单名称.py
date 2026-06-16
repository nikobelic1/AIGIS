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
    "max_iterations": 3,          # 最大迭代次数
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
4. ⚠️ Pay close attention to DIRECTIONALITY in the subtask:
   - "greater than" vs "less than", "highest" vs "lowest", "more than" vs "fewer than"
   - "concave" vs "convex", "merge" vs "split", "polygon to line" vs "line to polygon"
   - Reference tools may include tools with opposite meaning — verify before selecting
5. Select the most suitable tool based on your analysis
6. Do not provide explanations - output only the JSON format

Output format: {{"Tool": "Complete Tool Name"}}

Output:
{{""",

    # 工具重新生成（携带 feedback）
    "tool_regenerate": """Task: Select the most appropriate GIS tool for the following subtask.

Input Subtask: {subtask}

Reference tool mappings (sorted by relevance):
{examples}

Previous selection had an invalid tool name. Correction feedback:
{feedback}

Instructions:
1. Your previous tool name does not exist in the RAG knowledge base — pick from the valid tools listed in the feedback above
2. Select the tool whose core function best matches what the subtask requires
3. ⚠️ Pay attention to directionality: greater/less than, merge/split, polygon-to-line vs line-to-polygon
4. Do not provide explanations — output only the JSON format

Output format: {{"Tool": "Complete Tool Name"}}

Output:
{{""",
}
