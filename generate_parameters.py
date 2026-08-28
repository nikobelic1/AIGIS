#!/usr/bin/env python3
"""
为已分解并选好工具的 GIS 任务自动填写工具参数。

用法:
    python3 generate_parameters.py <flattened.json> <ts_output.json> [--output results.json]

示例:
    python3 generate_parameters.py 阿萨姆_flattened.json 阿萨姆_ts_output.json
    python3 generate_parameters.py 菲波_flattened.json 菲波_ts_output.json
"""

import json
import sys
import os
import re
import gc
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from pymilvus import MilvusClient
from openai import OpenAI
from sentence_transformers import CrossEncoder

# ==================== 配置 ====================
MODEL_PATH = "/mnt/data/Model/Meta-Llama-3.1-8B-Instruct"
DEVICE = 6  # GPU device

TOOLS_FILE = "/home/wzy/大论文实验补齐/model/parameter/data/qgis_tools_filtered.json"

# RAG (参数填写案例知识库)
MILVUS_URI = "http://10.195.196.211:19530"
MILVUS_DB = "exampleRAG"
MILVUS_COLLECTION = "exampleRAG_collection"
OPENAI_BASE_URL = "https://yunwu.ai/v1"
OPENAI_API_KEY = "sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf"
EMBEDDING_MODEL = "text-embedding-3-small"
RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"
RERANKER_DEVICE = "cuda:3"

RAG_RECALL_LIMIT = 20
RAG_TOP_K = 1


# ==================== 初始化 ====================
def init_model():
    """加载基模型（无需微调，参数填写用基模型即可）"""
    print("📦 加载基模型...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, padding_side="left", trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH, device_map={"": DEVICE}, torch_dtype=torch.bfloat16, trust_remote_code=True
    )
    set_seed(2024)
    model.eval()
    print("✅ 基模型加载完成")
    return tokenizer, model


def init_rag():
    """初始化 RAG 客户端 + BGE 重排序器"""
    print("📦 初始化 RAG 客户端...")
    openai_client = OpenAI(base_url=OPENAI_BASE_URL, api_key=OPENAI_API_KEY)
    milvus_client = MilvusClient(uri=MILVUS_URI, db_name=MILVUS_DB)
    reranker = CrossEncoder(RERANKER_MODEL, max_length=512, device=RERANKER_DEVICE)
    print("✅ RAG 客户端初始化完成")
    return openai_client, milvus_client, reranker


