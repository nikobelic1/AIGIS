from pymilvus import MilvusClient, AnnSearchRequest, Function, FunctionType
from openai import OpenAI

def get_rag_examples_task(question):
    """使用全局client的RAG检索"""
    openai_client = OpenAI(
        base_url="https://yunwu.ai/v1",
        api_key="sk-wRkSoTxmFWoovIFyZHPxQOoqI1cYBTnVr6nUwHHRKXCWm4ZZ"
    )
    client = MilvusClient(uri="http://localhost:19530", db_name="taskRAG")
    
    embedding = openai_client.embeddings.create(
        input=question, model="text-embedding-3-small"
    ).data[0].embedding
    
    res = client.search(
        collection_name="taskRAG_collection",
        anns_field="Task_dense",
        data=[embedding],
        limit=3,
        search_params={"metric_type": "COSINE"},
        output_fields=["Task", "SubTasks"]
    )
 
    examples = []
    for item in res[0]:
        examples.append(f"Example Solution: {item['entity']['SubTasks']}")
    return "\n\n".join(examples)

def get_rag_examples_tool(subtask):
    """使用混合搜索检索相关工具例子"""
    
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

    # 4、混合搜索参数设置
    # 基本 ANN 搜索请求（语义相似性）
    search_param_1 = {
        "data": [emb_text(subtask)],
        "anns_field": "Subtask_dense",
        "param": {"nprobe": 10, "metric_type": "COSINE"},
        "limit": 3,
    }
    # 全文搜索请求 - 工具名称
    search_param_2 = {
        "data": [subtask],
        "anns_field": "Tool_sparse",
        "param": {"drop_ratio_search": 0.2},
        "limit": 3
    }
    # 基本 ANN 搜索请求（语义相似性）
    search_param_3 = {
        "data": [emb_text(subtask)],
        "anns_field": "Tool_description_dense",
        "param": {"nprobe": 10, "metric_type": "COSINE"},
        "limit": 3,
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
        limit=3,
        output_fields=["Subtask", "Tool", "Tool_description"]
    )

    # 格式化检索结果
    examples = []
    for item in res[0]:
        entity = item['entity']
        example = f"Subtask: {entity['Subtask']}\nTool: {entity['Tool']}\nDescription: {entity['Tool_description']}\n"
        examples.append(example)
    
    return "\n\n".join(examples)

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