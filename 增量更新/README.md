# 人工反馈参数生成与知识库更新系统

## 📖 系统简介

这是一个基于人工反馈的参数生成与知识库增量更新系统，采用**简单工作流**设计，核心功能是数据流转和格式校验。

### 核心流程

```
生成参数 → 人工反馈 → 格式校验 → 知识库更新
```

1. **参数生成**：使用LLM根据子任务和工具自动生成参数
2. **人工反馈**：展示生成结果，允许人工修正
3. **格式校验**：验证数据格式是否符合Milvus知识库要求
4. **知识库更新**：将校验通过的数据插入到Milvus向量数据库

---

## 📁 文件结构

```
增量更新/
├── config.py                      # 配置文件（模型、Milvus、数据路径等）
├── data_validator.py              # 数据格式校验模块
├── milvus_updater.py              # Milvus知识库更新模块
├── human_feedback_workflow.py     # 主工作流程序（交互式）
├── batch_processing.py            # 批量处理脚本
├── README.md                      # 本文档
├── example_tasks.json             # 示例任务数据
└── outputs/                       # 输出目录（自动创建）
    ├── human_feedback_*.json      # 人工反馈结果
    └── batch_results_*.json       # 批量处理结果
```

---

## 🔧 配置说明

### 1. 编辑 `config.py`

```python
# 模型配置
MODEL_CONFIG = {
    "model_path": "/path/to/your/llm/model",  # ← 修改为你的LLM路径
    "device": 1,  # GPU设备号
    ...
}

# Milvus配置
MILVUS_CONFIG = {
    "uri": "http://localhost:19530",
    "db_name": "exampleRAG",
    "collection_name": "exampleRAG_collection",
}

# OpenAI Embedding配置（用于生成向量）
OPENAI_CONFIG = {
    "base_url": "https://yunwu.ai/v1",
    "api_key": "your-api-key",  # ← 修改为你的API Key
    ...
}

# 工具库路径
DATA_CONFIG = {
    "tools_library_path": "/path/to/qgis_tools_simplified_native_qgis.json",  # ← 修改路径
    ...
}
```

---

## 🚀 使用方法

### 方式1：交互式模式（推荐首次使用）

```bash
cd 大论文实验补齐/增量更新
python human_feedback_workflow.py
```

**交互流程**：
1. 输入子任务描述和工具名称
2. LLM自动生成参数
3. 预览生成的参数
4. 选择是否修改（y/n）
   - 如果修改：输入修正后的JSON参数
   - 如果接受：直接使用生成的参数
5. 输入参数说明（Reason）
6. 自动进行格式校验
7. 询问是否保存到知识库（y/n）
8. 完成！

**示例**：
```
请输入以下信息：
子任务描述: 过滤坡度在9到30度之间的区域
工具名称: Raster calculator

🤖 开始生成参数...
📝 生成的参数:
{
  "LAYERS": ["path/to/slope.tif"],
  "EXPRESSION": "(\"slope@1\" >= 9) AND (\"slope@1\" <= 30)",
  "OUTPUT": ["path/to/output.tif"]
}

是否需要修改？(y/n): n
请输入参数说明（Reason）: 表达式过滤坡度值在9到30度之间的区域
是否保存到知识库？(y/n): y

✅ 知识库更新成功！
```

---

### 方式2：批量处理模式

适用于已有人工标注的参数数据，需要批量导入知识库。

#### 准备输入文件

创建 JSON 文件（如 `tasks.json`），格式：

```json
[
  {
    "Subtask": "过滤坡度在9到30度之间的区域",
    "Tool": "Raster calculator",
    "Tool_description": "QGIS中的栅格计算器...",
    "Parameters": {
      "LAYERS": ["path/to/slope.tif"],
      "EXPRESSION": "(\"slope@1\" >= 9) AND (\"slope@1\" <= 30)",
      "OUTPUT": ["path/to/output.tif"]
    },
    "Reason": "表达式过滤坡度值在9到30度之间的区域。"
  },
  {
    "Subtask": "过滤东向坡面的区域",
    "Tool": "Raster calculator",
    ...
  }
]
```

#### 运行批量处理

```bash
# 批量处理并保存到知识库
python batch_processing.py tasks.json

# 仅验证格式，不保存到知识库
python batch_processing.py tasks.json --no-kb
```

