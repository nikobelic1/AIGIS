#!/usr/bin/env python3
"""
Shared configuration for the feedback-based GIS tool parameter filling system.
"""

# ==================== QGIS Environment ====================
QGIS_PREFIX_PATH = "/mnt/data/wzy/conda_envs/AIGIS"
QT_QPA_PLATFORM = "offscreen"
QGIS_PYTHON_PATH = "/mnt/data/wzy/conda_envs/AIGIS/share/qgis/python"

# ==================== Model ====================
MODEL_PATH = "/mnt/data/Model/Meta-Llama-3.1-8B-Instruct"
DEVICE = 6  # GPU device index

# ==================== Tool Library ====================
TOOLS_FILE = "/home/wzy/大论文实验补齐/model/parameter/data/qgis_tools_filtered.json"

# ==================== RAG (Parameter Filling Example Knowledge Base) ====================
MILVUS_URI = "http://10.195.196.211:19530"
MILVUS_DB = "exampleRAG"
MILVUS_COLLECTION = "exampleRAG_collection"
OPENAI_BASE_URL = "https://yunwu.ai/v1"
OPENAI_API_KEY = "sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf"
EMBEDDING_MODEL = "text-embedding-3-small"
RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"
RERANKER_DEVICE = "cuda:3"

RAG_RECALL_LIMIT = 20
RAG_TOP_K = 1

# ==================== Feedback Loop ====================
MAX_RETRY_ATTEMPTS = 3  # Maximum number of regeneration attempts per subtask

# ==================== Pure Noise Parameters (GDAL pass-through / internal options) ====================
NOISE_PARAMS = {
    "OPTIONS", "CREATION_OPTIONS", "EXTRA", "NO_MASK", "MASK_LAYER",
    "INPUT_FIELDS", "OVERLAY_FIELDS", "OVERLAY_FIELDS_PREFIX",
    "SEPARATE_DISJOINT", "GRID_SIZE", "SORT_EXPRESSION", "SORT_ASCENDING",
    "SORT_NULLS_FIRST", "GROUP_FIELDS", "MODULUS",
}