def load_tool_library():
    """加载工具参数定义库"""
    with open(TOOLS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    algorithms = data.get("algorithms", data) if isinstance(data, dict) else data

    tool_map = {}
    for tool in algorithms:
        name = tool.get("displayName", "")
        if name:
            if name not in tool_map or tool.get("id", "").startswith("native:"):
                tool_map[name] = tool
    print(f"✅ 工具库加载完成，共 {len(tool_map)} 个工具")
    return tool_map


# 纯噪声参数（GDAL 命令行透传、内部选项），绝不出现在提示词中
_NOISE_PARAMS = {
    "OPTIONS", "CREATION_OPTIONS", "EXTRA", "NO_MASK", "MASK_LAYER",
    "INPUT_FIELDS", "OVERLAY_FIELDS", "OVERLAY_FIELDS_PREFIX",
    "SEPARATE_DISJOINT", "GRID_SIZE", "SORT_EXPRESSION", "SORT_ASCENDING",
    "SORT_NULLS_FIRST", "GROUP_FIELDS", "MODULUS",
}


def get_tool_params(tool_name, tool_map):
    """获取工具的核心参数字典。过滤掉噪声参数，只保留用户可设置的参数。"""
    aliases = {
        "Select by expression": "Extract by expression",
    }
    resolved = aliases.get(tool_name, tool_name)
    tool = tool_map.get(resolved)
    if tool:
        params = {}
        for p in tool.get("parameters", []):
            name = p["name"]
            if name in _NOISE_PARAMS:
                continue
            params[name] = {
                "description": p.get("description", ""),
                "type": p.get("type", ""),
            }
        return params, resolved
    print(f"⚠️ 未找到工具: {tool_name}")
    return {}, tool_name


# ==================== RAG 检索 ====================
def emb_text(text, client):
    """生成文本嵌入"""
    return client.embeddings.create(input=text, model=EMBEDDING_MODEL).data[0].embedding


def get_parameter_examples(subtask, tool_name, openai_client, milvus_client, reranker, top_k=1):
    """基于精确工具匹配 + 子任务语义相似度获取参数填写案例（召回10个 → BGE重排序 → 返回top_k）"""
    try:
        res = milvus_client.search(
            collection_name=MILVUS_COLLECTION,
            data=[emb_text(subtask, openai_client)],
            anns_field="Subtask_dense",
            filter=f'Tool == "{tool_name}"',
            limit=5,
            output_fields=["Subtask", "Tool", "Tool_description", "Parameters", "Reason"],
        )

        if not res or not res[0]:
            print(f"⚠️ 未检索到相关案例（工具名: {tool_name}）")
            return []

        # BGE重排序：组合 Subtask + Tool_description + Reason 进行重排序
        documents = [
            f"{item['entity']['Subtask']} | {item['entity']['Tool_description']} | {item['entity']['Reason']}"
            for item in res[0]
        ]
        query_pairs = [[subtask, doc] for doc in documents]
        scores = reranker.predict(query_pairs)
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]

        examples = []
        example_keys = set()
        for idx in top_indices:
            entity = res[0][idx]["entity"]
            raw_params = entity["Parameters"]
            if isinstance(raw_params, str):
                params_dict = json.loads(raw_params)
            else:
                params_dict = raw_params
            params_str = json.dumps(params_dict, indent=2, ensure_ascii=False)
            examples.append(
                f"Example {len(examples)+1}:\n"
                f"Subtask: {entity['Subtask']}\n"
                f"Tool: {entity['Tool']}\n"
                f"Parameters:\n{params_str}\n"
                f"Reason: {entity['Reason']}\n"
            )
            # 收集 top-1 范例的参数键名，用于过滤工具定义
            if idx == top_indices[0]:
                example_keys = set(params_dict.keys())
        return examples, example_keys
    except Exception as e:
        print(f"❌ RAG 检索失败: {e}")
        return [], set()


