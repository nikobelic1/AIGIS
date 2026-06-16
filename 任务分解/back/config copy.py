# -*- coding: utf-8 -*-
"""
系统配置文件
"""

# ==================== 模型配置 ====================
MODEL_CONFIG = {
    "model_path": "/mnt/data/Model/Phi-3-small-128k-instruct",
    "lora_path": "/mnt/data/Model/Finetuning/phi-3-checkpoint-9000",
    "device": "cuda:7",  # GPU设备号
    "torch_dtype": "bfloat16",
}

# ==================== RAG配置 ====================
RAG_CONFIG = {
    "openai_base_url": "https://yunwu.ai/v1",
    "openai_api_key": "sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf",
    "embedding_model": "text-embedding-3-small",
    "milvus_uri": "http://10.195.196.211:19530",
    "milvus_db_name": "taskRAG",
    "milvus_collection": "taskRAG_collection",
    "search_limit": 3,
}

# ==================== 任务拆解配置 ====================
DECOMPOSITION_CONFIG = {
    "max_level": 3,  # 最大拆解层级
    "max_subtasks_per_level": 8,  # 每层最多子任务数
    "rag_relevance_threshold": 0.65,  # RAG检索相关性阈值：高于此值才采信检索结果
    "max_level2_subtasks": 5,  # L2每任务最多子步骤数
}

# ==================== 提示词模板 ====================
PROMPTS = {
    "level1_decompose": """You are a professional GIS task decomposition expert. You MUST output ONLY valid JSON format.

Task: Decompose the following task into subtasks. Each subtask must describe a concrete GIS analysis operation that produces a specific intermediate result — do NOT use vague project-management language like "assemble data", "identify features", or "map the results".

Main Task: {task}

Reference Examples:
{examples}

Requirements:
1. Each subtask must be a single GIS analysis step that can be directly executed (e.g., compute slope, extract areas by condition, convert raster to vector, filter by distance)
2. Subtasks should be arranged in logical execution order
3. Each subtask description should be clear and specific about WHAT spatial operation to perform
4. Do not add tool names — focus only on the spatial operation itself
5. OUTPUT ONLY THE JSON - NO OTHER TEXT

CRITICAL: Your response must be ONLY this exact JSON format:
{{
  "subtasks": [
    {{"id": 1, "description": "subtask 1"}},
    {{"id": 2, "description": "subtask 2"}}
  ]
}}

JSON Response:""",

    "level2_decompose": """You are a professional GIS task decomposition expert.

Task: Break down the following subtask into 2-5 specific executable steps. Each step must be a single concrete GIS operation.

Parent Task: {parent_task}
Current Subtask: {current_task}

{sibling_tasks}

{forbidden_steps}

Reference Examples:
{examples}

CRITICAL RULES:
1. Generate 2-5 steps as needed — ONLY for the CURRENT subtask above
2. Each step must be ONE clear GIS operation (e.g., calculate slope from DEM, extract cells where value > threshold, convert raster to polygons)
3. DO NOT repeat or duplicate steps that belong to other subtasks listed above
4. DO NOT generate any step that appears in the FORBIDDEN STEPS list above — those steps already belong to sibling tasks
5. Do NOT use vague language like "assemble", "identify", "analyze" — use concrete action verbs
6. Keep descriptions concise (under 100 characters per step)
7. NO long explanations or extra analysis
8. Output ONLY JSON - no other text

Required JSON format:
{{
  "subtasks": [
    {{"id": 1, "description": "First specific operational step"}},
    {{"id": 2, "description": "Second specific operational step"}},
    {{"id": 3, "description": "Third specific operational step"}}
  ]
}}

JSON:""",

    "granularity_evaluate": """You are a professional GIS task granularity evaluator. Output ONLY valid JSON.

Main Task: {main_task}

For EACH subtask below, determine if it needs further decomposition into smaller operational steps.
RAG retrieval results from a task knowledge base are provided as reference evidence.

Subtasks to Evaluate:
{subtasks_text}

{rag_section}

Evaluate each subtask based on the RAG evidence:
- If the retrieved example shows multi-step decomposition → needs_decomposition: true
- If the retrieved example shows a single simple operation → needs_decomposition: false
- Always report the rag_relevance score from the RAG results
- Set rag_based: true if you used the RAG example as evidence, false if you relied on your own judgment

Output a JSON array with one entry per subtask:
[
  {{"task_id": "1", "needs_decomposition": true, "reason": "brief reason", "rag_relevance": 0.85, "rag_based": true}},
  {{"task_id": "2", "needs_decomposition": false, "reason": "brief reason", "rag_relevance": 0.45, "rag_based": false}}
]

JSON array:""",
}

# ==================== Agent Role Definitions ====================
AGENT_ROLES = {
    "decomposer": {
        "name": "Task Decomposition Agent",
        "description": "Responsible for decomposing tasks into subtasks (L1 and L2)",
    },
    "granularity_evaluator": {
        "name": "Granularity Evaluation Agent",
        "description": "Evaluates whether L1 subtasks need further L2 decomposition using RAG evidence",
    },
}

# ==================== 日志配置 ====================
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "output_file": "hierarchical_decomposition.log",
}
