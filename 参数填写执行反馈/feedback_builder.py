#!/usr/bin/env python3
"""
Feedback Prompt Builder.

Constructs structured feedback prompts for the LLM to regenerate corrected
parameters after a QGIS execution failure. Integrates error rule matching
results, previous generated parameters, and RAG examples into a prompt that
enables the model to understand and fix its mistakes.
"""

import json
from typing import Dict, List, Optional

from error_rules import match_error, extract_last_error_line


# =====================================================================
# Initial Generation Prompt (no prior feedback)
# =====================================================================

def build_initial_prompt(
    subtask: str,
    tool_name: str,
    tool_params: Dict,
    examples: List[str],
    example_keys: set,
    original_task: str,
) -> str:
    """
    Build the initial parameter generation prompt (first attempt, no feedback).
    """
    examples_str = "\n\n".join(examples) if examples else "No similar examples found."

    # Only show parameters that appear in the reference example
    if tool_params and example_keys:
        tool_params_lines = []
        for pname in sorted(example_keys):
            if pname in tool_params:
                pinfo = tool_params[pname]
                tool_params_lines.append(f"  - {pname}: {pinfo['description']} (type: {pinfo['type']})")
        tool_params_desc = "\n".join(tool_params_lines) if tool_params_lines else "  (follow the reference example keys)"
    else:
        tool_params_desc = "  (Tool parameter definitions not available — follow the reference example keys exactly)"

    prompt = f"""Role: You are an expert GIS analyst. Fill in the parameter values for a QGIS tool to accomplish a specific subtask. Think carefully about each value before writing — do NOT blindly copy the reference example.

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
    return prompt


# =====================================================================
# Feedback Prompt (after execution failure)
# =====================================================================

def build_feedback_prompt(
    subtask: str,
    tool_name: str,
    tool_params: Dict,
    examples: List[str],
    example_keys: set,
    original_task: str,
    previous_parameters: Dict,
    error_message: str,
    attempt_number: int,
) -> str:
    """
    Build a feedback prompt for parameter regeneration after an execution error.
    """
    # Match error against the rule base
    last_line = extract_last_error_line(error_message)
    matched = match_error(last_line)

    examples_str = "\n\n".join(examples) if examples else "No similar examples found."

    previous_params_json = json.dumps(previous_parameters, indent=2, ensure_ascii=False)

    if tool_params and example_keys:
        tool_params_lines = []
        for pname in sorted(example_keys):
            if pname in tool_params:
                pinfo = tool_params[pname]
                tool_params_lines.append(f"  - {pname}: {pinfo['description']} (type: {pinfo['type']})")
        tool_params_desc = "\n".join(tool_params_lines) if tool_params_lines else "  (follow the reference example keys)"
    else:
        tool_params_desc = "  (Tool parameter definitions not available — follow the reference example keys exactly)"

    prompt = f"""Role: You are an expert GIS analyst. Your previous parameter output caused a QGIS execution error. Carefully analyze the error and regenerate CORRECTED parameters. This is attempt #{attempt_number}.

## 1. Task Context
Overall Goal (provides thresholds, constraints, and domain knowledge):
{original_task}

Your Current Subtask:
{subtask}

## 2. Parameter Definitions
These are the parameters this tool accepts. Your output MUST include ALL of these keys:
{tool_params_desc}

## 3. Reference Example (CORRECT format to follow)
{examples_str}

## 4. Error Analysis
--- Your Previous (FAILED) Output ---
{previous_params_json}

--- QGIS Execution Error ---

Error Explanation: {matched['explanation']}

--- Fix Guidance ---
{matched['fix_guidance']}

## 5. Output
Output ONLY the valid corrected JSON object (no explanations, no markdown, no thinking tags):
{{"""
    return prompt

# Error Message: {matched['raw_error']}
# =====================================================================
# Result Display Helper
# =====================================================================

def format_params_for_display(params: Dict) -> str:
    """Format parameters for user-friendly terminal display."""
    return json.dumps(params, indent=2, ensure_ascii=False)


def format_error_for_display(matched: Dict) -> str:
    """Format matched error information for user-friendly terminal display."""
    lines = [
        "=" * 60,
        f"Error Category: {matched['category']}",
        f"Raw Error:      {matched['raw_error']}",
        "-" * 60,
        f"Explanation: {matched['explanation']}",
        "-" * 60,
        f"Fix Guidance: {matched['fix_guidance']}",
        "=" * 60,
    ]
    return "\n".join(lines)
