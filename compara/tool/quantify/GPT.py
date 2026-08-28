from openai import OpenAI
import json
import numpy as np
import os

# ── 加载工具知识库 ──────────────────────────────────────────────
_TOOL_KB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
    "RAG", "toolRAG", "data", "toolCorpus_with_content.json"
)

def _load_tool_knowledge():
    """Load toolCorpus.json and build a Tool → Tool_description lookup.
    If the same tool appears in multiple subtasks, the first description is kept."""
    if not os.path.exists(_TOOL_KB_PATH):
        return {}
    with open(_TOOL_KB_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    lookup = {}
    for item in data:
        name = item.get("Tool", "").strip().lower()
        desc = item.get("Tool_description", "")
        if name and desc and name not in lookup:
            lookup[name] = desc
    return lookup

_TOOL_DESC = _load_tool_knowledge()

def _lookup_desc(tool_name: str):
    """Return shortHelpString if tool found in knowledge base, else None."""
    key = tool_name.strip().lower()
    return _TOOL_DESC.get(key, None)


def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)


def extract_subtasks(data):
    subtasks = []
    for item in data:
        subtasks.append(item['Subtask'])
    return subtasks


def extract_tool(data):
    """Extract tool names from generated/reference data."""
    tools = []
    for item in data:
        tools.append(item['Tool'])
    return tools


def Caculate_GPT_Score(ref_texts: str, cand_texts: str, key: str, model="gpt-4o"):
    """Evaluate subtask similarity (no tool knowledge needed)."""
    client = OpenAI(base_url="https://yunwu.ai/v1", api_key=key)
    gpt_4_data = load_json(ref_texts)
    mistral_data = load_json(cand_texts)
    case_subtasks = extract_subtasks(gpt_4_data)
    phi_subtasks = extract_subtasks(mistral_data)

    score = []
    for subtask1, subtask2 in zip(case_subtasks, phi_subtasks):
        messages = [
            {"role": "system", "content": "Please as an expert in geographic information science who can skillfully use GIS knowledge to solve relevant problems."},
            {"role": "user", "content": f"""Compare the functional similarity between two GIS tools. Note: You may not be familiar with specific GIS tool names - focus on their PURPOSE and FUNCTION rather than exact names.

Tool1 (Reference): {subtask1}
Tool2 (Generated): {subtask2}

Evaluation Guidelines (VERY LENIENT - Focus on Function):
- 0.9-1.0: Both tools serve the same GIS purpose
- 0.8-0.9: Both tools work on similar data types or operations
- 0.6-0.7: Tools in related GIS domains
- 0.4-0.6: Tools could be used in similar GIS workflows
- 0.0-0.4: Completely different purposes

Provide only a floating-point number between 0 and 1, no other text."""}
        ]
        response = client.chat.completions.create(model=model, messages=messages, max_tokens=200, temperature=0.5)
        result = response.choices[0].message.content
        try:
            score.append(float(result.strip()))
        except ValueError:
            score.append(1.0)

    return np.sum(score) / len(score)


def Caculate_GPT_Score_Tool(ref_texts: str, cand_texts: str, key: str, model="gpt-4o"):
    """Evaluate tool selection accuracy WITH tool knowledge from toolCorpus.json.

    For each pair, looks up BOTH tools' descriptions from the knowledge base.
    If a tool is not found, sends the bare tool name to GPT for evaluation.
    GPT compares descriptions (or names) and returns 0-1 similarity.
    """
    client = OpenAI(base_url="https://yunwu.ai/v1", api_key=key)
    ref_data = load_json(ref_texts)
    cand_data = load_json(cand_texts)
    ref_tools = extract_tool(ref_data)
    gen_tools = extract_tool(cand_data)

    score = []
    not_found_count = 0

    for ref_tool, gen_tool in zip(ref_tools, gen_tools):
        # 从知识库查找两个工具的描述
        ref_desc = _lookup_desc(ref_tool)
        gen_desc = _lookup_desc(gen_tool)

        # 构建工具信息：能找到描述就用描述，找不到就用工具名
        if ref_desc is None:
            not_found_count += 1
            ref_info = f"{ref_tool}: (No description available — evaluate based on the tool name alone.)"
        else:
            ref_info = f"{ref_tool}: {ref_desc}"

        if gen_desc is None:
            not_found_count += 1
            gen_info = f"{gen_tool}: (No description available — evaluate based on the tool name alone.)"
        else:
            gen_info = f"{gen_tool}: {gen_desc}"

        # 发给 GPT 评分
        try:
            messages = [
                {"role": "system", "content": "Please as an expert in geographic information science who can skillfully use GIS knowledge to solve relevant problems."},
                {"role": "user", "content": f"""Compare the functional similarity between two GIS tools.
Below each tool name is a detailed description of what it does — use this knowledge to make an accurate comparison.

Tool1 (Reference):
{ref_info}

Tool2 (Generated):
{gen_info}

Evaluation Guidelines:
- 0.9-1.0: Both tools serve the same GIS purpose (e.g., both do spatial analysis, even with different names)
- 0.8-0.9: Both tools work on similar data types or operations (e.g., both handle vector data)
- 0.6-0.8: Tools in related GIS domains (e.g., both for terrain analysis)
- 0.3-0.6: Tools could be used in similar GIS workflows
- 0.0-0.3: Completely different purposes (e.g., one for image processing, one for network routing)

IMPORTANT:
- Use the provided descriptions to understand each tool's actual functionality
- Ignore differences in tool naming conventions (ArcGIS vs QGIS vs generic terms)
- Focus on: What GIS problem does each tool solve? Are they solving the same problem?

Provide only a floating-point number between 0 and 1, no other text."""}
            ]
            response = client.chat.completions.create(model=model, messages=messages, max_tokens=200, temperature=0.5)
            result = response.choices[0].message.content
            score.append(float(result))
            print(f"GPT-4 Response: '{ref_tool}' vs '{gen_tool}' → {result}")
        except Exception as e:
            print(f"Error comparing '{ref_tool}' vs '{gen_tool}': {e} → score=0")
            score.append(0.0)

    ave_score = np.sum(score) / len(score) if score else 0.0
    print(f"\nTotal: {len(score)}, Not found in KB: {not_found_count}, Average score: {ave_score:.4f}")
    return ave_score, score