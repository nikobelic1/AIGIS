# RAG模块集成说明

## 更新内容

已修改 `hierarchical_task_decomposition.py` 中的 `RAGModule` 类，使其直接调用 `RAG.py` 中已有的检索函数。

## 变更说明

### 之前
- RAGModule内部重复实现了RAG客户端初始化和检索逻辑
- 需要维护两套RAG代码

### 之后
- RAGModule直接导入并调用 `RAG.py` 中的函数
- 避免代码重复，提高维护效率

## 接口对应关系

### 任务RAG检索
- **调用函数**: `RAG.get_rag_examples_task(question)`
- **方法**: `RAGModule.retrieve_examples(question)`
- **说明**: 从taskRAG知识库检索相关任务示例

### 工具RAG检索
- **调用函数**: `RAG.get_rag_examples_tool(subtask)`
- **方法**: `RAGModule.retrieve_tool_examples(subtask)`
- **说明**: 从toolRAG知识库进行混合搜索，检索相关工具示例

## 依赖要求

### 必需
```bash
pip install pymilvus
```

### 可选（如需使用RAG）
- Milvus服务运行在 `http://localhost:19530`
- 已配置 `taskRAG` 和 `toolRAG` 数据库
- OpenAI API密钥已配置

## 使用示例

### 启用RAG的完整使用
```python
from hierarchical_task_decomposition import HierarchicalDecompositionSystem

# 当RAG可用时，系统会自动使用知识库增强
system = HierarchicalDecompositionSystem(use_model=True)
result = system.decompose("从Landsat-8中提取水体")
```

### 仅使用模拟测试（不需要RAG）
```python
from test_hierarchical_decomposition import MockHierarchicalDecompositionSystem

system = MockHierarchicalDecompositionSystem()
result = system.decompose("你的任务")
```

## 日志输出

### RAG可用时
```
✅ RAG模块已连接，使用知识库检索
✅ RAG任务检索成功
✅ RAG工具检索成功
```

### RAG不可用时
```
⚠️ RAG模块不可用（缺少依赖或知识库），将使用默认示例
   提示：如需启用RAG，请确保安装了pymilvus并配置了知识库
```

## 工作流程

```
用户输入任务
    ↓
检查RAG可用性
    ├─ 如果可用 → 调用RAG.get_rag_examples_task()
    └─ 如果不可用 → 使用默认示例
    ↓
进行任务分解
```

## 配置参数

RAG的配置仍在 `config.py` 中维护：

```python
RAG_CONFIG = {
    "openai_base_url": "https://yunwu.ai/v1",
    "openai_api_key": "...",
    "embedding_model": "text-embedding-3-small",
    "milvus_uri": "http://localhost:19530",
    "milvus_db_name": "taskRAG",
    "milvus_collection": "taskRAG_collection",
    "search_limit": 3,
}
```

## 优势

✅ **代码复用** - 直接使用现有的RAG实现  
✅ **易于维护** - RAG逻辑统一在RAG.py中  
✅ **灵活降级** - RAG不可用时自动使用默认示例  
✅ **清晰日志** - 明确的RAG状态提示  
✅ **向后兼容** - API不变，只改变了实现方式  

## 故障排除

### 问题1: RAG模块不可用，显示"缺少依赖"

**解决**:
```bash
pip install pymilvus openai
```

### 问题2: RAG模块不可用，显示"连接失败"

**原因**: Milvus服务未运行或地址不正确

**检查**:
```bash
# 查看Milvus是否运行
curl http://localhost:19530

# 检查配置
cat config.py | grep milvus_uri
```

### 问题3: RAG检索返回空结果

**原因**: 知识库中没有相关的记录

**处理**: 系统会自动使用默认示例，但搜索结果可能不够准确

## 后续优化

- [ ] 添加RAG检索结果缓存
- [ ] 支持自定义知识库路径
- [ ] 添加RAG检索统计信息
- [ ] 支持更多的RAG搜索策略

---

**更新日期**: 2026年1月27日  
**更新版本**: 1.0.1
