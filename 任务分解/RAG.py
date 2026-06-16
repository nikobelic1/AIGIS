from pymilvus import MilvusClient, AnnSearchRequest, Function, FunctionType
from openai import OpenAI
from sentence_transformers import CrossEncoder

# 全局初始化BGE Reranker（避免重复加载）
try:
    bge_reranker = CrossEncoder('BAAI/bge-reranker-v2-m3', max_length=512, device='cuda:3')
    BGE_AVAILABLE = True
except Exception as e:
    print(f"⚠️ BGE Reranker加载失败: {e}，将使用基础检索")
    BGE_AVAILABLE = False

def get_rag_examples_task(question):
    """
    使用混合搜索 + BGE重排序检索任务示例（返回top-1）
    Mixed search with BGE reranking for task examples (returns top-1)
    """
    openai_client = OpenAI(
        base_url="https://yunwu.ai/v1",
        api_key="sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf"
    )
    client = MilvusClient(uri="http://10.195.196.211:19530", db_name="taskRAG")
    
    def emb_text(text):
        return openai_client.embeddings.create(
            input=text, model="text-embedding-3-small"
        ).data[0].embedding
    
    # 混合搜索：Task_dense向量检索 (召回更多候选，然后重排序)
    embedding = emb_text(question)
    
    res = client.search(
        collection_name="taskRAG_collection",
        anns_field="Task_dense",
        data=[embedding],
        limit=10,  # 召回10个候选
        search_params={"metric_type": "COSINE"},
        output_fields=["Task", "SubTasks", "Content"]
    )
    
    if not res or not res[0]:
        return "No relevant examples found."
    
    # 如果BGE可用，进行重排序
    if BGE_AVAILABLE and len(res[0]) > 1:
        try:
            # 基于Content字段重排序
            candidates = [item['entity']['Content'] for item in res[0]]
            query_pairs = [[question, cand] for cand in candidates]
            scores = bge_reranker.predict(query_pairs)
            
            # 取top-1
            top_idx = max(range(len(scores)), key=lambda i: scores[i])
            top_item = res[0][top_idx]
            score = scores[top_idx]
            
            # 格式化返回
            task = top_item['entity'].get('Task', '')
            subtasks = top_item['entity']['SubTasks']
            example = f"Task (Relevance: {score:.4f}): {task}\nDecomposition:\n{subtasks}"
            return example

        except Exception as e:
            print(f"⚠️ BGE重排序失败: {e}，使用原始结果")

    # 备用：返回原始top-1
    top_item = res[0][0]
    task = top_item['entity'].get('Task', '')
    subtasks = top_item['entity']['SubTasks']
    example = f"Task: {task}\nDecomposition:\n{subtasks}"
    return example


if __name__ == "__main__":
    # 测试任务RAG检索
    print("=" * 60)
    print("测试 get_rag_examples_task")
    print("=" * 60)
    try:
        task = "Extracting water bodies from Landsat-8 image."
        result = get_rag_examples_task(task)
        print(f"任务: {task}")
        print(f"✅ 检索结果:\n{result}\n")
    except Exception as e:
        print(f"❌ 错误: {e}\n")

    print("✅ 测试完成！")