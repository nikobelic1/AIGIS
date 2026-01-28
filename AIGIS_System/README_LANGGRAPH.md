# LangGraph多智能体任务分解系统

## 📋 系统架构

本系统采用 **LangGraph Supervisor模式** 构建多智能体协作系统，用于GIS任务的分层分解。

### 核心设计理念

1. **RAG作为工具**：将RAG检索功能封装为LangChain工具，而非直接集成到智能体中
2. **监管者模式**：使用Supervisor协调多个专门化智能体的工作流
3. **Evaluator-Optimizer模式**：在任务分解节点采用评估-优化循环，确保结果质量

## 🤖 智能体架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        Supervisor                            │
│                    (监管者智能体)                             │
│                  协调工作流和路由决策                          │
└────────────┬────────────────────────────────────────────────┘
             │
             ├──────────────────────────────────────────────┐
             │                                              │
             ▼                                              ▼
┌────────────────────────┐                    ┌────────────────────────┐
│   Agent 1: 一级分解     │                    │   Agent 2: 粒度评估     │
│  (Evaluator-Optimizer) │◄───────────────────│   (Model-based)        │
│                        │                    │                        │
│  • 调用RAG工具          │                    │  • 使用模型评估粒度     │
│  • 使用本地模型分解     │                    │  • 判断是否需要二级拆分  │
│  • Evaluator评估质量    │                    │  • 标记可分解任务       │
│  • Optimizer优化结果    │                    │                        │
└────────────┬───────────┘                    └───────────┬────────────┘
             │                                            │
             │                                            ▼
             │                              ┌────────────────────────┐
             │                              │   Agent 3: 二级分解     │
             │                              │  (Evaluator-Optimizer) │
             │                              │                        │
             │                              │  • 对可分任务进行拆分    │
             │                              │  • 调用RAG工具          │
             │                              │  • Evaluator评估        │
             │                              │  • Optimizer优化        │
             │                              └───────────┬────────────┘
             │                                          │
             └──────────────────────────────────────────┤
                                                        ▼
                                            ┌────────────────────┐
                                            │   Finalize         │
                                            │   整合最终结果      │
                                            └────────────────────┘
```

### 智能体详细说明

#### 1. 智能体1: 一级任务分解 (Level 1 Decomposer)

**职责**：将原始GIS任务分解为2-5个一级子任务

**工作流程**（Evaluator-Optimizer模式）：

```python
输入: 原始任务描述
  ↓
步骤1: 调用 rag_retrieve_task_examples 工具检索相关示例
  ↓
步骤2: 使用本地微调模型生成一级任务分解
  ↓
步骤3: 解析JSON格式的分解结果
  ↓
步骤4: Evaluator - 评估准确性和完整性 (0-1分数)
  ↓
步骤5: Optimizer - 如果分数 < 0.65，执行优化循环
  ↓
输出: 一级子任务列表 + 评估分数
```

**评估维度**：
- 准确性：子任务是否正确理解原始任务
- 完整性：是否覆盖了原始任务的所有方面
- 独立性：子任务之间的独立性

#### 2. 智能体2: 细粒度评估 (Granularity Evaluator)

**职责**:使用模型评估每个一级子任务是否需要进一步拆分

**工作流程**：

```python
输入: 一级子任务列表 + 原始任务
  ↓
步骤1: 构建粒度评估提示词
  ↓
步骤2: 调用本地微调模型进行评估
  ↓
步骤3: 解析JSON格式的评估结果
  ↓
步骤4: 提取needs_decomposition=true的任务
  ↓
输出: 需要二级分解的任务列表 + 评估理由
```

**评估维度**（模型智能判断）：
- 任务复杂度：简单原子任务（如"加载shapefile"）不需要拆分
- 步骤数量：包含多个操作步骤的任务需要拆分
- 逻辑关系：包含连接词（and/or/then）的任务通常需要拆分
- 作用域范围：过于宽泛的任务需要细化

**输出格式**：
```json
{
  "evaluations": [
    {
      "task_id": "task_1",
      "description": "...",
      "needs_decomposition": true,
      "reason": "包含多个操作步骤，需要进一步细化",
      "confidence": 0.85
    }
  ]
}
```

#### 3. 智能体3: 二级任务分解 (Level 2 Decomposer)

**职责**：对需要进一步分解的一级子任务进行二级拆分

**工作流程**（Evaluator-Optimizer模式）：

```python
输入: 可分解的一级子任务列表
  ↓
For each 可分解任务:
  ├─ 步骤1: 调用 rag_retrieve_task_examples 工具
  ├─ 步骤2: 使用本地模型生成二级分解
  ├─ 步骤3: 解析JSON结果
  ├─ 步骤4: Evaluator - 评估质量
  └─ 步骤5: Optimizer - 必要时优化
  ↓
输出: 二级子任务字典 {task_id: [子任务列表]}
```

#### 4. Supervisor (监管者)

**职责**：协调三个智能体的执行顺序和工作流

**路由逻辑**：

```python
开始
  ↓
