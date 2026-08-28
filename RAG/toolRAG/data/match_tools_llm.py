"""
LLM-based subtask-to-tool matching. All 423 tools kept, 50 subtasks/batch.
"""
import json, re, time, os, random
from openai import OpenAI
from collections import defaultdict

TASK_CORPUS = "/home/wzy/大论文实验补齐/RAG/taskRAG/data/taskCorpus_with_content.json"
TOOLS_PATH = "/home/wzy/大论文实验补齐/model/parameter/data/qgis_tools_filtered.json"
OUTPUT = "/home/wzy/大论文实验补齐/RAG/toolRAG/data/subtask_tool_matched.json"
PROGRESS = "/home/wzy/大论文实验补齐/RAG/toolRAG/data/matching_progress.json"

BATCH_SIZE = 50

client = OpenAI(
    base_url="https://yunwu.ai/v1",
    api_key="sk-5ETFYf2Kqak97BwHEjfrcu4aj8LGQrovGmtaRGVn27AKuDsf"
)

# Pre-screening: filter out obviously non-tool subtasks
NON_TOOL_PATTERNS = [
    r'\b(collect|gather|acquire|obtain|download|retrieve|fetch|procure)\b',
    r'\b(field\s+(survey|work|visit|observation|measurement)|ground\s+truth|in\s*situ)\b',
    r'\b(propose|recommend|develop\s+(strategy|plan|policy)|implement\s+(policy|plan|strategy)|mitigation\s+(strategy|plan|measure))\b',
    r'\b(assess\s+(the\s+)?impact|evaluate\s+(the\s+)?(effectiveness|impact)|conduct\s+(an?\s+)?(environmental\s+)?assessment)\b',
    r'\b(literature\s+review|review\s+(the\s+)?literature|prepare\s+(a\s+)?report|write\s+(a\s+)?report)\b',
    r'\b(stakeholder|community\s+engagement|public\s+participation|consult(ation)?\s+with)\b',
    r'\b(deploy\s+(the\s+)?(model|system|application)|integrate\s+(the\s+)?(model|system))\b',
]

TOOL_PATTERNS = [
    r'\b(buffer|clip|intersect|merge|dissolve|union|split|join)\b',
    r'\b(raster|vector|polygon|line|point|layer|feature|geometry|pixel|cell|grid|DEM|DTM|DSM|elevation)\b',
    r'\b(classif|reclassif|threshold|segment)\b',
    r'\b(calculat|comput|measur|estimat|determin|quantif|count|sum|average)\b',
    r'\b(NDVI|NDWI|NBR|EVI|SAVI|vegetation\s+index|spectral|band)\b',
    r'\b(slope|aspect|hillshade|contour|terrain|topographic|relief|roughness)\b',
    r'\b(projection|CRS|coordinate|reproject|warp|georeference|transform)\b',
    r'\b(interpolat|kriging|IDW|spline|TIN|surface)\b',
    r'\b(map(ping)?|visualiz|display|render|overlay)\b',
    r'\b(boundary|extent|area|distance|perimeter|length|volume|size)\b',
    r'\b(filter|mask|extract|select|query|subset|sample)\b',
    r'\b(hydrolog|watershed|flow\s+(direction|accumulation)|drainage|runoff)\b',
    r'\b(statistics|histogram|zonal|distribution|density|hotspot|cluster)\b',
    r'\b(convert|resample|resize|align|snap|register|reproject)\b',
    r'\b(network|route|path|shortest|service\s+area|distance\s+matrix)\b',
    r'\b(heatmap|kernel|interpolat|contour|isoline)\b',
]

def load_all():
    with open(TASK_CORPUS, 'r', encoding='utf-8') as f:
        tasks = json.load(f)
    with open(TOOLS_PATH, 'r', encoding='utf-8') as f:
        tools = json.load(f)['algorithms']
    return tasks, tools

def parse_and_filter(tasks):
    entries = []
    kept = skipped = 0
    for idx, item in enumerate(tasks):
        for line in item['SubTasks'].strip().split('\n'):
            line = line.strip()
            if not line:
                continue
            m = re.match(r'\s*\d+\.\s*(.*)', line)
            text = m.group(1).strip() if m else line
            if not text:
                continue
            text_lower = text.lower()
            is_non_tool = any(re.search(p, text_lower) for p in NON_TOOL_PATTERNS)
            is_tool = any(re.search(p, text_lower) for p in TOOL_PATTERNS)
            if is_non_tool and not is_tool:
                skipped += 1
                continue
            entries.append({
                'task_idx': idx,
                'task_name': item['Task'],
                'subtask_text': text
            })
            kept += 1
    print(f"  Pre-screened: {kept} kept, {skipped} filtered")
    return entries

