#!/usr/bin/env python3
"""
Feedback-Based GIS Tool Parameter Intelligent Filling System.

Implements a closed-loop "generate → execute → feedback → regenerate" mechanism
for filling QGIS tool parameters. When the model-generated parameters cause
execution errors, the system extracts the error, matches it against a curated
QGIS error rule base, and constructs a structured feedback prompt that enables
the LLM to self-correct.

Usage:
    python3 generate_parameters_feedback.py <flattened.json> <ts_output.json>
                                            [--work-dir /path/to/data]
                                            [--output results.json]
                                            [--no-user-confirm]

Example:
    python3 generate_parameters_feedback.py 阿萨姆_flattened.json 阿萨姆_ts_output.json
    python3 generate_parameters_feedback.py 菲波_flattened.json 菲波_ts_output.json
    python3 generate_parameters_feedback.py task.json ts_out.json --no-user-confirm

Architecture:
    1. RAG Retrieval    → retrieve similar parameter examples
    2. LLM Generation   → generate parameters via prompt + RAG examples
    3. User Confirmation → user reviews/modifies/rejects parameters
    4. QGIS Execution   → processing.run(tool_id, params) with error capture
    5. Error Extraction → extract last line of error (key information)
    6. Rule Matching    → map error to category + explanation + fix guidance
    7. Feedback Prompt  → build prompt with error info for regeneration
    8. Retry Loop       → regenerate → user check → execute (max 3 retries)
    9. On Success       → record result, proceed to next subtask
"""

import json
import sys
import os
import gc
import re
import torch
from typing import Dict, List, Tuple, Optional, Any

from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from pymilvus import MilvusClient
from openai import OpenAI
from sentence_transformers import CrossEncoder

import config
from error_rules import match_error, extract_last_error_line
from qgis_executor import (
    init_qgis, exit_qgis,
    load_tool_library, get_tool_id_and_params,
    prepare_params_for_execution, execute_with_feedback_check,
)
from feedback_builder import (
    build_initial_prompt, build_feedback_prompt,
    build_user_modification_prompt,
    format_params_for_display, format_error_for_display,
)


# =====================================================================
# Initialization
# =====================================================================

def init_model():
    """Load the base LLM for parameter generation."""
    print("Loading base model...")
    tokenizer = AutoTokenizer.from_pretrained(
        config.MODEL_PATH, padding_side="left", trust_remote_code=True
    )
    model = AutoModelForCausalLM.from_pretrained(
        config.MODEL_PATH,
        device_map={"": config.DEVICE},
        torch_dtype=torch.bfloat16,
        trust_remote_code=True,
    )
    set_seed(2024)
    model.eval()
    print("Base model loaded.")
    return tokenizer, model


def init_rag():
    """Initialize RAG clients (Milvus + OpenAI embedding + BGE reranker)."""
    print("Initializing RAG clients...")
    openai_client = OpenAI(base_url=config.OPENAI_BASE_URL, api_key=config.OPENAI_API_KEY)
    milvus_client = MilvusClient(uri=config.MILVUS_URI, db_name=config.MILVUS_DB)
    reranker = CrossEncoder(config.RERANKER_MODEL, max_length=512, device=config.RERANKER_DEVICE)
    print("RAG clients initialized.")
    return openai_client, milvus_client, reranker


# =====================================================================
# RAG Retrieval
# =====================================================================

def emb_text(text: str, client: OpenAI) -> List[float]:
    """Generate text embedding via OpenAI API."""
    return client.embeddings.create(input=text, model=config.EMBEDDING_MODEL).data[0].embedding


