# 快速参考 - 多智能体分层任务拆解系统

## ⚡ 快速开始 (5分钟)

### 1️⃣ 运行模拟测试

```bash
cd /home/wzy/大论文实验补齐/AIGIS_System
python test_hierarchical_decomposition.py
```

✅ 无需GPU，快速验证系统

---

## 🎯 核心API

### 最简单的用法

```python
from test_hierarchical_decomposition import MockHierarchicalDecompositionSystem

# 创建系统
system = MockHierarchicalDecompositionSystem()

# 执行分解
result = system.decompose("从Landsat-8中提取水体")

# 输出结果
print(system.format_output(result))
```

### 真实模型用法

```python
from hierarchical_task_decomposition import HierarchicalDecompositionSystem

# 创建系统（加载GPU模型）
system = HierarchicalDecompositionSystem(use_model=True)

# 执行分解
result = system.decompose("你的任务描述", enable_optimization=True)

# 查看结果
print(system.format_output(result))
```

---

## 📊 系统流程

```
输入任务
  ↓
[一级分解] → 2-5个子任务
  ↓
[评估] → 计算质量评分
  ↓
评分 < 0.7? → 是 → [二级分解]
  ↓ 否
评分 < 0.85? → 是 → [优化]
  ↓ 否
输出结果
```

---

## 🔧 配置修改

编辑 `config.py`：

```python
# 修改阈值
DECOMPOSITION_CONFIG = {
    "need_decompose_threshold": 0.7,  # 需要二级分解的评分
}

# 修改模型
MODEL_CONFIG = {
    "model_path": "/path/to/model",   # 模型路径
    "device": 0,                       # GPU设备号
}
```

---

## 📈 理解输出

### 核心指标

| 字段 | 含义 |
|------|------|
| `level1_subtasks` | 一级子任务（最重要） |
| `level2_subtasks` | 二级子任务（可选，仅当复杂时出现） |
| `evaluation.total_score` | 总质量评分 (0-1) |
| `optimization` | 优化结果（仅当评分<0.85时出现） |

### 质量评分解读

- **0.9-1.0**: 优秀 ✅
- **0.8-0.9**: 良好 ✔️
- **0.7-0.8**: 可接受 ⚠️
- **< 0.7**: 需要二级分解 🔄

---

## 💡 常见场景

### 场景1: 简单任务分解

```python
task = "从影像中提取道路"
result = system.decompose(task)
# 结果包含3-4个一级子任务，评分通常>0.85
```

### 场景2: 复杂任务分解

```python
task = "进行多源数据融合并进行分类"
result = system.decompose(task)
# 结果包含一级+二级子任务，进行了优化
```

### 场景3: 批量处理

```python
tasks = ["任务1", "任务2", "任务3"]
results = []
for task in tasks:
    result = system.decompose(task)
    results.append(result)
```

---

## 🐛 故障排除

### 问题1: `ModuleNotFoundError: No module named 'torch'`

✅ 解决方案: 使用模拟测试（无需GPU依赖）
```bash
python test_hierarchical_decomposition.py
```

### 问题2: 模型加载失败

✅ 解决方案: 检查模型路径
```python
import os
model_path = "/mnt/data/Model/Phi-3-small-128k-instruct"
assert os.path.exists(model_path), f"模型不存在: {model_path}"
```

### 问题3: 显存不足

✅ 解决方案: 在config.py中调整参数
```python
MODEL_CONFIG = {
    "torch_dtype": "float16",  # 使用float16
}
```

---

## 📋 文件导航

```
AIGIS_System/
├── hierarchical_task_decomposition.py  ← 核心系统
├── test_hierarchical_decomposition.py  ← 测试脚本
├── config.py                           ← 配置文件
├── example_usage.py                    ← 使用示例
├── README.md                           ← 完整文档
├── SYSTEM_SUMMARY.md                   ← 系统总结
└── QUICK_START.md                      ← 本文件
```

---

## 🔍 关键代码位置

### 一级分解

```python
# 位置: hierarchical_task_decomposition.py
class TaskDecomposer:
    def decompose_level1(self, task: str) -> Dict:
        # 主要逻辑在这里
```

### 评估逻辑

```python
# 位置: hierarchical_task_decomposition.py  
class Evaluator:
    def evaluate(self, parent_task: str, subtasks: List[Dict]) -> Dict:
        # 评分计算在这里
```

### 测试数据

```python
# 位置: test_hierarchical_decomposition.py
class MockDataGenerator:
    @staticmethod
    def mock_level1_decompose(task: str) -> Dict:
        # 模拟分解结果生成
```

---

## 📞 更多帮助

- 📖 完整文档: 查看 `README.md`
- 🎓 系统设计: 查看 `SYSTEM_SUMMARY.md`
- 💻 使用示例: 运行 `python example_usage.py [1|2|3]`
- 🧪 测试框架: 查看 `test_hierarchical_decomposition.py`

---

## ⭐ 核心特性速记

✅ **多智能体** - 分解、评估、优化三个智能体  
✅ **自适应** - 根据评分自动决定是否进一步分解  
✅ **质量保证** - 三维评估（完整性、逻辑性、粒度）  
✅ **简洁高效** - 代码量少，逻辑清晰  
✅ **易于测试** - 支持模拟测试和真实模型测试  
✅ **文档完善** - API文档齐全，示例丰富  

---

**快速提示**: 遇到问题时，首先尝试运行 `python test_hierarchical_decomposition.py` 来验证系统正常工作！

---

更新时间: 2026-01-27
