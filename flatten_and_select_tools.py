#!/usr/bin/env python3
"""
将 langgraph_result JSON 文件展开为统一格式，然后通过 tool_selection_system
为每个子任务选择对应的工具名称。

用法:
    python3 flatten_and_select_tools.py <langgraph_result.json> [--skip-tool-selection]
    python3 flatten_and_select_tools.py --batch <dir_or_glob> [--skip-tool-selection]

展开规则:
    - 若 level1 任务存在非空的 level2_subtasks，则使用 level2 的细粒度子任务
    - 否则使用 level1 任务本身
    - 所有子任务统一重新编号 (id 从 1 开始)

输出文件:
    - {name}_flattened.json      : 展开后的统一格式
    - {name}_ts_input.json       : tool_selection 输入 (中间文件)
    - {name}_with_tools.json     : 最终结果 (含工具选择)
"""

import json
import sys
import os
import subprocess
import glob
from pathlib import Path
from datetime import datetime


# ==================== 配置 ====================
TOOL_SELECTION_SCRIPT = "/home/wzy/大论文实验补齐/工具选择/tool_selection_system.py"


def flatten_subtasks(data: dict) -> dict:
    """
    将 langgraph_result 的 level1/level2 子任务展平为单一列表。

    规则:
        - 若 level1 任务有非空 level2_subtasks → 使用 level2 子任务
        - 否则 → 使用 level1 任务本身
        - 统一重新编号
    """
    original_task = data.get("original_task", "")
    level1 = data.get("level1_subtasks", [])
    level2 = data.get("level2_subtasks", {})

    def _extract_from_level2(level2_items: list) -> list:
        """
        从 level2 条目中提取 description 列表。
        支持两种格式:
          1. 直接格式: [{"id": 1, "description": "..."}, ...]
          2. 嵌套格式: [{"need_further_decompose": true, "subtasks": [{"id": 1, "description": "..."}]}]
        """
        descriptions = []
        for item in level2_items:
            if isinstance(item, dict):
                # 嵌套格式: 有 subtasks 键
                if "subtasks" in item and isinstance(item["subtasks"], list):
                    for sub in item["subtasks"]:
                        if isinstance(sub, dict) and "description" in sub:
                            descriptions.append(sub["description"])
                # 直接格式: 有 description 键
                elif "description" in item:
                    descriptions.append(item["description"])
        return descriptions

    all_descriptions = []

    for task in level1:
        task_id = str(task["id"])
        if task_id in level2 and isinstance(level2[task_id], list) and len(level2[task_id]) > 0:
            # 使用 level2 细粒度子任务
            level2_descs = _extract_from_level2(level2[task_id])
            if level2_descs:
                all_descriptions.extend(level2_descs)
            else:
                # level2 存在但无法提取有效描述 → 回退到 level1
                all_descriptions.append(task["description"])
        else:
            # 使用 level1 任务本身
            all_descriptions.append(task["description"])

    return {
        "original_task": original_task,
        "subtasks": [
            {"id": i + 1, "description": desc}
            for i, desc in enumerate(all_descriptions)
        ],
    }


def generate_ts_input(flattened: dict) -> list:
    """将展平格式转换为 tool_selection_system 所需的输入格式。"""
    return [{"Subtask": s["description"]} for s in flattened["subtasks"]]


def run_tool_selection(input_file: str, output_file: str) -> bool:
    """
    调用 tool_selection_system.py 进行批量工具选择。
    返回 True 表示成功。
    """
    # 使用绝对路径，避免 cwd 不一致导致找不到文件
    input_file = os.path.abspath(input_file)
    output_file = os.path.abspath(output_file)

    cmd = [
        sys.executable,
        TOOL_SELECTION_SCRIPT,
        input_file,
        output_file,
    ]
    print(f"\n{'='*60}")
    print(f"🔧 运行工具选择: {' '.join(cmd)}")
    print(f"{'='*60}")

    try:
        result = subprocess.run(
            cmd,
            cwd=os.path.dirname(TOOL_SELECTION_SCRIPT),
            check=False,
            capture_output=False,  # 让输出直接显示在终端
        )
        return result.returncode == 0
    except Exception as e:
        print(f"❌ 运行 tool_selection_system 失败: {e}")
        return False