Supervisor → Agent 1 (一级分解)
  ↓
Agent 1 完成 → Supervisor → Agent 2 (细粒度评估)
  ↓
Agent 2 评估:
  ├─ 无需二级分解 → Finalize
  └─ 需要二级分解 → Agent 3
       ↓
     Agent 3 完成 → Finalize
```

## 🔧 RAG工具定义

### 工具1: rag_retrieve_task_examples

```python
@tool
def rag_retrieve_task_examples(question: str) -> str:
    """从任务知识库检索相关示例"""
```

**用途**：为任务分解提供参考示例
**调用时机**：智能体1和智能体3在生成分解结果前

### 工具2: rag_retrieve_tool_examples

```python
@tool
def rag_retrieve_tool_examples(subtask: str) -> str:
    """从工具知识库检索相关工具"""
```

**用途**：为子任务推荐合适的GIS工具
**调用时机**：（可选）在任务分解后为每个子任务推荐工具

## 📊 状态管理

系统使用 `AgentState` TypedDict 管理状态：

```python
class AgentState(TypedDict):
    messages: List              # 消息历史
    original_task: str          # 原始任务
    level1_subtasks: List[Dict] # 一级子任务
    level2_subtasks: Dict       # 二级子任务
    evaluation_results: Dict    # 评估结果
    next_agent: str             # 下一个智能体
    final_result: Optional[Dict]# 最终结果
    iteration_count: int        # 迭代计数
```

## 🚀 使用方法

### 1. 安装依赖

```bash
pip install -r requirements_langgraph.txt
```

### 2. 配置环境

编辑 `config.py`：

```python
MODEL_CONFIG = {
    "model_path": "/path/to/your/base/model",
    "lora_path": "/path/to/your/lora/adapter",
    "device": 0,  # GPU编号
    "torch_dtype": "bfloat16",
}

RAG_CONFIG = {
    "milvus_uri": "http://localhost:19530",
    "openai_api_key": "your-api-key",
    # ...
}
```

### 3. 运行系统

```python
from langgraph_multi_agent_system import run_multi_agent_decomposition

# 执行任务分解
task = "分析某城市的人口密度分布并生成热力图"
result = run_multi_agent_decomposition(task)

print(result)
```

### 4. 运行测试

```bash
python test_langgraph_system.py
```

## 📁 文件结构

```
AIGIS_System/
├── langgraph_multi_agent_system.py    # 主系统文件
├── config.py                          # 配置文件
├── RAG.py                            # RAG检索函数
├── test_langgraph_system.py          # 测试脚本
├── requirements_langgraph.txt        # 依赖包
└── README_LANGGRAPH.md               # 本文档
```

## 🎯 优势特点

### 1. 模块化设计
- 每个智能体职责单一，易于维护和扩展
- RAG作为工具，可随时启用/禁用

### 2. Evaluator-Optimizer模式
- 自动评估分解质量
- 低质量结果自动优化
- 可配置评分阈值

### 3. 灵活的工作流
- Supervisor动态路由
- 支持跳过二级分解（简单任务）
- 状态持久化，便于调试

### 4. 本地模型 + RAG
- 使用微调的本地模型保证质量
- RAG提供领域知识支持
- 降低API调用成本

## 📈 性能优化

### 显存管理
- 每次生成后清理GPU缓存
- 使用 `torch.cuda.empty_cache()`
- 支持混合精度（bfloat16）

### 并发优化
- RAG工具调用异步化（可选）
- 批量处理二级分解任务

## 🔍 调试和日志

系统提供详细的日志输出：

```
🤖 智能体1: 一级任务分解 (Evaluator-Optimizer)
📚 调用RAG工具检索任务示例...
✅ RAG任务检索成功: 1234 字符
🔄 使用本地模型进行一级任务分解...
📝 模型输出: {...}
✅ 成功解析出 3 个一级子任务
📊 Evaluator: 评估一级任务的准确性和完整性...
📈 评估分数: 0.75
```

## 🔗 参考资料

- [LangGraph Multi-Agent Patterns](https://github.langchain.ac.cn/langgraph/concepts/multi_agent/#network)
- [LangGraph Evaluator-Optimizer](https://docs.langchain.com/oss/python/langgraph/workflows-agents#evaluator-optimizer)
- [LangGraph官方文档](https://langchain-ai.github.io/langgraph/)

## 📝 后续改进方向

1. **人工介入循环**：在关键决策点加入人工审核
2. **工具推荐**：为每个子任务自动推荐GIS工具
3. **并行执行**：二级分解任务并行处理
4. **持久化存储**：将中间结果保存到数据库
5. **可视化界面**：开发Web界面展示分解过程

## 📄 许可证

MIT License

## 👥 贡献者

- 主要开发：[您的名字]
- 指导：[导师名字]

---

**最后更新时间**: 2026年1月28日
