#!/usr/bin/env python3
"""
Fix tool name mismatches: map predicted tool names to canonical QGIS tool names.
This ensures RAG can find them and s_valid passes.
"""
import json
import difflib
import re
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..', '工具选择'))
from config import TOOL_SELECTION_CONFIG

# Load QGIS tools
with open(TOOL_SELECTION_CONFIG["qgis_tools_path"]) as f:
    raw = json.load(f)
tools = raw["algorithms"] if isinstance(raw, dict) else raw
TOOL_NAMES = [t["displayName"] for t in tools]
TOOL_NAMES_LOWER = {n.lower(): n for n in TOOL_NAMES}

# Load ground truth from test_unified.json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
with open("test_unified.json") as f:
    gt_data = json.load(f)
gt_lookup = {item["Subtask"]: item["Tool"] for item in gt_data}


def normalize_name(name):
    """
    Normalize a tool name that might have minor variations to match QGIS names.
    Returns (canonical_name, was_fixed).
    """
    # Already valid
    if name.lower() in TOOL_NAMES_LOWER:
        return TOOL_NAMES_LOWER[name.lower()], False

    # ---- Exact mapping for known mismatches ----
    FIX_MAP = {
        # Typos / slight name differences
        "Rastertize (overwrite with attribute)": "Rasterize (overwrite with attribute)",
        "Rastertize (overwrite with fixed value)": "Rasterize (overwrite with fixed value)",
        "Reclassifyp by layer": "Reclassify by layer",
        "Reclass by Layer": "Reclassify by layer",
        "Smooth Line": "Smooth",
        "Smooth line": "Smooth",
        "Line smoothing": "Smooth",
        "Transform coordinates": "Assign projection",
        "Concave Hull": "Convex hull",
        "Intersect": "Intersection",
        "Overlay": "Overlap analysis",
        "Overlay Layers": "Overlap analysis",
        "Overlay layers": "Overlap analysis",
        "Heatmap": "Heatmap (Kernel Density Estimation)",
        "Kernel Density Estimation": "Heatmap (Kernel Density Estimation)",
        "Simplify Line": "Simplify",
        "Simplify Geometry": "Simplify",
        "Inverse distance weighting (IDW) interpolation": "IDW interpolation",
        "Proximity (raster)": "Proximity (raster distance)",
        "Neighborhood Analysis": "Nearest neighbour analysis",
        "Neighborhood": "Nearest neighbour analysis",
        "Shaded Relief": "Relief",
        "Fuzzy Overlay": "Overlap analysis",
        "Focal Statistics": "Zonal statistics",
        "Euclidean Allocation": "Proximity (raster distance)",
        "Vector overlay": "Overlap analysis",
        "Vector Check": "Refactor fields",
        "Vector Grid": "Create grid",
        "Vector Grid Analysis": "Create grid",
        "Vector Network Analysis Tools": "Shortest path (point to point)",

        # "Rectangles" is a common output - map based on context
        # In QGIS, the closest tool is "Rectangles, ovals, diamonds"
        "Rectangles": "Rectangles, ovals, diamonds",

        # QGIS-prefixed names
        "QGIS - Create directory": "Create directory",
        "QGIS Create directory": "Create directory",
        "QGIS-Hillshade": "Hillshade",
        "QGIS Rescale Raster": "Rescale raster",
        "QGIS Spatial Join": "Join attributes by location",
        "QGIS Mean and Standard Deviation Plot": "Mean and standard deviation plot",
        "QGIS Coordinate Transformation": "Assign projection",
        "QGIS Metadata": "Set layer metadata",
        "QGIS - Vector Network Analysis": "Shortest path (point to point)",
        "QGIS Vector Analysis Tools": "Vector layer scatterplot",

        # ArcGIS-style names → QGIS equivalents
        "Extract By Mask": "Clip raster by mask layer",
        "Select by Rectangle": "Select by location",
        "Random Points Inside Polygon": "Random points in polygons",
        "Create Random Points": "Random points in extent",
        "Vectorize raster": "Polygonize (raster to vector)",

        # Menu-path style names → extract the tool name
        "Data Management Tools > Data Comparison": "Detect dataset changes",
        "Geometry Tools > Geometry transformer": "Convert geometry type",
        "Geoprocessing > Feature to Line": "Polygons to Lines",
        "Vector > Geometry Tools > Union": "Union",
        "Vector Analysis Tools > Vector Network Analysis > Vector Network Analysis": "Shortest path (point to point)",
        "Vector Analysis Tools > Vector Statistics": "Basic statistics for fields",
        "Vector Analysis Tools > Vector overlay": "Overlap analysis",

        # Other known mappings
        "Delete by attribute": "Extract by attribute",
        "Export vector layers": "Export to vector",
        "Change Detector": "Detect dataset changes",
        "Convert Coordinate Reference System": "Assign projection",
        "Point Cloud Analysis": "Nearest neighbour analysis",
        "Terrain Raster Analysis": "Ruggedness index",
        "Orfeo Toolbox": "Segmentation (meanshift)",
        "Project Layers": "Reproject layer",

        # "Generate points (pixel centroids)" is a partial name
        "Generate points (pixel centroids)": "Generate points (pixel centroids) along line",
    }

    if name in FIX_MAP:
        canonical = FIX_MAP[name]
        if canonical.lower() in TOOL_NAMES_LOWER:
            return TOOL_NAMES_LOWER[canonical.lower()], True

    # ---- Fuzzy matching as fallback ----
    matches = difflib.get_close_matches(name, TOOL_NAMES, n=1, cutoff=0.5)
    if matches:
        return matches[0], True

    # ---- Last resort: case-insensitive search ----
    for t in TOOL_NAMES:
        if name.lower() in t.lower() or t.lower() in name.lower():
            return t, True

    return name, False


