# GIS Tool Selection Evaluator-Optimizer Design

## Overview

基于 LangGraph Evaluator-Optimizer 模式的 GIS 工具智能选择系统，针对微调模型工具幻觉问题，构建"生成→评估→反馈→重新生成"迭代机制。

## File Structure

```
工具选择/
├── config.py                  # 模型路径、RAG参数、阈值、Prompt模板
├── rag.py                     # RAG检索（复用 toolRAG 逻辑）
└── tool_selection_system.py   # LangGraph 主系统 + 批量评测入口
```

## State Definition

```python
class ToolSelectionState(TypedDict):
    subtask: str                 # 输入子任务
    rag_examples: str            # RAG检索到的参考示例
    generated_tool: str          # 当前生成的工具名
    tool_description: str        # 工具描述（从RAG或工具列表获取）
    d_scores: Dict[str, float]   # {"d1": x, "d2": x, "d3": x}
    s_match: float               # (d1+d2+d3)/3
    s_valid: int                 # 精确名称匹配结果 0或1
    passed: bool                 # (s_match>=0.8) AND (s_valid==1)
    feedback: str                # 评估失败时的反馈指令
    iteration: int               # 当前迭代次数（上限3）
    final_tool: Optional[str]    # 最终输出工具名
```

## LangGraph Graph Structure

```
[START]
   │
   ▼
tool_generator  ◄─────────────────────────┐
   │                                       │
   ▼                                       │
evaluator                                  │
   │                                       │
   ▼                                       │
should_continue ──passed=False, iter<3──►─┘
   │
   ▼ passed=True OR iter>=3
finalize
   │
   ▼
[END]
```

## Node Definitions

### tool_generator
- 首次调用：RAG检索(hybrid search + BGE rerank) → 微调模型生成工具
- 后续调用：将 `feedback` 追加到 prompt → 模型重新生成
- 输出：更新 `generated_tool`，`iteration += 1`

### evaluator
- **阶段1（适配性）**：微调模型对 (subtask, tool, tool_description) 打 D1/D2/D3 三维分
  - D1：功能匹配度
  - D2：数据类型适配性  
  - D3：操作合理性
  - `s_match = (d1+d2+d3)/3`
- **阶段2（可用性）**：加载 `qgis_tools_simplified.json`（321个工具），精确匹配 `generated_tool`，返回 `s_valid`
- 生成 feedback（按失败原因分类）
- 输出：更新 `d_scores`, `s_match`, `s_valid`, `passed`, `feedback`

### should_continue（条件边函数）
```python
def should_continue(state) -> Literal["tool_generator", "finalize"]:
    if state["passed"] or state["iteration"] >= 3:
        return "finalize"
    return "tool_generator"
```

### finalize
- 写入 `final_tool = generated_tool`
- 记录最终迭代次数

## Feedback Generation Rules

| 失败原因 | 反馈模板 |
|---------|---------|
| D1 < 0.8 | "工具功能与子任务需求不匹配，请重新选择具有[从subtask推断的功能]的工具" |
| D2 < 0.8 | "工具处理的数据类型不匹配，当前任务输入为[栅格/矢量]数据，请选择支持该数据类型的工具" |
| D3 < 0.8 | "工具应用场景不合理，当前任务属于[地形分析/空间查询/网络分析]场景，请选择该领域的专用工具" |
| S_valid=0 | "返回的工具名不存在于QGIS工具列表，请重新生成有效的工具名" |

多个失败原因时合并为一条 feedback。

## Batch Evaluation Entry

`run_batch_evaluation(test_file, output_file)` 读取 `test_unified.json`，对每条记录运行完整 pipeline，输出结果含：
- `Subtask`
- `final_tool`
- `iterations`（实际迭代次数）
- `passed`（是否通过评估）

## Key Parameters

| 参数 | 值 |
|------|----|
| `S_match` 阈值 | 0.8 |
| 最大迭代次数 | 3 |
| 模型路径 | `/mnt/data/Model/Meta-Llama-3.1-8B-Instruct` |
| LoRA路径 | `/mnt/data/Model/Finetuning/llama-3-checkpoint-1600` |
| GPU设备 | cuda:2 |
| 工具列表文件 | `../model/parameter/data/qgis_tools_simplified.json` |
| Milvus DB | `toolRAG` |