def retrieve_parameter_examples(
    subtask: str,
    tool_name: str,
    openai_client: OpenAI,
    milvus_client: MilvusClient,
    reranker: CrossEncoder,
    top_k: int = None,
) -> List[str]:
    """
    基于精确工具匹配 + 子任务语义相似度获取参数填写案例（召回10个 → BGE重排序 → 返回top_k）。

    使用 Milvus search + filter 精确匹配工具名，仅在 Subtask_dense 字段做语义搜索。
    """
    if top_k is None:
        top_k = config.RAG_TOP_K

    try:
        res = milvus_client.search(
            collection_name=config.MILVUS_COLLECTION,
            data=[emb_text(subtask, openai_client)],
            anns_field="Subtask_dense",
            filter=f'Tool == "{tool_name}"',
            limit=10,
            output_fields=["Subtask", "Tool", "Tool_description", "Parameters", "Reason"],
        )

        if not res or not res[0]:
            print(f"  No RAG results found (tool: {tool_name}).")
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
                f"Example {len(examples) + 1}:\n"
                f"Subtask: {entity['Subtask']}\n"
                f"Tool: {entity['Tool']}\n"
                f"Tool Description: {entity['Tool_description']}\n"
                f"Parameters:\n{params_str}\n"
                f"Reason: {entity['Reason']}\n"
                f"(Relevance Score: {scores[idx]:.4f})"
            )
            if idx == top_indices[0]:
                example_keys = set(params_dict.keys())
        return examples, example_keys

    except Exception as e:
        print(f"  RAG retrieval failed: {e}")
        return [], set()


# =====================================================================
# LLM Parameter Generation
# =====================================================================

def generate_parameters_from_prompt(
    prompt: str,
    tokenizer: AutoTokenizer,
    model: AutoModelForCausalLM,
) -> Dict[str, Any]:
    """
    Generate parameter JSON from a prompt using the base LLM.

    Args:
        prompt: The formatted prompt string.
        tokenizer: Model tokenizer.
        model: Loaded LLM.

    Returns:
        Parsed parameter dict, or dict with "parse_error" key on failure.
    """
    gc.collect()
    torch.cuda.empty_cache()

    try:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=8192)
        inputs = {k: v.to(model.device) for k, v in inputs.items()}

        with torch.cuda.device(model.device):
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=500,
                    temperature=0.1,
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
        print(f"  LLM generation failed: {e}")
        torch.cuda.empty_cache()
        return {"error": str(e)}


def parse_json_parameters(text: str) -> Dict[str, Any]:
    """Robust JSON parsing for LLM-generated parameter text."""
    # Strip known suffix tokens
    for suffix in ["<|eot_id|>", "[/INST]", "'''", "```", "<|end|>", "<|endoftext|>"]:
        if suffix in text:
            text = text.split(suffix)[0]
    text = text.strip()

    # Find balanced JSON braces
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

    print(f"  JSON parse failed: {text[:200]}")
    return {"parse_error": "Invalid JSON", "raw_text": text[:200]}


# =====================================================================
# User Interaction
# =====================================================================

def ask_user_confirmation(
    subtask: str,
    tool_name: str,
    params: Dict,
    attempt: int,
    skip_user_confirm: bool = False,
) -> Tuple[bool, Optional[str]]:
    """
    Present generated parameters to the user for confirmation.

    Args:
        subtask: Current subtask description.
        tool_name: Selected tool name.
        params: Generated parameters JSON.
        attempt: Current attempt number (0 = initial, 1+ = retry).
        skip_user_confirm: If True, auto-approve without asking.

    Returns:
        Tuple of (approved, user_feedback):
          - approved: True if user confirms, False if user wants modification.
          - user_feedback: User's modification text (None if approved).
    """
    if skip_user_confirm:
        return True, None

    print("\n" + "=" * 60)
    if attempt == 0:
        print(f"GENERATED PARAMETERS for: {subtask[:80]}")
    else:
        print(f"REGENERATED PARAMETERS (Attempt #{attempt}) for: {subtask[:80]}")
    print(f"Tool: {tool_name}")
    print("-" * 60)
    print(format_params_for_display(params))
    print("=" * 60)

    while True:
        choice = input("\n[Y] Confirm & Execute  [M] Modify  [S] Skip this task\n> ").strip().lower()
        if choice in ("y", "yes", ""):
            return True, None
        elif choice in ("m", "modify"):
            feedback = input("Please describe the modification needed:\n> ").strip()
            if feedback:
                return False, feedback
            else:
                print("Modification description cannot be empty. Please try again.")
        elif choice in ("s", "skip"):
            print("Skipping this task.")
            return False, "__SKIP__"
        else:
            print("Invalid choice. Enter Y (confirm), M (modify), or S (skip).")


