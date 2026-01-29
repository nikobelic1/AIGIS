## 近似最近邻搜索 + BGE 重排序

from pymilvus import MilvusClient
from openai import OpenAI
from pymilvus.model.reranker import BGERerankFunction
import json

# 1、大模型初始化
openai_client = OpenAI(
	base_url="https://yunwu.ai/v1",
	api_key="sk-wRkSoTxmFWoovIFyZHPxQOoqI1cYBTnVr6nUwHHRKXCWm4ZZ"
)

# 2、实例化Milvus客户端对象
client = MilvusClient(
    uri="http://localhost:19530",
    db_name="taskRAG"
)

# 3、定义文本embedding处理函数
def emb_text(text):
    return (
        openai_client.embeddings.create(input=text, model="text-embedding-3-small")
        .data[0]
        .embedding
    )

# 4、BGE Reranker
bge_reranker = BGERerankFunction(
    model_name="BAAI/bge-reranker-v2-m3", 
    device='cuda:3'  
)


# 5、执行检索流程：Task_dense 召回 → Content 重排序 → 返回 SubTasks
question = "Identifying crop types using multispectral images"

res = client.search(
    collection_name="taskRAG_collection",
    anns_field="Task_dense",
    data=[emb_text(question)],
    limit=10,
    search_params={"metric_type": "COSINE"},
    output_fields=["Task", "SubTasks", "Content"]
)

documents = [item['entity']['Content'] for item in res[0]]

for idx, item in enumerate(res[0][:3], 1):
    score = item['distance']
    task = item['entity']['Task'][:80]
    print(f"  {idx}. [Task相似度: {score:.4f}] {task}...")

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
        "rerank_score": float(rerank_scores[idx]),  # Content 重排序分数
        "task_similarity": original_item['distance'],  # Task_dense 原始相似度
        "task": original_item['entity']['Task'],
        "subtasks": original_item['entity']['SubTasks'],  # 最终要返回的内容
        "content": original_item['entity']['Content']
    })

print("=" * 80)
print("🏆 最终结果 (基于 Task_dense 召回 + Content 重排序):")
print("=" * 80)
for item in final_results:
    print(f"\n【排名 {item['rank']}】")
    print(f"  📊 Content重排序分数: {item['rerank_score']:.6f}  |  Task相似度: {item['task_similarity']:.4f}")
    print(f"  📌 任务: {item['task'][:80]}...")
    print(f"  ✅ 子任务 (SubTasks):")
    subtasks_lines = item['subtasks'].split('\n')
    for line in subtasks_lines[:5]:
        if line.strip():
            print(f"      {line.strip()}")

# 6、保存结果到 JSON
output_file = "search_results_with_rerank.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(final_results, f, indent=2, ensure_ascii=False)
print(f"\n💾 完整结果已保存到 {output_file}")

# 7、提取并返回 SubTasks 列表（最常用的输出）
print("\n" + "=" * 80)
print("📋 提取的 SubTasks 列表（供下游使用）:")
print("=" * 80)
subtasks_only = [item['subtasks'] for item in final_results]
for idx, subtasks in enumerate(subtasks_only, 1):
    print(f"\n[结果 {idx}]")
    print(subtasks)