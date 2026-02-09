# -*- coding: utf-8 -*-
"""
人工反馈参数生成与知识库更新系统 - 配置文件
"""

# ==================== 模型配置 ====================
MODEL_CONFIG = {
    "model_path": "/mnt/data/Model/Meta-Llama-3.1-8B-Instruct",
    "device": 1,  # GPU设备号
    "torch_dtype": "bfloat16",
    "max_new_tokens": 800,
    "temperature": 0.3,
}

# ==================== Milvus知识库配置 ====================
MILVUS_CONFIG = {
    "uri": "http://localhost:19530",
    "db_name": "exampleRAG",
    "collection_name": "exampleRAG_collection",
}

# ==================== OpenAI Embedding配置 ====================
OPENAI_CONFIG = {
    "base_url": "https://yunwu.ai/v1",
    "api_key": "sk-wRkSoTxmFWoovIFyZHPxQOoqI1cYBTnVr6nUwHHRKXCWm4ZZ",
    "embedding_model": "text-embedding-3-small",
}

# ==================== 工具库文件路径 ====================
DATA_CONFIG = {
    "tools_library_path": "/home/wzy/大论文实验补齐/model/parameter/data/qgis_tools_simplified_native_qgis.json",
    "output_dir": "/home/wzy/大论文实验补齐/增量更新/outputs",
}

# ==================== 字段长度限制（与Milvus schema一致） ====================
FIELD_LIMITS = {
    "Subtask": 1000,
    "Tool": 1000,
    "Tool_description": 1000,
    "Parameters": 5000,
    "Reason": 5000,
}

# ==================== 提示词模板 ====================
PROMPTS = {
    "generate_parameters": """Role: You are an expert in raster terrain analysis and GIS (Geographic Information System).

Task: Generate parameter values for the following QGIS tool based on the subtask.

Subtask: {subtask}
Tool: {tool_name}
Tool Description: {tool_description}

Required Parameters Format:
{params_format}

Instructions:
1. Generate reasonable parameter values based on the subtask requirements
2. For INPUT/OUTPUT paths: Use descriptive placeholder format "path/to/descriptive_name.tif"
3. For numeric values: Use appropriate defaults based on terrain analysis best practices
4. Output MUST be valid JSON with double quotes

Output JSON:
{{"""
}

# ==================== 日志配置 ====================
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(levelname)s - %(message)s",
    "log_file": "human_feedback_workflow.log",
}
