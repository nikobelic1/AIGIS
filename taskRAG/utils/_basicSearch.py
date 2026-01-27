## 近似最近邻搜索

from pymilvus import MilvusClient, DataType, Function, FunctionType
from openai import OpenAI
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

# 4、ANN搜索
# 近似近邻（ANN）搜索以记录向量嵌入排序顺序的索引文件为基础
# 根据接收到的搜索请求中携带的查询向量查找向量嵌入子集，将查询向量与子群中的向量进行比较，并返回最相似的结果
question = "Identifying crop types using multispectral images"
res = client.search(
    collection_name="taskRAG_collection",
    anns_field="Content_dense",
    data=[emb_text(question)],
    limit=3,
    search_params={"metric_type": "COSINE"},
    output_fields=["Task", "Content"]
)

print(f"res:{res}")
# retrieved_lines_with_distances = [
#     (res["entity"]["Task"], res["entity"]["Content"]) for res in res[0]
# ]
# print(json.dumps(retrieved_lines_with_distances, indent=4, ensure_ascii=False))