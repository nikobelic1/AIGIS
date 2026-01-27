# 多智能体分层任务拆解系统

## 系统概述

这是一个基于微调LLM和RAG的多智能体系统，用于将复杂的GIS任务分解为多层级的子任务。系统通过**任务分解 → 质量评估 → 自动优化**的流程，实现高质量的任务拆解。

### 核心特性

- ✅ **多智能体协作**: 分解、评估、优化智能体协同工作
- ✅ **多层级递归分解**: 支持二级、三级等多层任务分解
- ✅ **质量保证机制**: 自动评估分解结果，识别需要优化的部分
- ✅ **RAG增强**: 结合知识库提升分解的准确性
- ✅ **简洁高效**: 避免过度复杂化，保持系统的可维护性
- ✅ **模拟测试**: 支持不加载GPU模型的快速测试

---

## 系统架构

### 核心模块

```
┌─────────────────────────────────────────────────────────┐
│     HierarchicalDecompositionSystem (协调器)             │
└────┬────────────────────────────────────────────────────┘
     │
     ├─→ RAGModule (知识库检索)
     │    └─ 从Milvus数据库检索相关示例
     │
     ├─→ ModelManager (模型管理)
     │    ├─ 加载微调的Phi-3模型
     │    ├─ 管理显存和GPU
     │    └─ 生成文本响应
     │
     ├─→ TaskDecomposer (任务分解)
     │    ├─ decompose_level1(): 一级分解
     │    └─ decompose_level2(): 二级分解
     │
     ├─→ Evaluator (质量评估)
     │    └─ evaluate(): 评估分解质量
     │
     └─→ Optimizer (结果优化)
          └─ optimize(): 优化分解方案
```

### 工作流程

```
用户输入任务
    ↓
[一级分解] TaskDecomposer.decompose_level1()
    ├─ 调用RAG检索相关示例
    ├─ 使用微调模型生成分解
    └─ 解析JSON结果
    ↓
[质量评估] Evaluator.evaluate()
    ├─ 计算完整性、逻辑性、粒度评分
    ├─ 识别需要进一步分解的子任务
    └─ 返回总体评分
    ↓
[判断分支]
    ├─ 如果评分 < 0.7 或有需要进一步分解的子任务
    │  ↓
    │  [二级分解] TaskDecomposer.decompose_level2()
    │    ├─ 对每个复杂子任务进行进一步分解
    │    └─ 生成操作步骤级的子任务
    │
    └─ 如果评分 < 0.85
       ↓
       [优化处理] Optimizer.optimize()
         ├─ 基于评估反馈重新优化
         └─ 改进任务描述和逻辑关系
    ↓
[输出结果]
    ├─ JSON格式的分解结果
    ├─ 多层级子任务结构
    ├─ 质量评估指标
    └─ 优化建议
```

---

## 快速开始

### 1. 模拟测试（推荐先从这里开始）

```bash
# 运行模拟测试 - 不需要GPU
python test_hierarchical_decomposition.py

# 或运行示例
python example_usage.py 1
```

**优点**:
- 无需GPU
- 无需加载模型
- 快速验证系统架构
- 输出一致的测试结果

### 2. 真实模型测试

```bash
# 运行真实模型测试 - 需要GPU和模型文件
python test_hierarchical_decomposition.py --real

# 或运行示例
python example_usage.py 2
```

**要求**:
- NVIDIA GPU
- Phi-3模型文件
- LoRA微调权重
- 充足的显存（建议 >= 16GB）

### 3. 自定义任务处理

```python
from hierarchical_task_decomposition import HierarchicalDecompositionSystem

# 创建系统（使用模拟模式）
from test_hierarchical_decomposition import MockHierarchicalDecompositionSystem
system = MockHierarchicalDecompositionSystem()

# 输入任务
task = "从Landsat-8遥感影像中提取水体特征"

# 执行分解
result = system.decompose(task)

# 格式化输出
print(system.format_output(result))
```

---

## 配置说明

编辑 `config.py` 可以自定义系统配置:

```python
# 模型配置
MODEL_CONFIG = {
    "model_path": "/path/to/model",
    "lora_path": "/path/to/lora",
    "device": 0,  # GPU设备号
}

# 任务拆解配置
DECOMPOSITION_CONFIG = {
    "max_level": 3,  # 最大拆解层级
    "max_subtasks_per_level": 5,  # 每层最多子任务数
    "need_decompose_threshold": 0.7,  # 需要进一步分解的阈值
    "max_retry": 3,  # 最大重试次数
}
```

---

## 输出格式

系统返回结构化的JSON结果:

