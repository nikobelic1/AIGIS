# -*- coding: utf-8 -*-
"""
系统配置文件
"""

# ==================== 模型配置 ====================
MODEL_CONFIG = {
    "model_path": "/mnt/data/Model/Phi-3-small-128k-instruct",
    "lora_path": "/mnt/data/Model/Finetuning/phi-3-checkpoint-9000",
    "device": 1,  # GPU设备号
    "torch_dtype": "bfloat16",
}

# ==================== RAG配置 ====================
RAG_CONFIG = {
    "openai_base_url": "https://yunwu.ai/v1",
    "openai_api_key": "sk-wRkSoTxmFWoovIFyZHPxQOoqI1cYBTnVr6nUwHHRKXCWm4ZZ",
    "embedding_model": "text-embedding-3-small",
    "milvus_uri": "http://localhost:19530",
    "milvus_db_name": "taskRAG",
    "milvus_collection": "taskRAG_collection",
    "search_limit": 3,
}

# ==================== 任务拆解配置 ====================
DECOMPOSITION_CONFIG = {
    "max_level": 3,  # 最大拆解层级
    "max_subtasks_per_level": 5,  # 每层最多子任务数
    "need_decompose_threshold": 0.7,  # 需要进一步拆解的置信度阈值
    "max_retry": 3,  # 最大重试次数
}

# ==================== 提示词模板 ====================
PROMPTS = {
    "level1_decompose": """你是一个专业的GIS任务分解专家。
    
任务：将以下主任务分解为2-5个相对独立的一级子任务。

主任务：{task}

参考示例：
{examples}

要求：
1. 每个子任务应该是独立可执行的
2. 子任务应该按照执行顺序排列
3. 每个子任务的描述要清晰具体
4. 不要添加工具信息，只关注任务本身

输出格式（JSON）：
{{
  "subtasks": [
    {{"id": 1, "description": "子任务1"}},
    {{"id": 2, "description": "子任务2"}},
    ...
  ]
}}

开始分解：""",

    "level2_decompose": """你是一个专业的GIS任务分解专家。
    
一级任务：{parent_task}
当前一级子任务：{current_task}

任务：如果当前子任务过于复杂，将其进一步分解为2-4个具体的可执行操作步骤。

参考示例：
{examples}

要求：
1. 操作步骤必须具体可执行
2. 步骤应该有明确的输入和输出
3. 每个步骤的描述要清晰
4. 如果任务已经足够简单，返回空列表

输出格式（JSON）：
{{
  "need_further_decompose": true/false,
  "reason": "说明是否需要进一步拆解的原因",
  "subtasks": [
    {{"id": 1, "description": "操作步骤1"}},
    ...
  ]
}}

开始分析：""",

    "evaluate_decompose": """你是一个专业的任务分解评估专家。

主任务：{parent_task}
子任务列表：
{subtasks_text}

请评估以下问题：
1. 子任务拆解是否完整？（0-1分）
2. 子任务之间的逻辑关系是否清晰？（0-1分）
3. 子任务的粒度是否合适？（0-1分）
4. 是否有需要进一步拆解的子任务？

输出格式（JSON）：
{{
  "completeness_score": 0.8,
  "logical_score": 0.9,
  "granularity_score": 0.8,
  "need_further_decompose": false,
  "further_decompose_indices": [],
  "total_score": 0.85,
  "reason": "总体评估意见"
}}

开始评估：""",

    "optimize_decompose": """你是一个专业的任务优化专家。

原始分解结果评分：{score}
原始子任务列表：
{original_subtasks}

评估反馈：
{feedback}

请重新优化分解结果以解决上述问题。

输出格式（JSON）：
{{
  "optimized_subtasks": [
    {{"id": 1, "description": "优化后的子任务1"}},
    ...
  ],
  "optimization_notes": "优化说明"
}}

开始优化：""",
}

# ==================== 智能体角色定义 ====================
AGENT_ROLES = {
    "decomposer": {
        "name": "任务分解智能体",
        "description": "负责将任务分解为子任务",
        "responsibility": "任务拆解",
    },
    "evaluator": {
        "name": "评估智能体",
        "description": "负责评估分解结果的质量",
        "responsibility": "质量评估",
    },
    "optimizer": {
        "name": "优化智能体",
        "description": "负责优化分解结果",
        "responsibility": "结果优化",
    },
}

# ==================== 日志配置 ====================
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "output_file": "hierarchical_decomposition.log",
}
