# 🚀 LangGraph多智能体系统 - 快速参考

## ⚡ 一分钟快速开始

```bash
# 1. 安装依赖
cd /home/wzy/大论文实验补齐/AIGIS_System
pip install -r requirements_langgraph.txt

# 2. 运行测试
python test_langgraph_system.py

# 3. 使用系统
python start_langgraph_system.py --task "分析城市人口密度并生成热力图"
```

## 📁 核心文件（必读）

| 文件 | 用途 | 优先级 |
|------|------|--------|
| [README_LANGGRAPH.md](README_LANGGRAPH.md) | 系统文档 | ⭐⭐⭐ |
| [langgraph_multi_agent_system.py](langgraph_multi_agent_system.py) | 核心代码 | ⭐⭐⭐ |
| [ARCHITECTURE_COMPARISON.md](ARCHITECTURE_COMPARISON.md) | 架构对比 | ⭐⭐ |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | 项目总结 | ⭐⭐ |

## 🎯 三个智能体

```
Agent 1: 一级分解 → Agent 2: 评估可分性 → Agent 3: 二级分解
   ↓                      ↓                       ↓
Evaluator-Optimizer    判断逻辑              Evaluator-Optimizer
```

## 🔧 两个RAG工具

```python
rag_retrieve_task_examples(question)  # 检索任务示例
rag_retrieve_tool_examples(subtask)   # 检索工具示例
```

## 📊 工作流程

```
输入任务 
  ↓
Supervisor (监管者)
  ↓
Agent 1 (一级分解 + RAG工具)
  ↓
Agent 2 (评估：需要二级分解？)
  ├─ 是 → Agent 3 (二级分解 + RAG工具)
  └─ 否 → 直接整合结果
  ↓
输出完整任务树
```

## 💻 Python API

```python
from langgraph_multi_agent_system import run_multi_agent_decomposition

result = run_multi_agent_decomposition("你的GIS任务")

# 结果包含：
# result["level1_subtasks"]  - 一级子任务
# result["level2_subtasks"]  - 二级子任务
# result["evaluation"]       - 评估结果
```

## 🔍 配置要点

```python
# config.py

MODEL_CONFIG = {
    "model_path": "/path/to/base/model",  # ← 修改这里
    "lora_path": "/path/to/lora",         # ← 修改这里
    "device": 1,
}

RAG_CONFIG = {
    "milvus_uri": "http://localhost:19530",
    "openai_api_key": "your-key",         # ← 修改这里
}

DECOMPOSITION_CONFIG = {
    "optimization_target_score": 0.65,    # 优化阈值
}
```

## 🎨 生成架构图

```bash
pip install graphviz
python generate_diagrams.py
# 输出: langgraph_architecture.png
```

## 🐛 调试技巧

```bash
# 查看日志
tail -f langgraph_multi_agent.log

# 详细模式
python start_langgraph_system.py --task "..." --verbose

# 单元测试某个智能体
python -c "from langgraph_multi_agent_system import level1_decompose_agent; ..."
```

## 📈 性能优化

```python
# 1. 降低优化阈值（减少优化迭代）
DECOMPOSITION_CONFIG["optimization_target_score"] = 0.6

# 2. 调整模型参数（提高生成速度）
MODEL_CONFIG["torch_dtype"] = "float16"

# 3. 限制子任务数量
DECOMPOSITION_CONFIG["max_subtasks_per_level"] = 3
```

## ❓ 常见问题速查

| 问题 | 解决方案 |
|------|---------|
| 模型加载失败 | 检查config.py路径配置 |
| RAG检索失败 | 确认Milvus服务运行 |
| 显存不足 | 降低batch_size或使用float16 |
| JSON解析错误 | 增加max_new_tokens |

## 📞 获取帮助

1. 查看日志: `langgraph_multi_agent.log`
2. 阅读文档: [README_LANGGRAPH.md](README_LANGGRAPH.md)
3. 运行测试: `python test_langgraph_system.py`
4. 检查配置: `cat config.py`

## 🎓 学习路径

```
初学者: README → 运行测试 → 修改配置
进阶者: 架构对比 → 代码研读 → 添加节点
研究者: 理论基础 → 性能分析 → 论文撰写
```

## 📦 依赖包清单

```
langgraph>=0.2.0       # 核心框架
langchain>=0.1.0       # LangChain
torch>=2.0.0           # PyTorch
transformers>=4.40.0   # Transformers
peft>=0.7.0            # LoRA
pymilvus>=2.3.0        # Milvus
openai>=1.0.0          # OpenAI API
```

## 🎯 论文写作提示

- **第二章**: 展示Supervisor架构图
- **方法部分**: 说明Evaluator-Optimizer模式
- **实验部分**: 对比新旧系统性能
- **创新点**: RAG工具化、多智能体协作

## 🔗 快速链接

- [系统文档](README_LANGGRAPH.md)
- [架构对比](ARCHITECTURE_COMPARISON.md)
- [文档索引](DOCUMENTATION_INDEX.md)
- [项目总结](PROJECT_SUMMARY.md)

---

**提示**: 从[README_LANGGRAPH.md](README_LANGGRAPH.md)开始阅读！

**创建日期**: 2026-01-28
**版本**: v2.0.0
**状态**: ✅ 可用
