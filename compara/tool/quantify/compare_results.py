#!/usr/bin/env python3
"""Compare generated_tools_eo copy.json vs generated_tools_1.json vs test_unified.json (ground truth)."""

import json
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

with open("generated_tools_eo copy.json") as f:
    eo = json.load(f)
with open("generated_tools_1.json") as f:
    g1 = json.load(f)
with open("test_unified.json") as f:
    gt = json.load(f)

# Build lookup by Subtask
gt_lookup = {item["Subtask"]: item["Tool"] for item in gt}

total = len(eo)
same = 0
correct_fix = 0
wrong_fix = 0
wrong_stay = 0  # was wrong, stayed wrong (same but both wrong)
correct_stay = 0  # was correct, stayed correct

# Also track in detail
correct_fixes = []
wrong_fixes = []
wrong_stays = []
correct_stays = []

for i, (e, g) in enumerate(zip(eo, g1)):
    subtask = e["Subtask"]
    eo_tool = e["Tool"]
    g1_tool = g["Tool"]
    truth = gt_lookup.get(subtask, "???")

    eo_correct = (eo_tool == truth)
    g1_correct = (g1_tool == truth)

    if eo_tool == g1_tool:
        same += 1
        if eo_correct:
            correct_stay += 1
        else:
            wrong_stay += 1
            wrong_stays.append({
                "index": i,
                "subtask": subtask,
                "eo_tool": eo_tool,
                "g1_tool": g1_tool,
                "truth": truth
            })
    else:
        if eo_correct:
            correct_fix += 1
            correct_fixes.append({
                "index": i,
                "subtask": subtask,
                "eo_tool": eo_tool,
                "g1_tool": g1_tool,
                "truth": truth
            })
        else:
            wrong_fix += 1
            wrong_fixes.append({
                "index": i,
                "subtask": subtask,
                "eo_tool": eo_tool,
                "g1_tool": g1_tool,
                "truth": truth
            })

print("=" * 80)
print("SUMMARY")
print("=" * 80)
print(f"Total items: {total}")
print(f"Items unchanged: {same}")
print(f"  - Both correct: {correct_stay}")
print(f"  - Both wrong:   {wrong_stay}")
print(f"Items changed: {correct_fix + wrong_fix}")
print(f"  - Changed, now CORRECT: {correct_fix} ✅")
print(f"  - Changed, now WRONG:   {wrong_fix} ❌")

# Also count items that were already correct in g1 but changed incorrectly
g1_correct_changed = sum(1 for fix in wrong_fixes if fix["g1_tool"] == gt_lookup.get(fix["subtask"], "???"))
print(f"\nOf the {wrong_fix} wrong changes, {g1_correct_changed} were previously correct in g1.")

print("\n" + "=" * 80)
print("DETAIL: CORRECTLY FIXED (eo changed from g1 → now matches truth)")
print("=" * 80)
for fix in correct_fixes:
    print(f"\n[{fix['index']}] {fix['subtask'][:100]}")
    print(f"  g1 (old): {fix['g1_tool']}")
    print(f"  eo (new): {fix['eo_tool']}")
    print(f"  truth:    {fix['truth']}  ✅")

print("\n" + "=" * 80)
print("DETAIL: WRONGLY CHANGED (eo changed from g1 → now differs from truth)")
print("=" * 80)
for fix in wrong_fixes:
    print(f"\n[{fix['index']}] {fix['subtask'][:100]}")
    print(f"  g1 (old): {fix['g1_tool']}  {'✅ was correct' if fix['g1_tool'] == gt_lookup.get(fix['subtask'], '???') else '❌ was wrong'}")
    print(f"  eo (new): {fix['eo_tool']}")
    print(f"  truth:    {fix['truth']}")

print("\n" + "=" * 80)
print("DETAIL: BOTH WRONG but DIFFERENT (changed, still wrong)")
print("=" * 80)
for fix in wrong_fixes:
    if fix["g1_tool"] != gt_lookup.get(fix["subtask"], "???"):
        print(f"\n[{fix['index']}] {fix['subtask'][:100]}")
        print(f"  g1 (old): {fix['g1_tool']}  ❌")
        print(f"  eo (new): {fix['eo_tool']}  ❌")
        print(f"  truth:    {fix['truth']}")

print("\n" + "=" * 80)
print("DETAIL: BOTH WRONG, UNCHANGED (stayed same, still wrong)")
print("=" * 80)
for fix in wrong_stays:
    print(f"\n[{fix['index']}] {fix['subtask'][:100]}")
    print(f"  both:    {fix['g1_tool']}  ❌")
    print(f"  truth:   {fix['truth']}")
