# -*- coding: utf-8 -*-
"""
工具选择工具 (Tool Selection Tool)

流水线调用接口：
    任务分解 → ToolSelector.select(subtask) → 参数填写

单条调用：
    from tool_choice import ToolSelector
    selector = ToolSelector()
    result = selector.select("Calculate slope from DEM raster")
    tool_name = result["tool"]   # 传给参数填写模块

批量生成（与 generated_tools_1.json 格式一致）：
    from tool_choice import run_on_testset
    run_on_testset("test_unified.json", "generated_tools_2.json")
"""

import json
import logging
import sys
import os
from datetime import datetime
from typing import Dict, Optional

sys.path.insert(0, os.path.dirname(__file__))
from tool_selection_system import LocalModelManager, run_single, run_batch_evaluation

logger = logging.getLogger(__name__)


# ==================== 单条调用接口 ====================
class ToolSelector:
    """
    工具选择器，封装为流水线可复用工具。
    懒加载模型（首次调用 select 时才加载），避免 import 时占用 GPU。
    """

    def __init__(self):
        self._model_manager: Optional[LocalModelManager] = None

    @property
    def model_manager(self) -> LocalModelManager:
        if self._model_manager is None:
            self._model_manager = LocalModelManager()
        return self._model_manager

    def select(self, subtask: str) -> Dict:
        """
        对单条 subtask 选择最合适的 QGIS 工具。

        Args:
            subtask: 子任务描述字符串（来自任务分解模块的输出）

        Returns:
            {
                "subtask"   : str,   # 原始输入
                "tool"      : str,   # 最终选出的工具名 → 传给参数填写模块
                "passed"    : bool,  # 是否通过质量评估
                "iterations": int,   # 实际迭代次数
                "s_match"   : float, # 语义匹配分 (0~1)
                "s_valid"   : int,   # 工具名有效性 0/1
            }
        """
        raw = run_single(subtask, self.model_manager)
        return {
            "subtask"   : raw["subtask"],
            "tool"      : raw["final_tool"],
            "passed"    : raw["passed"],
            "iterations": raw["iterations"],
            "s_match"   : raw["s_match"],
            "s_valid"   : raw["s_valid"],
        }


# ==================== 批量生成接口 ====================
def run_on_testset(
    test_file: str,
    output_file: Optional[str] = None,
    model_manager: Optional[LocalModelManager] = None,
) -> str:
    """
    在测试集上批量生成工具选择结果，输出格式与 generated_tools_1.json 一致：
        [{"Subtask": "...", "Tool": "..."}, ...]

    Args:
        test_file   : 测试集路径（需含 "Subtask" 字段）
        output_file : 结果保存路径，默认自动生成带时间戳的文件名
        model_manager: 可复用已有模型实例，None 则自动加载

    Returns:
        output_file 路径
    """
    if output_file is None:
        output_file = f"generated_tools_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    if model_manager is None:
        model_manager = LocalModelManager()

    # 运行完整 pipeline
    raw_results = run_batch_evaluation(test_file, output_file, model_manager)

    # 转换为目标格式
    output = [
        {"Subtask": r["subtask"], "Tool": r["final_tool"]}
        for r in raw_results
    ]

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    logger.info(f"✅ 结果已保存到 {output_file}，共 {len(output)} 条")
    return output_file


# ==================== 命令行入口 ====================
if __name__ == "__main__":
    # 用法1: python3 tool_choice.py test_unified.json
    # 用法2: python3 tool_choice.py test_unified.json output.json
    # 用法3: python3 tool_choice.py "subtask text"

    if len(sys.argv) >= 2 and sys.argv[1].endswith(".json"):
        test_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else None
        run_on_testset(test_file, output_file)

    elif len(sys.argv) == 2:
        selector = ToolSelector()
        result = selector.select(sys.argv[1])
        print(f"\n  Tool      : {result['tool']}")
        print(f"  Passed    : {result['passed']}")
        print(f"  Iterations: {result['iterations']}")
        print(f"  S_match   : {result['s_match']:.2f}  S_valid: {result['s_valid']}")

    else:
        print("Usage:")
        print("  python3 tool_choice.py <test.json> [output.json]   # 批量生成")
        print('  python3 tool_choice.py "subtask text"               # 单条测试')