# ==================== 参数生成 ====================
def generate_parameters(subtask, tool_name, tool_params, examples, example_keys, original_task, tokenizer, model):
    """生成参数 JSON"""
    gc.collect()
    torch.cuda.empty_cache()

    examples_str = "\n\n".join(examples) if examples else "No similar examples found."

    # 只展示范例中出现过的参数定义，避免引入额外参数
    if tool_params and example_keys:
        tool_params_lines = []
        for pname in sorted(example_keys):
            if pname in tool_params:
                pinfo = tool_params[pname]
                tool_params_lines.append(f"  - {pname}: {pinfo['description']} (type: {pinfo['type']})")
        tool_params_desc = "\n".join(tool_params_lines) if tool_params_lines else "  (follow the reference example keys)"
    else:
        tool_params_desc = "  (Tool parameter definitions not available — follow the reference example keys exactly)"

    prompt = f"""Role: You are an expert GIS analyst. Fill in the parameter values for a QGIS tool to accomplish a specific subtask. Think carefully about each value — do NOT blindly copy the reference example.

## 1. Task Context
Overall Goal (provides thresholds, constraints, and domain knowledge):
{original_task}

Your Current Subtask (the specific operation you are parameterizing right now):
{subtask}

## 2. Parameter Definitions
These are the parameters this tool accepts. Your output MUST include ALL of these keys:
{tool_params_desc}

## 3. Reference Example
A similar subtask using the same tool, showing the expected key structure and value style:
{examples_str}

## 4. How to Reason About Each Parameter
Before writing the JSON, think through these questions silently (do NOT output your thinking, only output the JSON):

**For parameter key selection:** Which keys appear in the Reference Example? Are those keys sufficient for your subtask, or does your subtask require additional keys from the Parameter Definitions?

**For file path parameters (source, sink, multilayer, rasterDestination):** What type of data does this subtask need? Write a descriptive placeholder like "Please input DEM raster layer path". Wrap file paths in square brackets [ ].

**For numeric parameters:** Does the Overall Goal explicitly assign a specific value to this parameter? If yes, use that value. If not, what value does the Reference Example use, and is it a reasonable default for your subtask? Do NOT blindly copy numbers — verify they make sense for your context.

**For expression parameters (EXPRESSION, FORMULA):** What thresholds or logic does the Overall Goal describe? How do you translate that into QGIS expression syntax? Use double quotes for field names ("band@1"), UPPERCASE for logical operators (AND, OR, NOT). Study how the Reference Example writes expressions and follow the same style.

**For enum/boolean parameters:** What does each option mean? Which option fits your subtask? Use the exact value as it appears in the Reference Example or Parameter Definitions.

**Self-check:** Are you copying a value only because the example has it, or because it's the right value for THIS subtask? If the example's subtask is about landslide risk but yours is about solar potential, would the same parameter values still apply?

## 5. Output
Output ONLY the valid JSON object (no explanations, no markdown, no thinking tags):
{{"""


    try:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=8192)
        inputs = {k: v.to(model.device) for k, v in inputs.items()}

        with torch.cuda.device(model.device):
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=500,
                    temperature=0.2,
                    do_sample=True,
                    top_p=0.5,
                    repetition_penalty=1.05,
                    pad_token_id=tokenizer.pad_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                )

        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        generated = response[len(prompt):].strip()
        if not generated.startswith("{"):
            generated = "{" + generated

        del inputs, outputs
        torch.cuda.empty_cache()
        torch.cuda.synchronize()

        return parse_json_parameters(generated)

    except Exception as e:
        print(f"❌ 生成失败: {e}")
        torch.cuda.empty_cache()
        return {"error": str(e)}


def parse_json_parameters(text):
    """健壮解析 JSON 参数"""
    for suffix in ["<|eot_id|>", "[/INST]", "'''", "```", "<|end|>", "<|endoftext|>"]:
        if suffix in text:
            text = text.split(suffix)[0]
    text = text.strip()

    if text.count("{") > 1:
        first = text.find("{")
        depth = 0
        for i, ch in enumerate(text[first:], first):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    text = text[first:i + 1]
                    break

    if "{" in text and "}" in text:
        start = text.find("{")
        depth = 0
        end = start
        for i, ch in enumerate(text[start:], start):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        json_str = text[start:end]

        for attempt in [
            lambda s: json.loads(s),
            lambda s: json.loads(s.replace("'", '"')),
            lambda s: json.loads(re.sub(r"(\{|,)\s*([a-zA-Z_]\w*)\s*:", r'\1"\2":', s)),
        ]:
            try:
                return attempt(json_str)
            except Exception:
                continue

    print(f"⚠️ JSON 解析失败: {text[:200]}")
    return {"parse_error": "Invalid JSON", "raw_text": text[:200]}


