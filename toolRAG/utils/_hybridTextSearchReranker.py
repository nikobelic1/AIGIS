from pymilvus import MilvusClient, DataType, Function, FunctionType
from pymilvus import AnnSearchRequest
from openai import OpenAI
import json

# 混合搜索
# 1、大模型初始化
openai_client = OpenAI(
	base_url="https://yunwu.ai/v1",
	api_key="sk-wRkSoTxmFWoovIFyZHPxQOoqI1cYBTnVr6nUwHHRKXCWm4ZZ"
)

# 2、实例化Milvus客户端对象
client = MilvusClient(
    uri="http://localhost:19530",
    db_name="toolRAG"
)

# 3、定义文本embedding处理函数
def emb_text(text):
    return (
        openai_client.embeddings.create(input=text, model="text-embedding-3-small")
        .data[0]
        .embedding
    )

# 4、混合搜索
question = "Clip pollution data to the boundaries of a watershed to assess the environmental impact of industrial activity on aquatic ecosystems."
# 定义第一个搜索参数 基本 ANN 搜索请求
search_param_1 = {
    "data": [emb_text(question)],
    "anns_field": "Content_dense",
    "param": {"nprobe": 10, "metric_type": "COSINE"},
    "limit": 3,
}
# 定义第二个搜索参数 全文搜索请求
search_param_2 = {
    "data": [question],
    "anns_field": "Tool_sparse",
    "param": {"drop_ratio_search": 0.2},
    "limit": 3
}
search_param_3 = {
    "data": [question],
    "anns_field": "Subtask_sparse",
    "param": {"drop_ratio_search": 0.2},
    "limit": 3
}

# 在混合搜索中，每个AnnSearchRequest 只支持一个查询数据
request_1 = AnnSearchRequest(**search_param_1)
request_2 = AnnSearchRequest(**search_param_2)
request_3 = AnnSearchRequest(**search_param_3)
# 互惠排名融合（RRF）排名器是 Milvus 混合搜索的一种重新排名策略，它根据多个向量搜索路径的排名位置而不是原始相似度得分来平衡搜索结果
# RRF Ranker 专门设计用于混合搜索场景，在这种场景中，您需要平衡来自多个向量搜索路径的结果，而无需分配明确的重要性权重https://milvus.io/docs/zh/rrf-ranker.md
RRFRanker = Function(
    name="rrf",
    input_field_names=[],
    function_type=FunctionType.RERANK,
    params={
        "reranker": "rrf",
        "k": 100
    }
)
# 加权排名器通过为每个搜索路径分配不同的重要性权重，智能地组合来自多个搜索路径的结果并确定其优先级
# 使用加权排名策略时，需要输入权重值。输入权重值的数量应与混合搜索中基本 ANN 搜索请求的数量一致
# 输入的权重值范围应为 [0,1]，数值越接近 1 表示重要性越高
WeightRanker = Function(
    name="weight",
    input_field_names=[],
    function_type=FunctionType.RERANK,
    params={
        "reranker": "weighted",
        "weights": [0.6, 0.2, 0.2],
        # 是否在加权前对原始分数进行归一化处理
        "norm_score": True
    }
)
# 执行混合搜索
res = client.hybrid_search(
    collection_name="toolRAG_collection",
    reqs=[request_1, request_2, request_3],
    ranker=RRFRanker,
    # ranker=WeightRanker,
    limit=5,  # 先取更多结果，rerank 后再筛选
    output_fields=["Subtask", "Tool", "Content"]
)

# 可选：二次重排序（使用 BGE reranker 或其他）
# 如果不需要额外提升精度，可以跳过这一步
def rerank_with_bge(query, search_results, top_k=2):
    """
    使用 BGE reranker 对结果重排序（需要先安装模型）
    pip install FlagEmbedding
    """
    try:
        from FlagEmbedding import FlagReranker
        
        # 初始化 reranker（只需初始化一次，建议放在全局）
        reranker = FlagReranker('BAAI/bge-reranker-large', use_fp16=True)
        
        # 准备候选文本
        candidates = [item['entity']['Content'] for item in search_results[0]]
        
        # 计算相关性分数
        scores = reranker.compute_score([[query, cand] for cand in candidates])
        
        # 重排序
        ranked_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        reranked_results = [[search_results[0][i] for i in ranked_indices[:top_k]]]
        
        print(f"✅ Reranker 完成，返回 top {top_k} 结果")
        return reranked_results
        
    except ImportError:
        print("⚠️ 未安装 FlagEmbedding，跳过 rerank")
        return search_results

# 如果需要更高精度，取消下面注释
# res = rerank_with_bge(question, res, top_k=2)

print(f"res:{res}")