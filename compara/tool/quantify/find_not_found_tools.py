#!/usr/bin/env python3
"""
Find all tool names that don't exist in the QGIS tools database,
and suggest the closest match for each.
"""
import json
import difflib
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Load QGIS tools database
# First, find the QGIS tools file
qgis_tools_paths = [
    "../../../工具选择/data/qgis_tools.json",
    "../../../工具选择/data/tools.json",
    "../../../data/qgis_tools.json",
]

# Search for the tools file
import glob
possible = glob.glob("../../../工具选择/data/*.json")
print("Available data files:", possible)

# Try loading QGIS tools
tools_loaded = False
for p in possible:
    try:
        with open(p) as f:
            raw = json.load(f)
        if isinstance(raw, dict) and "algorithms" in raw:
            tools = raw["algorithms"]
        elif isinstance(raw, list):
            tools = raw
        else:
            continue
        tools_loaded = True
        print(f"\nLoaded {len(tools)} tools from: {p}")
        break
    except:
        continue

if not tools_loaded:
    # Fallback: try to load from config
    print("Trying config...")
    import sys
    sys.path.insert(0, "../../../工具选择")
    from config import TOOL_SELECTION_CONFIG
    with open(TOOL_SELECTION_CONFIG["qgis_tools_path"]) as f:
        raw = json.load(f)
    if isinstance(raw, dict) and "algorithms" in raw:
        tools = raw["algorithms"]
    else:
        tools = raw
    print(f"Loaded {len(tools)} tools from config path")

# Build lookup
tool_names = {t["displayName"] for t in tools}
tool_names_lower = {n.lower(): n for n in tool_names}

# Load generated tools
for gen_file in ["generated_tools_eo copy.json", "generated_tools_1.json"]:
    print(f"\n{'='*80}")
    print(f"Analyzing: {gen_file}")
    print(f"{'='*80}")

    with open(gen_file) as f:
        generated = json.load(f)

    not_found = []
    for i, item in enumerate(generated):
        tool = item["Tool"]
        if tool.lower() not in tool_names_lower:
            # Find closest matches
            matches = difflib.get_close_matches(tool, tool_names, n=3, cutoff=0.3)
            not_found.append({
                "index": i,
                "subtask": item["Subtask"][:100],
                "generated": tool,
                "suggestions": matches
            })

    print(f"\nTotal not found: {len(not_found)}")
    print()

    for item in not_found:
        print(f"[{item['index']}] {item['subtask']}")
        print(f"    Generated: {item['generated']}")
        if item['suggestions']:
            print(f"    Closest:   {item['suggestions'][0]}")
            if len(item['suggestions']) > 1:
                print(f"    Others:    {item['suggestions'][1:]}")
        else:
            print(f"    Closest:   (no close match found)")
        print()