# ==================== 主流程 ====================
def process_task(name, flattened_file, ts_output_file, tokenizer, model, openai_client, milvus_client, reranker, tool_map):
    """处理单个任务"""
    with open(flattened_file, "r", encoding="utf-8") as f:
        flat_data = json.load(f)
    with open(ts_output_file, "r", encoding="utf-8") as f:
        ts_results = json.load(f)

    original_task = flat_data.get("original_task", "")
    subtasks = flat_data.get("subtasks", [])

    print(f"\n{'='*60}")
    print(f"📄 {name}: {original_task[:80]}...")
    print(f"📊 子任务数: {len(ts_results)}")

    results = []
    total = len(ts_results)

    for i, ts_entry in enumerate(ts_results):
        subtask = ts_entry["subtask"]
        tool_name = ts_entry["final_tool"]
        task_id = subtasks[i]["id"] if i < len(subtasks) else i + 1

        print(f"\n[{i+1}/{total}] #{task_id} {subtask[:70]}...")
        print(f"  Tool: {tool_name}")

        tool_params, resolved_name = get_tool_params(tool_name, tool_map)
        if not tool_params:
            results.append({
                "id": task_id,
                "subtask": subtask,
                "tool": tool_name,
                "parameters": {"error": "Tool not found in library"},
            })
            continue

        examples, example_keys = get_parameter_examples(subtask, resolved_name, openai_client, milvus_client, reranker, top_k=RAG_TOP_K)
        print(f"  RAG: {len(examples)} examples retrieved, keys={example_keys}")

        generated = generate_parameters(subtask, resolved_name, tool_params, examples, example_keys, original_task, tokenizer, model)
        print(f"  Generated keys: {list(generated.keys()) if isinstance(generated, dict) else 'ERROR'}")

        results.append({
            "id": task_id,
            "subtask": subtask,
            "tool": tool_name,
            "parameters": generated,
        })
        gc.collect()
        torch.cuda.empty_cache()

    output_file = f"{name}_parameters.json"
    output = {"original_task": original_task, "results": results}
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    ok = sum(1 for r in results if "error" not in str(r.get("parameters", "")))
    print(f"\n✅ {name} 完成 → {output_file}  ({ok}/{total} 成功)")


def main():
    # 初始化（只加载一次）
    tokenizer, model = init_model()
    openai_client, milvus_client, reranker = init_rag()
    tool_map = load_tool_library()

    tasks = [
        ("阿萨姆", "阿萨姆_flattened.json", "阿萨姆_ts_output.json"),
        # ("菲波", "菲波_flattened.json", "菲波_ts_output.json"),
    ]
    for name, flat, ts_out in tasks:
        process_task(name, flat, ts_out, tokenizer, model, openai_client, milvus_client, reranker, tool_map)

    print("\n🎉 全部完成.")


if __name__ == "__main__":
    main()

# """Role: You are an expert GIS analyst. Fill in the parameter values for a QGIS tool to accomplish a specific subtask.

# ## 1. Tool Parameter Definitions
# The tool accepts these parameters. Each parameter's type and description tells you what kind of value it expects:
# {tool_params_desc}

# ## 2. Task Context
# Overall Goal (provides thresholds, constraints, and domain knowledge):
# {original_task}

# Your Current Subtask (the specific operation you are parameterizing right now):
# {subtask}

# Use the Overall Goal to understand numeric thresholds and constraints. Use the Current Subtask to understand what this specific step needs to accomplish.

# ## 3. Reference Example
# Study this example carefully. It shows the CORRECT parameter keys and structure for a similar subtask using the same tool:
# {examples_str}

# ## 4. Step-by-Step Reasoning
# Think through these steps, then output ONLY the final JSON object:

# **Step A — Determine which parameter keys to output:**
# Look at the Reference Example. The keys it uses are the EXACT keys you must output. Do NOT add keys that aren't in the example, even if they appear in the Tool Parameter Definitions above. Do NOT omit any keys from the example.

# **Step B — For each key, determine the value:**
# - **File path parameters** (types: source, sink, multilayer, rasterDestination): Write a descriptive placeholder like "Please input DEM raster layer path" that explains WHAT file is needed. Put ALL file paths inside square brackets [ ].
# - **Numeric parameters**: COPY the exact number from the Reference Example. Only change it if the Task Context EXPLICITLY assigns a different value to THIS specific parameter. Do NOT copy numbers from the Task Context into unrelated parameters.
# - **Expression parameters** (EXPRESSION, FORMULA): If the Reference Example's subtask matches your subtask, COPY the expression character-for-character. If your subtask requires different logic, construct the expression using thresholds from the Task Context, matching the expression STYLE of the example (field references like "band@1", logical operators like AND/OR).
# - **Enum/boolean parameters**: COPY the exact value from the Reference Example.

# **Step C — Self-check before output:**
# - Are ALL keys from the Reference Example present? If not, go back to Step B.
# - Did you add any extra keys not in the Reference Example? If yes, remove them.
# - Are all file paths inside square brackets [ ]?

# ## 5. Output
# Output ONLY the valid JSON object (no explanations, no markdown):
# {{"""