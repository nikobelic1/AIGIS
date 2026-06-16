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
    "need_decompose_threshold": 0.7,  # 需要进一步拆解的置信度阈值
    "max_retry": 3,  # 最大重试次数
    "max_optimization_iterations": 3,  # 最大自动优化迭代次数
    "optimization_target_score": 0.65,  # 优化目标分数
    "max_feedback_iterations": 5,  # 人工反馈最大轮次
    "max_evaluation_retries": 3,  # 模型评估最大重试次数
    "min_acceptable_evaluation_score": 0.3,  # 评估最小可接受分数（低于此值会重试）
}

# ==================== LangGraph多智能体配置 ====================
LANGGRAPH_CONFIG = {
    "max_agent_iterations": 10,  # 最大智能体迭代次数
    "enable_human_in_loop": False,  # 是否启用人工介入
    "save_intermediate_results": True,  # 是否保存中间结果
    "agent_timeout": 300,  # 单个智能体执行超时时间（秒）
}

# ==================== 提示词模板 ====================
PROMPTS = {
    "level1_decompose": """You are a professional GIS task decomposition expert. You MUST output ONLY valid JSON format.

Task: Decompose the following main task into 3-8 relatively independent level-1 subtasks.

Main Task: {task}

Reference Examples:
{examples}

Requirements:
1. Each subtask should be independently executable
2. Subtasks should be arranged in execution order  
3. Each subtask description should be clear and specific
4. Do not add tool information, focus only on the task itself
5. OUTPUT ONLY THE JSON - NO OTHER TEXT

CRITICAL: Your response must be ONLY this exact JSON format:
{{
  "subtasks": [
    {{"id": 1, "description": "subtask 1"}},
    {{"id": 2, "description": "subtask 2"}},
    {{"id": 3, "description": "subtask 3"}}
  ]
}}

JSON Response:""",

    "level2_decompose": """You are a professional GIS task decomposition expert.

Task: Break down the following subtask into 2-5 specific operational steps.

Parent Task: {parent_task}
Current Subtask: {current_task}

{sibling_tasks}

Reference Examples:
{examples}

CRITICAL RULES:
1. Generate 3-6 steps as needed — ONLY for the CURRENT subtask above
2. Each step must be ONE clear action, described concisely (under 100 chars)
3. DO NOT repeat or duplicate steps that belong to other subtasks listed above
4. If another subtask already covers an operation, do NOT include it here
5. NO long explanations or extra analysis
6. Output ONLY JSON - no other text

Required JSON format:
{{
  "subtasks": [
    {{"id": 1, "description": "First specific operational step"}},
    {{"id": 2, "description": "Second specific operational step"}},
    {{"id": 3, "description": "Third specific operational step"}}
  ]
}}

JSON:""",

    "evaluate_decompose": """You are a professional task decomposition evaluation expert.

Main Task: {parent_task}
Subtask List:
{subtasks_text}

Please evaluate BOTH the overall decomposition AND each individual subtask:

1. Overall Evaluation (0-1 score):
   - completeness_score: Does the decomposition cover all aspects?
   - logical_score: Are subtasks in proper order with clear relationships?
   - granularity_score: Is the overall decomposition at appropriate detail level?

2. Individual Subtask Evaluation:
   For EACH subtask in the list above, evaluate its granularity (0-1 score):
   - 0.9-1.0: Perfect granularity, no further decomposition needed
   - 0.7-0.8: Good but could benefit from minor refinement
   - 0.5-0.6: Too broad, needs further decomposition
   - 0.0-0.4: Way too high-level, must be decomposed

IMPORTANT: 
- Evaluate each subtask independently based on its actual content
- Subtasks with granularity < 0.7 should be added to further_decompose_indices (use 0-based index)
- If all subtasks are appropriate, further_decompose_indices should be []

Output Format (JSON ONLY, replace X/Y/Z with actual values):
{{
  "completeness_score": X,
  "logical_score": Y,
  "granularity_score": Z,
  "total_score": (X+Y+Z)/3,
  "subtask_scores": [
    {{"id": 0, "granularity": <actual_score>, "reason": "<actual_reason>"}},
    {{"id": 1, "granularity": <actual_score>, "reason": "<actual_reason>"}},
    ...for each subtask...
  ],
  "further_decompose_indices": [<indices with granularity < 0.7>],
  "need_further_decompose": <true if any index in list>,
  "reason": "<overall evaluation>"
}}

JSON Response:""",

    "optimize_decompose": """You are a professional task optimization expert.

Original Decomposition Score: {score}
Original Subtask List:
{original_subtasks}

Evaluation Feedback:
{feedback}

Please re-optimize the decomposition result to address the above issues.

Output Format (JSON):
{{
  "optimized_subtasks": [
    {{"id": 1, "description": "optimized subtask 1"}},
    ...
  ],
  "optimization_notes": "Optimization explanation"
}}

Start optimization:""",

    "granularity_evaluate": """You are a professional task granularity evaluation expert. Output ONLY valid JSON.

Main Task: {main_task}

Level-1 Subtasks to Evaluate:
{subtasks_text}

For EACH subtask above, evaluate if it needs further decomposition.

Rules:
- Simple atomic task (e.g., "Load DEM") → needs_decomposition: false
- Complex multi-step task → needs_decomposition: true
- NO placeholders (...), NO comments
- Output ONLY the JSON array

Example (if there are 3 tasks):
[
  {{"task_id": "1", "needs_decomposition": true, "reason": "Multi-step process", "confidence": 0.85}},
  {{"task_id": "2", "needs_decomposition": false, "reason": "Single atomic operation", "confidence": 0.90}},
  {{"task_id": "3", "needs_decomposition": true, "reason": "Requires multiple steps", "confidence": 0.80}}
]

Your JSON array (replace with actual evaluations):
""",
}

# ==================== Agent Role Definitions ====================
AGENT_ROLES = {
    "decomposer": {
        "name": "Task Decomposition Agent",
        "description": "Responsible for decomposing tasks into subtasks",
        "responsibility": "Task Decomposition",
    },
    "evaluator": {
        "name": "Evaluation Agent",
        "description": "Responsible for evaluating the quality of decomposition results",
        "responsibility": "Quality Evaluation",
    },
    "optimizer": {
        "name": "Optimization Agent",
        "description": "Responsible for optimizing decomposition results",
        "responsibility": "Result Optimization",
    },
}

# ==================== 日志配置 ====================
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "output_file": "hierarchical_decomposition.log",
}
