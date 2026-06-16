# -*- coding: utf-8 -*-
"""
系统配置文件
"""
from pydantic import BaseModel, Field
from typing import List


# ==================== Pydantic Output Schemas ====================
class SubtaskItem(BaseModel):
    id: int = Field(description="subtask id starting from 1")
    description: str = Field(description="subtask description")


class DecompositionOutput(BaseModel):
    subtasks: List[SubtaskItem] = Field(description="list of subtasks")


class GranularityItem(BaseModel):
    task_id: str = Field(description="the task id being evaluated")
    needs_decomposition: bool = Field(description="whether this task needs further decomposition")
    reason: str = Field(description="brief reason for the decision")
    rag_relevance: float = Field(description="relevance score from RAG retrieval")
    rag_based: bool = Field(description="whether decision was based on RAG evidence")


FORMAT_L1 = """Output ONLY a JSON object like this:
{
  "subtasks": [
    {"id": 1, "description": "first phase"},
    {"id": 2, "description": "second phase"}
  ]
}"""

FORMAT_L2 = """Output ONLY a JSON object like this:
{
  "subtasks": [
    {"id": 1, "description": "first step"},
    {"id": 2, "description": "second step"}
  ]
}"""

# ==================== 模型配置 ====================
MODEL_CONFIG = {
    "model_path": "/mnt/data/Model/Phi-3-small-128k-instruct",
    "lora_path": "/mnt/data/Model/Finetuning/phi-3-checkpoint-9000",
    "device": "cuda:7",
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
    "rag_relevance_threshold": 0.60,
}


# ==================== 提示词模板 ====================
PROMPTS = {
    "level1_decompose": """You are a professional GIS task decomposition expert.

Decompose the following task into analysis stages. Use the reference examples below as a guide for how to group and structure the stages.

Main Task: {task}

Reference Examples:
{examples}

Requirements:
1. Follow the decomposition pattern shown in the reference examples where applicable
2. Think in terms of common GIS analysis categories, such as data preparation, terrain analysis, raster calculation, buffer analysis, overlay analysis, raster-to-vector conversion, attribute filtering, and statistical summary
3. Stages should follow logical execution order and cover the entire workflow
4. Each stage description should reflect what that stage accomplishes
5. If a step is fundamentally distinct from all others, keep it as a standalone stage

{format_instructions}""",

    "level2_decompose": """You are a professional GIS task decomposition expert.

Break down the following analysis phase into specific operational steps.

Parent Task: {parent_task}
Current Phase: {current_task}

{sibling_tasks}

Reference Examples:
{examples}

RULES:
1. Follow the decomposition pattern shown in the reference examples where applicable
2. Each subtask must be a directly executable GIS analysis step
3. Ensure all necessary operations are covered — do not omit steps required to complete the current phase
4. Subtasks should be arranged in logical execution order
5. Each subtask description should be clear and specific

{format_instructions}""",

    "granularity_evaluate": """Does this subtask need further decomposition? Answer only YES or NO.

Main Task: {main_task}

Other subtasks (for context only):
{sibling_tasks}

Subtask: {subtask_desc}

Here are some reference examples you can refer to:
{rag_context}
Answer YES if the subtask requires multiple operations. Answer NO if it is a single action. Output ONLY one word: YES or NO."""
}

# "level1_decompose": """You are a professional GIS task decomposition expert.

# Decompose the following task into broad analysis phases. Each phase should represent a major stage of the workflow. Keep phases at a high level — detailed operational steps will be handled later.

# Main Task: {task}

# Reference Examples:
# {examples}

# Requirements:
# 1. Produce 3-6 broad phases that cover the entire workflow
# 2. Phases should follow logical execution order
# 3. Each phase description should summarize the goal of that stage
# 4. Do NOT break phases into detailed tool-level steps
# 5. Focus on WHAT needs to be accomplished, not HOW

# {format_instructions}"""

#     "level1_decompose": """You are a professional GIS task decomposition expert.

# Decompose the following task into analysis stages.

# Main Task: {task}

# Reference Examples:
# {examples}

# Requirements:
# 1. Think in terms of common GIS analysis categories, such as data preparation, terrain analysis, raster calculation, buffer analysis, overlay analysis, raster-to-vector conversion, attribute filtering, and statistical summary
# 2. Stages should follow logical execution order and cover the entire workflow
# 3. Each stage description should reflect what that stage accomplishes
# 4. If a step is fundamentally distinct from all others, keep it as a standalone stage
# 5. Do NOT list tool names or parameters in stage descriptions

# {format_instructions}""",