# =====================================================================
# Main Feedback Loop
# =====================================================================

def process_subtask_with_feedback(
    subtask: str,
    tool_name: str,
    task_id: int,
    original_task: str,
    tool_map: Dict,
    work_dir: str,
    tokenizer: AutoTokenizer,
    model: AutoModelForCausalLM,
    openai_client: OpenAI,
    milvus_client: MilvusClient,
    reranker: CrossEncoder,
    skip_user_confirm: bool = False,
) -> Dict[str, Any]:
    """
    Process a single subtask through the generate → confirm → execute → feedback loop.

    Args:
        subtask: Subtask description.
        tool_name: Selected QGIS tool display name.
        task_id: Sequential task identifier.
        original_task: Original high-level task context.
        tool_map: Tool library mapping.
        work_dir: Working directory for QGIS execution.
        tokenizer: Model tokenizer.
        model: Loaded LLM.
        openai_client: OpenAI client for embeddings.
        milvus_client: Milvus client for RAG.
        reranker: BGE reranker.
        skip_user_confirm: If True, skip interactive user confirmation.

    Returns:
        Result dict with keys: id, subtask, tool, tool_id, parameters,
        execution_success, execution_result, attempts, error_history.
    """
    print(f"\n{'=' * 60}")
    print(f"[Task {task_id}] {subtask[:80]}")
    print(f"  Tool: {tool_name}")

    # Step 1: Look up tool ID and parameter definitions
    tool_id, tool_params, resolved_name = get_tool_id_and_params(tool_name, tool_map)
    if tool_id is None:
        print(f"  SKIP: Tool '{tool_name}' not found in library.")
        return {
            "id": task_id,
            "subtask": subtask,
            "tool": tool_name,
            "tool_id": None,
            "parameters": {"error": "Tool not found in library"},
            "execution_success": False,
            "execution_result": None,
            "attempts": 0,
            "error_history": [],
        }

    print(f"  Tool ID: {tool_id}")

    # Step 2: RAG retrieval (reused across attempts)
    examples, example_keys = retrieve_parameter_examples(
        subtask, resolved_name, openai_client, milvus_client, reranker
    )
    print(f"  RAG: {len(examples)} examples retrieved, keys={example_keys}")

    # State for feedback loop
    current_params = None
    error_history = []
    final_execution_result = None
    execution_success = False

    # Step 3: Generate → Confirm → Execute → Feedback loop
    for attempt in range(config.MAX_RETRY_ATTEMPTS + 1):  # 0 = initial, 1-3 = retries
        # --- Build prompt ---
        if attempt == 0:
            prompt = build_initial_prompt(
                subtask, resolved_name, tool_params, examples, example_keys, original_task
            )
        else:
            # Build feedback prompt using last error
            last_error = error_history[-1]["error_message"]
            prompt = build_feedback_prompt(
                subtask, resolved_name, tool_params, examples, example_keys, original_task,
                current_params, last_error, attempt,
            )
            print(f"\n  --- Retry Attempt #{attempt} ---")

        # --- Generate parameters ---
        current_params = generate_parameters_from_prompt(prompt, tokenizer, model)

        if "error" in current_params or "parse_error" in current_params:
            print(f"  Generation failed: {current_params.get('error', current_params.get('parse_error'))}")
            error_history.append({
                "attempt": attempt,
                "stage": "generation",
                "error_message": str(current_params),
            })
            continue

        print(f"  Generated keys: {list(current_params.keys())}")

        # --- User confirmation ---
        approved, user_feedback = ask_user_confirmation(
            subtask, resolved_name, current_params, attempt, skip_user_confirm
        )

        if user_feedback == "__SKIP__":
            return {
                "id": task_id,
                "subtask": subtask,
                "tool": tool_name,
                "tool_id": tool_id,
                "parameters": current_params,
                "execution_success": False,
                "execution_result": None,
                "attempts": attempt + 1,
                "error_history": error_history,
                "skipped": True,
            }

        if not approved and user_feedback:
            # User requested modifications → regenerate with user feedback
            print(f"  User modification: {user_feedback[:80]}...")
            mod_prompt = build_user_modification_prompt(
                subtask, resolved_name, tool_params, examples, example_keys, original_task,
                current_params, user_feedback,
            )
            current_params = generate_parameters_from_prompt(mod_prompt, tokenizer, model)
            if "error" in current_params:
                print(f"  Modification generation failed.")
                continue
            print(f"  Modified keys: {list(current_params.keys())}")
            # Re-confirm after modification
            approved2, _ = ask_user_confirmation(
                subtask, resolved_name, current_params, attempt, skip_user_confirm
            )
            if not approved2:
                continue

        # --- Prepare parameters for execution ---
        exec_params = prepare_params_for_execution(current_params, work_dir)

        # --- Execute via QGIS ---
        print(f"  Executing {tool_id}...")
        success, result, error_summary = execute_with_feedback_check(
            tool_id, exec_params, work_dir
        )

        if success:
            print(f"  EXECUTION SUCCESS")
            execution_success = True
            final_execution_result = result
            break
        else:
            # --- Match error against rule base ---
            matched = match_error(error_summary)
            print(format_error_for_display(matched))

            error_history.append({
                "attempt": attempt,
                "stage": "execution",
                "error_message": error_summary,
                "error_category": matched["category"],
                "error_explanation": matched["explanation"],
                "fix_guidance": matched["fix_guidance"],
                "full_error": result.get("error", ""),
            })
            final_execution_result = result
            print(f"  Execution failed. Error category: {matched['category']}")

    # Step 4: Build final result
    return {
        "id": task_id,
        "subtask": subtask,
        "tool": tool_name,
        "tool_id": tool_id,
        "parameters": current_params,
        "execution_success": execution_success,
        "execution_result": final_execution_result,
        "attempts": len(error_history) + (1 if execution_success else 0),
        "error_history": error_history,
    }


