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


def get_tool_examples_by_name(tool_name: str) -> str:
    """
    基于工具名检索：用 Tool_sparse + Tool_description_dense 双路搜索，返回 top-3 工具示例。
    专为评估智能体的名称纠错设计——通过错误工具名找到名称相近、功能相关的正确工具。
    """
    try:
        openai_client, milvus_client, bge_reranker = _get_clients()
        recall_limit = RAG_CONFIG["recall_limit"]
        top_k = RAG_CONFIG["top_k"]

        # 基于工具名的 dense embedding
        search_param_1 = {
            "data": [_emb_text(tool_name, openai_client)],
            "anns_field": "Tool_description_dense",
            "param": {"nprobe": 10, "metric_type": "COSINE"},
            "limit": recall_limit,
        }
        # Tool_sparse：工具名的稀疏匹配（核心）
        search_param_2 = {
            "data": [tool_name],
            "anns_field": "Tool_sparse",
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
            ],
            ranker=rrf_ranker,
            limit=recall_limit,
            output_fields=["Tool", "Tool_description"],
        )

        # 用工具名 + 描述做重排序，而非 Content
        rerank_texts = [
            f"{item['entity']['Tool']}: {item['entity']['Tool_description']}"
            for item in res[0]
        ]
        scores = bge_reranker.predict([[tool_name, t] for t in rerank_texts])
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]

        examples = []
        for idx in top_indices:
            entity = res[0][idx]["entity"]
            examples.append(
                f"Tool: {entity['Tool']}\n"
                f"Description: {entity['Tool_description']}"
            )

        logger.info(f"✅ 工具名 RAG 检索成功，返回 {len(examples)} 个示例")
        return "\n\n".join(examples)

    except Exception as e:
        logger.warning(f"⚠️ 工具名 RAG 检索失败: {e}")
        return ""