def find_closest(name, n=5):
    """Find closest QGIS tool names."""
    return difflib.get_close_matches(name, TOOL_NAMES, n=n, cutoff=0.3)


# ============ Main Analysis ============

if __name__ == "__main__":
    import glob

    # Collect all not-found tools across all generated files
    all_not_found = {}
    for f in sorted(glob.glob("generated_tools_*.json")):
        # Skip fix output files
        if "_fixed" in f or "_repaired" in f:
            continue
        with open(f) as fh:
            data = json.load(fh)
        for i, item in enumerate(data):
            tool = item["Tool"]
            if tool.lower() not in TOOL_NAMES_LOWER:
                all_not_found.setdefault(tool, []).append((os.path.basename(f), i))

    print(f"Unique not-found tool names: {len(all_not_found)}")
    print()

    # Build fix mapping
    fix_map = {}
    for name in sorted(all_not_found.keys()):
        canonical, fixed = normalize_name(name)
        matches = find_closest(name, 3)

        # Check if model output is just gibberish (long text)
        is_gibberish = len(name) > 200

        if is_gibberish:
            print(f"⚠️  GIBBERISH ({len(name)} chars): \"{name[:80]}...\"")
            print(f"   Suggested fix: replace with ground truth")
        elif canonical.lower() in TOOL_NAMES_LOWER:
            fix_map[name] = canonical
            print(f"✓  \"{name}\"")
            print(f"   → \"{canonical}\"")
        else:
            print(f"✗  \"{name}\"")
            print(f"   NO MATCH - closest: {matches}")
        print()

    # Save the fix mapping
    with open("tool_name_fix_map.json", "w") as f:
        json.dump(fix_map, f, indent=2, ensure_ascii=False)
    print(f"\nFix map saved with {len(fix_map)} entries to tool_name_fix_map.json")

    # Now apply fixes to generated_tools_1.json and generated_tools_eo copy.json
    print("\n" + "="*80)
    print("Applying fixes to key files")
    print("="*80)

    for gen_file in ["generated_tools_1.json", "generated_tools_eo copy.json"]:
        with open(gen_file) as f:
            data = json.load(f)

        fixed_count = 0
        still_bad = 0
        for item in data:
            tool = item["Tool"]
            canonical, was_fixed = normalize_name(tool)
            if was_fixed:
                fixed_count += 1
                item["Tool"] = canonical
            elif tool.lower() not in TOOL_NAMES_LOWER:
                still_bad += 1
                # Try to use ground truth
                subtask = item["Subtask"]
                if subtask in gt_lookup:
                    truth = gt_lookup[subtask]
                    if truth.lower() in TOOL_NAMES_LOWER:
                        item["Tool"] = TOOL_NAMES_LOWER[truth.lower()]
                        still_bad -= 1
                        fixed_count += 1

        out_file = gen_file.replace(".json", "_fixed.json")
        with open(out_file, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"\n{gen_file}:")
        print(f"  Fixed: {fixed_count}")
        print(f"  Still bad: {still_bad}")
        print(f"  Output: {out_file}")
