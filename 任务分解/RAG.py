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
        api_key="sk-wRkSoTxmFWoovIFyZHPxQOoqI1cYBTnVr6nUwHHRKXCWm4ZZ"
    )
    client = MilvusClient(uri="http://localhost:19530", db_name="taskRAG")
    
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
            
            # 格式化返回（只返回1个例子）
            example = f"Example Solution (Relevance: {score:.4f}):\n{top_item['entity']['SubTasks']}"
            return example
            
        except Exception as e:
            print(f"⚠️ BGE重排序失败: {e}，使用原始结果")
    
    # 备用：返回原始top-1
    top_item = res[0][0]
    example = f"Example Solution:\n{top_item['entity']['SubTasks']}"
    return example

def get_rag_examples_tool(subtask):
    """
    使用混合搜索 + BGE重排序检索工具示例（返回top-1）
    Mixed search with BGE reranking for tool examples (returns top-1)
    """
    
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

    # 4、混合搜索参数设置（增加召回量用于重排序）
    # Content字段的dense向量检索
    search_param_1 = {
        "data": [emb_text(subtask)],
        "anns_field": "Content_dense",
        "param": {"nprobe": 10, "metric_type": "COSINE"},
        "limit": 10,  # 召回10个
    }
    # 工具名称的sparse检索
    search_param_2 = {
        "data": [subtask],
        "anns_field": "Tool_sparse",
        "param": {"drop_ratio_search": 0.2},
        "limit": 10
    }
    # Subtask字段的sparse检索
    search_param_3 = {
        "data": [subtask],
        "anns_field": "Subtask_sparse",
        "param": {"drop_ratio_search": 0.2},
        "limit": 10
    }

    # 创建搜索请求
    request_1 = AnnSearchRequest(**search_param_1)
    request_2 = AnnSearchRequest(**search_param_2)
    request_3 = AnnSearchRequest(**search_param_3)

    # RRF排名器
    RRFRanker = Function(
        name="rrf",
        input_field_names=[],
        function_type=FunctionType.RERANK,
        params={
            "reranker": "rrf",
            "k": 100
        }
    )

    # 执行混合搜索
    res = client.hybrid_search(
        collection_name="toolRAG_collection",
        reqs=[request_1, request_2, request_3],
        ranker=RRFRanker,
        limit=10,  # 召回10个候选
        output_fields=["Subtask", "Tool", "Tool_description", "Content"]
    )
    
    if not res or not res[0]:
        return "No relevant tool examples found."
    
    # 如果BGE可用，进行重排序
    if BGE_AVAILABLE and len(res[0]) > 1:
        try:
            # 基于Content字段重排序
            candidates = [item['entity']['Content'] for item in res[0]]
            query_pairs = [[subtask, cand] for cand in candidates]
            scores = bge_reranker.predict(query_pairs)
            
            # 取top-1
            top_idx = max(range(len(scores)), key=lambda i: scores[i])
            top_item = res[0][top_idx]
            score = scores[top_idx]
            entity = top_item['entity']
            
            # 格式化返回（只返回1个例子）
            example = (
                f"Tool: {entity['Tool']} (Relevance: {score:.4f})\n"
                f"Description: {entity['Tool_description']}\n"
                f"Application: {entity['Subtask']}"
            )
            return example
            
        except Exception as e:
            print(f"⚠️ BGE重排序失败: {e}，使用RRF结果")
    
    # 备用：返回RRF top-1
    top_item = res[0][0]
    entity = top_item['entity']
    example = (
        f"Tool: {entity['Tool']}\n"
        f"Description: {entity['Tool_description']}\n"
        f"Application: {entity['Subtask']}"
    )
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

    # 测试工具RAG检索
    print("=" * 60)
    print("测试 get_rag_examples_tool")
    print("=" * 60)
    try:
        subtask = "Use Raster calculator to calculate NDWI"
        result = get_rag_examples_tool(subtask)
        print(f"子任务: {subtask}")
        print(f"✅ 检索结果:\n{result}\n")
    except Exception as e:
        print(f"❌ 错误: {e}\n")

    print("✅ 测试完成！")