**输出**：
- 控制台显示处理进度和统计
- 结果保存到 `outputs/batch_results_YYYYMMDD_HHMMSS.json`

---

## 📊 数据格式要求

### 必需字段

| 字段 | 类型 | 最大长度 | 说明 |
|------|------|----------|------|
| `Subtask` | string | 1000 | 子任务描述 |
| `Tool` | string | 1000 | 工具名称（必须在工具库中存在） |
| `Tool_description` | string | 1000 | 工具描述 |
| `Parameters` | dict/string | 5000 | 参数（JSON对象或字符串） |
| `Reason` | string | 5000 | 参数说明/原因 |

### 自动处理

- **超长字段**：自动截断到最大长度
- **Parameters格式**：dict会自动转为JSON字符串
- **向量生成**：自动生成 `Subtask_dense` 和 `Tool_description_dense` 向量
- **稀疏向量**：`Subtask_sparse`、`Tool_sparse`、`Tool_description_sparse` 由Milvus的BM25函数自动生成

---

## 🔍 核心模块说明

### 1. `data_validator.py` - 数据校验

```python
from data_validator import validate_and_fix

is_valid, fixed_data, message = validate_and_fix(doc_data)
```

功能：
- 验证必需字段是否存在
- 检查字段类型是否正确
- 验证字段长度是否超限
- **自动修复**：截断超长字段

### 2. `milvus_updater.py` - 知识库更新

```python
from milvus_updater import MilvusUpdater

updater = MilvusUpdater()
success = updater.insert_document(doc_data)  # 插入单个文档
result = updater.insert_batch(doc_list)      # 批量插入
```

功能：
- 连接Milvus数据库
- 生成OpenAI向量嵌入
- 插入数据到 `exampleRAG_collection`

### 3. `human_feedback_workflow.py` - 主工作流

核心类：`ParameterGeneratorWorkflow`

方法：
- `generate_parameters(subtask, tool_name)`：生成参数
- `get_human_feedback(subtask, tool_name, params)`：获取人工反馈
- `run_workflow(subtask, tool_name, save_to_kb)`：运行完整流程

---

## 🛠️ 依赖安装

```bash
pip install pymilvus openai transformers torch
```

**注意**：需要确保以下服务可用：
- Milvus服务器（默认 `http://localhost:19530`）
- OpenAI API或兼容服务（用于生成向量嵌入）
- GPU（用于运行LLM）

---

## 📝 日志

所有操作都会记录到日志文件：

- `human_feedback_workflow.log` - 交互式工作流日志
- `batch_processing.log` - 批量处理日志

---

## ⚠️ 注意事项

1. **工具名称必须与工具库匹配**：系统会从 `qgis_tools_simplified_native_qgis.json` 中查找工具定义
2. **Parameters格式**：生成的参数必须符合工具的参数格式定义
3. **Milvus连接**：首次使用前确保Milvus服务正常运行且集合已创建
4. **向量嵌入**：需要有效的OpenAI API密钥，用于生成文本向量
5. **GPU内存**：LLM推理需要GPU，确保显存充足

---

## 🎯 典型使用场景

### 场景1：快速验证单个参数

```bash
python human_feedback_workflow.py
# 输入任务信息 → 查看生成结果 → 接受或修改 → 保存到知识库
```

### 场景2：批量导入人工标注数据

```bash
# 准备好 tasks.json 文件
python batch_processing.py tasks.json
```

### 场景3：仅验证格式不更新知识库

```bash
python batch_processing.py tasks.json --no-kb
```

---

## 📞 问题排查

### 问题1：Milvus连接失败

**解决**：
```bash
# 检查Milvus服务状态
docker ps | grep milvus

# 检查集合是否存在
python -c "from pymilvus import MilvusClient; client = MilvusClient(uri='http://localhost:19530', db_name='exampleRAG'); print(client.list_collections())"
```

### 问题2：OpenAI API调用失败

**检查**：
- API密钥是否正确
- base_url是否可访问
- 网络连接是否正常

### 问题3：LLM加载失败

**检查**：
- 模型路径是否正确
- GPU显存是否充足
- CUDA是否正常安装

---

## 📄 许可证

内部使用

---

## 👥 作者

wzy - 2026年2月

---

## 🔄 版本历史

- **v1.0** (2026-02-09): 初始版本
  - 交互式参数生成工作流
  - 批量处理功能
  - 数据校验和自动修复
  - Milvus知识库更新