def build_tools_catalog(tools):
    """精简：只保留首句描述，保留全部423工具"""
    lines = []
    for t in tools:
        name = t['displayName']
        desc = re.sub(r'<[^>]+>', '', t['shortHelpString'].strip())
        first_sent = desc.split('.')[0][:100].strip()
        lines.append(f"- {name}: {first_sent}.")
    chars = sum(len(l) for l in lines)
    print(f"  Tool catalog: {len(lines)} tools, {chars} chars (~{chars//3} tokens)")
    return "\n".join(lines)

def match_batch(batch_texts, tools_catalog):
    subtask_list = "\n".join(f"{i+1}. {t}" for i, t in enumerate(batch_texts))

    prompt = f"""You are a QGIS tool expert. For each subtask, pick the ONE most appropriate QGIS tool from the catalog. If NO tool fits, output "NONE".

Rules:
- Only pick a tool that DIRECTLY performs the described GIS operation
- Data downloading, field surveys, policy planning → NONE
- Don't match by keyword overlap alone — verify semantic meaning
- If unsure → NONE

Return a JSON array:
[{{"index":1,"tool":"ExactToolName","desc":"2-4 sentences on how this tool does the task"}}, ...]
If NONE: {{"index":N,"tool":"NONE","desc":"No suitable QGIS tool available."}}

=== QGIS TOOLS ===
{tools_catalog}

=== SUBTASKS ===
{subtask_list}"""

    for attempt in range(3):
        try:
            resp = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=6000
            )
            content = resp.choices[0].message.content.strip()
            if content.startswith("```"):
                lines = content.split("\n")
                content = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
            return json.loads(content)
        except Exception as e:
            if attempt < 2:
                time.sleep(2)
            else:
                print(f"FAIL({e.__class__.__name__})", end="", flush=True)
                return []

def main():
    print("=" * 60)
    print("LLM Tool Matching — 50/batch, all 423 tools")
    print("=" * 60)

    tasks, tools = load_all()
    print(f"  Tasks: {len(tasks)}, Tools: {len(tools)}")

    entries = parse_and_filter(tasks)
    tools_catalog = build_tools_catalog(tools)

    tool_lookup = {t['displayName'].lower(): t for t in tools}

    unique_texts = list(set(e['subtask_text'] for e in entries))
    print(f"  Unique subtasks: {len(unique_texts)}")

    # Fresh start
    if os.path.exists(PROGRESS):
        os.remove(PROGRESS)
    match_map = {}

    total_batches = (len(unique_texts) + BATCH_SIZE - 1) // BATCH_SIZE
    print(f"  Batches: {total_batches}")

    for bi in range(total_batches):
        start = bi * BATCH_SIZE
        chunk = unique_texts[start:start + BATCH_SIZE]
        bn = bi + 1
        print(f"  [{bn}/{total_batches}] ", end="", flush=True)

        results = match_batch(chunk, tools_catalog)
        for r in results:
            idx = r['index'] - 1
            if 0 <= idx < len(chunk):
                sub = chunk[idx]
                tn = r['tool'].strip()
                desc = r['desc'].strip()
                if tn.upper() == "NONE":
                    match_map[sub] = None
                else:
                    t = tool_lookup.get(tn.lower())
                    match_map[sub] = {
                        'tool_name': tn,
                        'tool_description': desc,
                        'tool_id': t['id'] if t else 'unknown'
                    }

        if bn % 5 == 0:
            with open(PROGRESS, 'w') as f:
                json.dump({'match_map': match_map}, f, ensure_ascii=False)

        time.sleep(0.15)

    # Build output
    print("\n\nBuilding output...")
    output = []
    excluded = 0
    for entry in entries:
        m = match_map.get(entry['subtask_text'])
        if m is None:
            excluded += 1
            continue
        content = (
            f"Task: {entry['task_name']}\n"
            f"SubTask: {entry['subtask_text']}\n"
            f"Tool:{m['tool_name']}\n"
            f"Tool_description: {m['tool_description']}"
        )
        output.append({
            "Task": entry['task_name'],
            "Subtask": entry['subtask_text'],
            "Tool": m['tool_name'],
            "Tool_description": m['tool_description'],
            "Content": content
        })

    print(f"  Output: {len(output)}, Excluded: {excluded}")

    tc = defaultdict(int)
    for o in output:
        tc[o['Tool']] += 1
    print(f"  Tools used: {len(tc)}")
    print("  Top 15:")
    for name, cnt in sorted(tc.items(), key=lambda x: -x[1])[:15]:
        print(f"    {cnt:5d}  {name}")

    # Spot check
    print("\n=== Spot check ===")
    random.seed(42)
    for i, s in enumerate(random.sample(output, min(15, len(output)))):
        print(f"\n[{i+1}] {s['Subtask']}")
        print(f"    -> {s['Tool']}")
        print(f"    {s['Tool_description'][:120]}...")

    with open(OUTPUT, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"\nSaved to {OUTPUT}")
    print("Done!")

if __name__ == "__main__":
    main()
