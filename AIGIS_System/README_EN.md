# LangGraph Multi-Agent Task Decomposition System
# 基于LangGraph的多智能体任务分解系统

## 🚀 Quick Start

### Installation
```bash
pip install -r requirements_langgraph.txt
```

### Configuration
Edit `config.py`:
```python
MODEL_CONFIG = {
    "model_path": "/path/to/your/model",
    "lora_path": "/path/to/your/lora",
    "device": 1,
}
```

### Usage
```bash
# Run tests
python test_langgraph_system.py

# Quick start
python start_langgraph_system.py --task "Your GIS task description"

# Or use Python API
python -c "from langgraph_multi_agent_system import run_multi_agent_decomposition; \
result = run_multi_agent_decomposition('Analyze urban population density'); \
print(result)"
```

## 📚 System Architecture

```
Supervisor (监管者)
    ↓
Agent 1: Level-1 Decomposition (Evaluator-Optimizer)
    ↓
Agent 2: Granularity Evaluation
    ↓
Agent 3: Level-2 Decomposition (Evaluator-Optimizer)
    ↓
Finalize Results
```

## 🔧 Core Features

1. **RAG as Tools** - 使用LangChain工具封装RAG
2. **Supervisor Pattern** - 监管者模式协调工作流
3. **Evaluator-Optimizer** - 自动评估和优化循环
4. **State Management** - TypedDict类型安全的状态管理

## 📁 Core Files

- `langgraph_multi_agent_system.py` - Main system (主系统)
- `start_langgraph_system.py` - Quick start script (启动脚本)
- `test_langgraph_system.py` - Test suite (测试套件)
- `config.py` - Configuration (配置文件)
- `RAG.py` - RAG retrieval functions (RAG检索函数)

## 📖 Documentation

See [README_LANGGRAPH.md](README_LANGGRAPH.md) for detailed documentation.
详细文档请查看 [README_LANGGRAPH.md](README_LANGGRAPH.md)

---

**Version**: 2.0.0  
**Date**: 2026-01-28  
**Language**: English (code) + Chinese (comments)
