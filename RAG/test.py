from pymilvus import MilvusClient

# 1. 连接到 Milvus 服务
# 注意：如果是在宿主机上直接运行，地址应设为 "http://localhost:19530"
client = MilvusClient(
    uri="http://127.0.0.1:19530", 
    token="root:Milvus" # 如果配置了认证，需要提供用户名:密码
)

# 2. 列出所有集合 (知识库)
collections = client.list_collections()
print("当前 Milvus 中的知识库有：", collections)