```json
{
  "main_task": "从Landsat-8遥感影像中提取水体特征",
  "timestamp": "2024-01-27T10:30:45.123456",
  
  "level1_subtasks": [
    {
      "id": 1,
      "description": "加载Landsat-8遥感影像数据"
    },
    {
      "id": 2,
      "description": "进行水体指数计算（NDWI）"
    }
  ],
  
  "level2_subtasks": {
    "0": [
      {"id": 1, "description": "检查文件路径和数据格式"},
      {"id": 2, "description": "使用Rasterio库加载遥感影像"}
    ]
  },
  
  "evaluation": {
    "completeness_score": 0.9,
    "logical_score": 0.85,
    "granularity_score": 0.8,
    "total_score": 0.85,
    "need_further_decompose": false,
    "reason": "..."
  }
}
```

---

## 文件说明

| 文件 | 功能 |
|------|------|
| `config.py` | 系统配置和提示词模板 |
| `hierarchical_task_decomposition.py` | 核心模块（RAG、模型、智能体） |
| `test_hierarchical_decomposition.py` | 测试脚本（包含模拟测试和真实测试） |
| `example_usage.py` | 使用示例 |

---

## API文档

### HierarchicalDecompositionSystem

主系统类，协调所有智能体的工作。

**初始化**:
```python
system = HierarchicalDecompositionSystem(use_model=True)
```
- `use_model` (bool): 是否加载真实模型，默认True

**主要方法**:
```python
result = system.decompose(task, enable_optimization=True)
```
- `task` (str): 输入的主任务描述
- `enable_optimization` (bool): 是否启用优化，默认True
- 返回: 包含分解结果的字典

**输出格式化**:
```python
formatted = system.format_output(result)
print(formatted)
```

### TaskDecomposer

任务分解智能体。

**方法**:
```python
# 一级分解
result = decomposer.decompose_level1(task)

# 二级分解
result = decomposer.decompose_level2(parent_task, current_task)
```

### Evaluator

质量评估智能体。

**方法**:
```python
evaluation = evaluator.evaluate(parent_task, subtasks)
```
返回包含各项评分和优化建议的字典。

### Optimizer

结果优化智能体。

**方法**:
```python
optimized = optimizer.optimize(subtasks, evaluation, feedback)
```

### MockHierarchicalDecompositionSystem

用于测试的模拟系统，API完全兼容真实系统。

```python
from test_hierarchical_decomposition import MockHierarchicalDecompositionSystem
system = MockHierarchicalDecompositionSystem()
result = system.decompose(task)
```

---

## 示例输出

### 一级分解结果

```
📌 主任务: 从Landsat-8遥感影像中提取水体特征并生成水体分布图

📊 一级子任务:
  1. 加载Landsat-8遥感影像数据
  2. 进行水体指数计算（NDWI）
  3. 阈值分割和矢量化输出

📈 评估结果:
  总分: 0.85
  完整性: 0.90
  逻辑性: 0.85
  粒度: 0.80
```

### 多级分解结果

```
📊 一级子任务:
  1. 加载Landsat-8遥感影像数据
  2. 进行水体指数计算（NDWI）
  3. 阈值分割和矢量化输出

📊 二级子任务:
  一级子任务 1: 加载Landsat-8遥感影像数据
    1. 检查文件路径和数据格式
    2. 使用Rasterio库加载遥感影像
    3. 检验数据完整性和坐标系统
    4. 提取波段信息和元数据
```

---

## 故障排除

### 模拟测试出现错误

```bash
# 检查Python版本（需要 >= 3.8）
python --version

# 检查依赖
pip list | grep -E "(pydantic|json)"
```

### 真实模型测试失败

```bash
# 1. 检查GPU
nvidia-smi

# 2. 检查模型文件
ls -la /path/to/model
ls -la /path/to/lora

# 3. 检查依赖
pip install -r requirements.txt

# 4. 查看详细日志
python test_hierarchical_decomposition.py --real 2>&1 | tee test.log
```

### 内存不足

```python
# 在config.py中调整参数
DECOMPOSITION_CONFIG = {
    "max_new_tokens": 300,  # 减少最大生成长度
}
```

---

## 性能优化

### 1. 显存优化
```python
# config.py
MODEL_CONFIG = {
    "torch_dtype": "float16",  # 改为float16
}
```

### 2. 并行处理
```python
# 支持批量处理多个任务
tasks = ["任务1", "任务2", "任务3"]
for task in tasks:
    result = system.decompose(task)
```

### 3. 缓存优化
```python
# RAG检索结果会自动缓存
# Milvus提供了向量数据库级别的优化
```

---

## 扩展开发

### 添加自定义智能体

```python
class CustomAgent:
    def __init__(self, model_manager):
        self.model = model_manager
    
    def process(self, input_data):
        # 自定义逻辑
        pass
```

### 集成到其他系统

```python
from hierarchical_task_decomposition import HierarchicalDecompositionSystem

class MyGISWorkflow:
    def __init__(self):
        self.decomposer = HierarchicalDecompositionSystem(use_model=True)
    
    def process_user_request(self, user_input):
        result = self.decomposer.decompose(user_input)
        return self.execute_tasks(result)
```

---

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License

## 联系方式

如有问题，请联系开发团队。

---

**最后更新**: 2024年1月27日
