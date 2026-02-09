## 近似最近邻搜索 + BGE 重排序

from pymilvus import MilvusClient
from openai import OpenAI
from sentence_transformers import CrossEncoder
import json

# 1、大模型初始化
openai_client = OpenAI(
	base_url="https://yunwu.ai/v1",
	api_key="sk-wRkSoTxmFWoovIFyZHPxQOoqI1cYBTnVr6nUwHHRKXCWm4ZZ"
)

# 2、实例化Milvus客户端对象
client = MilvusClient(
    uri="http://localhost:19530",
    db_name="exampleRAG"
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


# 5、执行检索流程：Subtask_dense 召回 → 组合字段重排序 → 返回完整信息
question = "Generate a 3D-like visualization of terrain features to support public engagement in a watershed protection plan."

res = client.search(
    collection_name="exampleRAG_collection",
    anns_field="Subtask_dense",
    data=[emb_text(question)],
    limit=10,
    search_params={"metric_type": "COSINE"},
    output_fields=["Subtask","Tool","Tool_description", "Parameters", "Reason"]
)

# 构建重排序文档（组合 Subtask + Tool_description + Reason）
documents = [
    f"{item['entity']['Subtask']} | {item['entity']['Tool_description']} | {item['entity']['Reason']}" 
    for item in res[0]
]

print("\n初步召回结果（Top 3）:")
for idx, item in enumerate(res[0][:3], 1):
    score = item['distance']
    subtask = item['entity']['Subtask'][:80]
    print(f"  {idx}. [Subtask相似度: {score:.4f}] {subtask}...")

query_document_pairs = [[question, doc] for doc in documents]

rerank_scores = bge_reranker.predict(query_document_pairs)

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
        "rerank_score": float(rerank_scores[idx]),  # 重排序分数
        "subtask_similarity": original_item['distance'],  # Subtask_dense 原始相似度
        "Subtask": original_item['entity']['Subtask'],
        "Tool": original_item['entity']['Tool'],
        "Tool_description": original_item['entity']['Tool_description'],
        "Parameters": original_item['entity']['Parameters'],
        "Reason": original_item['entity']['Reason']
    })

print("=" * 80)
print("🏆 最终结果 (基于 Subtask_dense 召回 + 组合字段重排序):")
print("=" * 80)
for item in final_results:
    print(f"\n【排名 {item['rank']}】")
    print(f"  📊 重排序分数: {item['rerank_score']:.6f}  |  Subtask相似度: {item['subtask_similarity']:.4f}")
    print(f"  📌 子任务: {item['Subtask'][:100]}")
    print(f"  🔧 工具: {item['Tool']}")
    print(f"  📝 工具描述: {item['Tool_description'][:80]}...")
    print(f"  ⚙️  参数: {str(item['Parameters'])[:100]}...")
    print(f"  💡 原因: {item['Reason'][:150]}...")

# 6、保存结果到 JSON
output_file = "search_results_with_rerank.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(final_results, f, indent=2, ensure_ascii=False)
print(f"\n💾 完整结果已保存到 {output_file}")

# 7、提取完整案例信息（供下游使用）
print("\n" + "=" * 80)
print("📋 提取的完整参数填写案例（供下游使用）:")
print("=" * 80)
for idx, item in enumerate(final_results, 1):
    print(f"\n[案例 {idx}]")
    print(f"子任务: {item['Subtask']}")
    print(f"工具: {item['Tool']}")
    print(f"工具描述: {item['Tool_description']}")
    print(f"参数: {item['Parameters']}")
    print(f"原因: {item['Reason']}")
    print("-" * 80)