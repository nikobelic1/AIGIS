from pymilvus import MilvusClient, DataType, Function, FunctionType
from pymilvus import AnnSearchRequest
from openai import OpenAI
from sentence_transformers import CrossEncoder
import json

# 混合搜索 + BGE 重排序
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

# 4、BGE Reranker
bge_reranker = CrossEncoder(
    'BAAI/bge-reranker-v2-m3',
    max_length=512,
    device='cuda:3'
)

# 5、混合搜索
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
# 执行混合搜索（召回更多候选）
res = client.hybrid_search(
    collection_name="toolRAG_collection",
    reqs=[request_1, request_2, request_3],
    ranker=RRFRanker,
    # ranker=WeightRanker,
    limit=10,  # 召回10个候选，BGE重排序后取top-3
    output_fields=["Subtask", "Tool", "Content"]
)

print(f"🔍 混合搜索召回 {len(res[0])} 条结果\n")

# 显示初步召回结果
print("📊 初步召回结果（RRF融合后）:")
for idx, item in enumerate(res[0][:5], 1):
    tool = item['entity']['Tool'][:60] + '...' if len(item['entity']['Tool']) > 60 else item['entity']['Tool']
    print(f"  {idx}. [融合分数: {item['distance']:.4f}] {tool}")

# 6、BGE重排序：基于Content字段
print("\n🔄 使用重排序...")
documents = [item['entity']['Content'] for item in res[0]]
query_document_pairs = [[question, doc] for doc in documents]

rerank_scores = bge_reranker.predict(query_document_pairs)

# 重排序并取top-3
top_k = 3
ranked_indices = sorted(
    range(len(rerank_scores)), 
    key=lambda i: rerank_scores[i], 
    reverse=True
)[:top_k]

final_results = []
for rank, idx in enumerate(ranked_indices, 1):
    original_item = res[0][idx]
    final_results.append({
        "rank": rank,
        "rerank_score": float(rerank_scores[idx]),  # BGE重排序分数
        "hybrid_score": original_item['distance'],  # 混合搜索原始分数
        "tool": original_item['entity']['Tool'],
        "subtask": original_item['entity']['Subtask'],
        "content": original_item['entity']['Content']
    })

print("=" * 80)
print("🏆 最终结果 (混合搜索 + BGE重排序):")
print("=" * 80)
for item in final_results:
    print(f"\n【排名 {item['rank']}】")
    print(f"  📊 BGE重排序分数: {item['rerank_score']:.6f}  |  混合搜索分数: {item['hybrid_score']:.4f}")
    print(f"  🔧 工具: {item['tool'][:80]}...")
    print(f"  📌 子任务: {item['subtask'][:100]}...")

# 保存结果
output_file = "hybrid_search_results_with_rerank.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(final_results, f, indent=2, ensure_ascii=False)
print(f"\n💾 完整结果已保存到 {output_file}")

# 提取工具列表（供下游使用）
print("\n" + "=" * 80)
print("📋 推荐工具列表（供下游使用）:")
print("=" * 80)
for idx, item in enumerate(final_results, 1):
    print(f"\n[推荐 {idx}]")
    print(f"Tool: {item['tool']}")