def merge_results(flattened: dict, ts_results: list) -> dict:
    """
    将 tool_selection 结果合并回展平格式。
    ts_results: [{"subtask": "...", "final_tool": "...", ...}, ...]
    """
    merged = {
        "original_task": flattened["original_task"],
        "subtasks": [],
    }
    for i, (subtask, result) in enumerate(zip(flattened["subtasks"], ts_results)):
        entry = {
            "id": i + 1,
            "description": subtask["description"],
            "tool": result.get("final_tool", ""),
            "tool_passed": result.get("passed", False),
            "tool_match_score": result.get("s_match", 0.0),
            "tool_valid": result.get("s_valid", 0),
            "tool_iterations": result.get("iterations", 0),
        }
        merged["subtasks"].append(entry)

    # 统计
    total = len(merged["subtasks"])
    passed = sum(1 for s in merged["subtasks"] if s["tool_passed"])
    merged["stats"] = {
        "total_subtasks": total,
        "tools_found": sum(1 for s in merged["subtasks"] if s["tool_valid"]),
        "tools_passed": passed,
        "pass_rate": f"{passed}/{total} ({100*passed/total:.1f}%)" if total > 0 else "N/A",
    }
    return merged


def process_single_file(input_file: str, skip_ts: bool = False):
    """处理单个 langgraph_result JSON 文件。"""
    input_path = Path(input_file)
    if not input_path.exists():
        print(f"❌ 文件不存在: {input_file}")
        return None

    base_name = input_path.stem
    output_dir = input_path.parent

    # Step 1: 读取并展平
    print(f"\n📄 处理: {input_file}")
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    flattened = flatten_subtasks(data)
    print(f"   原始任务: {flattened['original_task'][:80]}...")
    print(f"   子任务数: {len(flattened['subtasks'])}")

    # Step 2: 保存展平文件
    flattened_file = output_dir / f"{base_name}_flattened.json"
    with open(flattened_file, "w", encoding="utf-8") as f:
        json.dump(flattened, f, indent=2, ensure_ascii=False)
    print(f"   ✅ 展平结果 → {flattened_file}")

    if skip_ts:
        print(f"   ⏭️  跳过工具选择")
        return flattened

    # Step 3: 生成 tool_selection 输入
    ts_input = generate_ts_input(flattened)
    ts_input_file = output_dir / f"{base_name}_ts_input.json"
    with open(ts_input_file, "w", encoding="utf-8") as f:
        json.dump(ts_input, f, indent=2, ensure_ascii=False)

    ts_output_file = output_dir / f"{base_name}_ts_output.json"

    # Step 4: 运行工具选择
    success = run_tool_selection(str(ts_input_file), str(ts_output_file))

    if not success or not os.path.exists(ts_output_file):
        print(f"   ⚠️  工具选择未成功完成")
        return flattened

    # Step 5: 读取工具选择结果并合并
    with open(ts_output_file, "r", encoding="utf-8") as f:
        ts_results = json.load(f)

    merged = merge_results(flattened, ts_results)

    merged_file = output_dir / f"{base_name}_with_tools.json"
    with open(merged_file, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2, ensure_ascii=False)

    print(f"   ✅ 最终结果 → {merged_file}")
    print(f"   📊 {merged['stats']['pass_rate']}")

    # 打印工具映射摘要
    print(f"\n   📋 工具映射:")
    for s in merged["subtasks"]:
        status = "✅" if s["tool_passed"] else "❌"
        print(f"      {status} [{s['id']}] {s['description'][:60]}... → {s['tool']}")

    return merged


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        print("示例:")
        print("  python3 flatten_and_select_tools.py langgraph_result_20260613_131153.json")
        print("  python3 flatten_and_select_tools.py langgraph_result_20260613_131153.json --skip-tool-selection")
        print("  python3 flatten_and_select_tools.py --batch /home/wzy/大论文实验补齐/")
        sys.exit(1)

    skip_ts = "--skip-tool-selection" in sys.argv

    if "--batch" in sys.argv:
        # 批量模式
        batch_idx = sys.argv.index("--batch")
        if batch_idx + 1 < len(sys.argv) and not sys.argv[batch_idx + 1].startswith("--"):
            target = sys.argv[batch_idx + 1]
        else:
            target = "/home/wzy/大论文实验补齐/"

        # 收集文件
        if os.path.isdir(target):
            pattern = os.path.join(target, "langgraph_result_*.json")
        else:
            pattern = target

        files = sorted(glob.glob(pattern))
        # 排除已处理的中间文件
        files = [f for f in files if not any(
            suffix in f for suffix in ["_flattened.json", "_ts_input.json", "_ts_output.json", "_with_tools.json"]
        )]

        print(f"📂 批量模式: 找到 {len(files)} 个文件")
        for f in files:
            print(f"   - {os.path.basename(f)}")

        for f in files:
            try:
                process_single_file(f, skip_ts=skip_ts)
            except Exception as e:
                print(f"❌ 处理 {f} 时出错: {e}")
                import traceback
                traceback.print_exc()
    else:
        # 单文件模式
        input_file = sys.argv[1]
        process_single_file(input_file, skip_ts=skip_ts)


if __name__ == "__main__":
    main()