# =====================================================================
# Main Entry Point
# =====================================================================

def process_task(
    name: str,
    flattened_file: str,
    ts_output_file: str,
    tokenizer: AutoTokenizer,
    model: AutoModelForCausalLM,
    openai_client: OpenAI,
    milvus_client: MilvusClient,
    reranker: CrossEncoder,
    tool_map: Dict,
    work_dir: str = None,
    skip_user_confirm: bool = False,
) -> str:
    """
    Process a complete task (flattened subtasks + tool selection output).

    Args:
        name: Task name (used for output file naming).
        flattened_file: Path to flattened JSON with original_task and subtasks.
        ts_output_file: Path to tool selection output JSON.
        ... (model/RAG clients)
        work_dir: Working directory for QGIS execution.
        skip_user_confirm: If True, skip interactive user confirmation.

    Returns:
        Path to the output JSON file.
    """
    with open(flattened_file, "r", encoding="utf-8") as f:
        flat_data = json.load(f)
    with open(ts_output_file, "r", encoding="utf-8") as f:
        ts_results = json.load(f)

    original_task = flat_data.get("original_task", "")
    subtasks = flat_data.get("subtasks", [])

    if work_dir is None:
        work_dir = os.path.dirname(os.path.abspath(flattened_file))

    print(f"\n{'=' * 60}")
    print(f"Processing: {name}")
    print(f"Original Task: {original_task[:80]}...")
    print(f"Subtask Count: {len(ts_results)}")
    print(f"Work Directory: {work_dir}")
    print(f"{'=' * 60}")

    results = []
    total = len(ts_results)
    success_count = 0
    fail_count = 0
    skip_count = 0

    for i, ts_entry in enumerate(ts_results):
        subtask = ts_entry["subtask"]
        tool_name = ts_entry["final_tool"]
        task_id = subtasks[i]["id"] if i < len(subtasks) else i + 1

        result = process_subtask_with_feedback(
            subtask=subtask,
            tool_name=tool_name,
            task_id=task_id,
            original_task=original_task,
            tool_map=tool_map,
            work_dir=work_dir,
            tokenizer=tokenizer,
            model=model,
            openai_client=openai_client,
            milvus_client=milvus_client,
            reranker=reranker,
            skip_user_confirm=skip_user_confirm,
        )
        results.append(result)

        if result.get("skipped"):
            skip_count += 1
        elif result.get("execution_success"):
            success_count += 1
        else:
            fail_count += 1

        gc.collect()
        torch.cuda.empty_cache()

        print(f"\n  Progress: {i + 1}/{total} | "
              f"Success: {success_count} | Failed: {fail_count} | Skipped: {skip_count}")

    # Build output
    output_file = f"{name}_parameters_feedback.json"
    output = {
        "original_task": original_task,
        "work_dir": work_dir,
        "total_subtasks": total,
        "success_count": success_count,
        "fail_count": fail_count,
        "skip_count": skip_count,
        "results": results,
    }
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    # Summary
    print(f"\n{'=' * 60}")
    print(f"TASK COMPLETE: {name} → {output_file}")
    print(f"  Total:   {total}")
    print(f"  Success: {success_count} ({100 * success_count / max(total, 1):.1f}%)")
    print(f"  Failed:  {fail_count} ({100 * fail_count / max(total, 1):.1f}%)")
    print(f"  Skipped: {skip_count}")
    print(f"{'=' * 60}")

    return output_file


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Feedback-Based GIS Tool Parameter Filling System"
    )
    parser.add_argument(
        "flattened_file",
        help="Path to flattened task JSON (contains original_task and subtasks)",
    )
    parser.add_argument(
        "ts_output_file",
        help="Path to tool selection output JSON (contains subtask and final_tool)",
    )
    parser.add_argument(
        "--work-dir", "-w",
        default=None,
        help="Working directory for QGIS execution (default: dir of flattened_file)",
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output JSON file path (default: auto-generated from task name)",
    )
    parser.add_argument(
        "--no-user-confirm",
        action="store_true",
        help="Skip interactive user confirmation (auto-approve all parameters)",
    )
    parser.add_argument(
        "--max-retries",
        type=int,
        default=None,
        help=f"Maximum regeneration attempts per subtask (default: {config.MAX_RETRY_ATTEMPTS})",
    )

    args = parser.parse_args()

    if args.max_retries is not None:
        config.MAX_RETRY_ATTEMPTS = args.max_retries

    # Extract task name from flattened filename
    task_name = os.path.splitext(os.path.basename(args.flattened_file))[0]
    # Remove common suffixes
    for suffix in ["_flattened", "_flat", "_task"]:
        if task_name.endswith(suffix):
            task_name = task_name[:-len(suffix)]
            break

    work_dir = args.work_dir or os.path.dirname(os.path.abspath(args.flattened_file))

    # --- Initialize all components ---
    print("=" * 60)
    print("FEEDBACK-BASED GIS TOOL PARAMETER FILLING SYSTEM")
    print("=" * 60)
    print(f"Task: {task_name}")
    print(f"Work Dir: {work_dir}")
    print(f"Max Retries: {config.MAX_RETRY_ATTEMPTS}")
    print(f"User Confirmation: {'OFF' if args.no_user_confirm else 'ON'}")
    print(f"Model: {config.MODEL_PATH}")
    print("=" * 60)

    tokenizer, model = init_model()
    openai_client, milvus_client, reranker = init_rag()
    tool_map = load_tool_library()

    # Initialize QGIS (headless mode)
    init_qgis()

    try:
        output_file = process_task(
            name=task_name,
            flattened_file=args.flattened_file,
            ts_output_file=args.ts_output_file,
            tokenizer=tokenizer,
            model=model,
            openai_client=openai_client,
            milvus_client=milvus_client,
            reranker=reranker,
            tool_map=tool_map,
            work_dir=work_dir,
            skip_user_confirm=args.no_user_confirm,
        )

        if args.output:
            os.rename(output_file, args.output)
            print(f"Output renamed to: {args.output}")

    finally:
        exit_qgis()

    print("\nAll done.")


if __name__ == "__main__":
    main()
