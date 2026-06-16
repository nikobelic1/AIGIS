# -*- coding: utf-8 -*-
"""
复杂栅格地形分析任务 - 测试多级分解效果

场景: 滑坡敏感性评估中的综合地形分析
使用的工具: Aspect, DTM filter (slope-based), Hillshade, Hypsometric Curves,
           Relief, Ruggedness Index, Slope, Raster Calculator
"""

import json
import sys
from datetime import datetime
from langgraph_multi_agent_system import run_multi_agent_decomposition

# ============================================================
# 复杂任务: 滑坡敏感性综合地形分析
# ============================================================
# 这个任务必须经过多级分解，因为:
#   Level-1: 需要按分析阶段分组 (基础地形因子 → 形态指数 → 滤波筛选 → 综合分析)
#   Level-2: 每个阶段内部有多个具体工具调用步骤
# ============================================================

COMPLEX_TERRAIN_TASK = (
    "Given a 30m resolution DEM (dem30.tif) of a mountainous watershed, "
    "perform a comprehensive terrain analysis for landslide susceptibility mapping. "
    "The analysis requires:\n"
    "1. Compute primary terrain derivatives: slope (in degrees), aspect, and hillshade "
    "(azimuth=315°, altitude=45°) from the DEM.\n"
    "2. Calculate morphological indices: ruggedness index using a 3×3 neighborhood and "
    "topographic relief within a 300-meter radius circular window.\n"
    "3. Apply DTM slope filter to identify areas where slope exceeds 25 degrees AND "
    "aspect is south-facing (between 135° and 225°), then generate a binary mask.\n"
    "4. Generate hypsometric curves to analyze the elevation-area distribution across "
    "the watershed, computing the hypsometric integral.\n"
    "5. Use raster calculator to standardize and combine slope, ruggedness, and relief "
    "into a weighted composite landslide susceptibility index: "
    "LSI = 0.4*Slope_norm + 0.35*Ruggedness_norm + 0.25*Relief_norm.\n"
    "6. Generate a final visualization hillshade overlaid with the LSI classification "
    "and the high-risk binary mask."
)

if __name__ == "__main__":
    print("=" * 80)
    print("🧪 复杂栅格地形分析 - 多级任务分解测试")
    print("=" * 80)
    print(f"📝 任务描述:\n{COMPLEX_TERRAIN_TASK}")
    print("=" * 80)

    result = run_multi_agent_decomposition(COMPLEX_TERRAIN_TASK)

    print("\n" + "=" * 80)
    print("📊 最终分解结果:")
    print("=" * 80)
    print(json.dumps(result, indent=2, ensure_ascii=False))

    # 保存结果
    output_file = f"test_complex_terrain_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"\n✅ 结果已保存至: {output_file}")
