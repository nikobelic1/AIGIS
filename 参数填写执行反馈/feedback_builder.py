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

    Args:
        subtask: The current subtask description.
        tool_name: The selected QGIS tool display name.
        tool_params: The tool's parameter definitions {name: {description, type}}.
        examples: RAG-retrieved parameter examples as formatted strings.
        original_task: The original high-level task context.

    Returns:
        A formatted prompt string for the LLM.
    """
    examples_str = "\n\n".join(examples) if examples else "No similar examples found."

    # 只展示范例中出现过的参数定义
    if tool_params and example_keys:
        tool_params_lines = []
        for pname in sorted(example_keys):
            if pname in tool_params:
                pinfo = tool_params[pname]
                tool_params_lines.append(f"  - {pname}: {pinfo['description']} (type: {pinfo['type']})")
        tool_params_desc = "\n".join(tool_params_lines) if tool_params_lines else "  (follow the reference example keys)"
    else:
        tool_params_desc = "  (Tool parameter definitions not available — follow the reference example keys exactly)"

    prompt = f"""Role: You are an expert GIS analyst. Fill in the parameter values for a QGIS tool to accomplish a specific subtask.

## 1. Parameter Definitions (only the parameters you need to fill)
{tool_params_desc}

## 2. Task Context
Overall Goal (provides thresholds, constraints, and domain knowledge):
{original_task}

Your Current Subtask (the specific operation you are parameterizing right now):
{subtask}

Use the Overall Goal to understand numeric thresholds and constraints. Use the Current Subtask to understand what this specific step needs to accomplish.

## 3. Reference Example
Study this example carefully. It shows the CORRECT parameter keys and structure for a similar subtask using the same tool:
{examples_str}

## 4. Step-by-Step Reasoning
Think through these steps, then output ONLY the final JSON object:

**Step A — Determine which parameter keys to output:**
Look at the Reference Example. The keys it uses are the EXACT keys you must output. Do NOT add keys that aren't in the example, even if they appear in the Tool Parameter Definitions above. Do NOT omit any keys from the example.

**Step B — For each key, determine the value:**
- **File path parameters** (types: source, sink, multilayer, rasterDestination): Write a descriptive placeholder like "Please input DEM raster layer path" that explains WHAT file is needed. Put ALL file paths inside square brackets [ ].
- **Numeric parameters**: COPY the exact number from the Reference Example. Only change it if the Task Context EXPLICITLY assigns a different value to THIS specific parameter. Do NOT copy numbers from the Task Context into unrelated parameters.
- **Expression parameters** (EXPRESSION, FORMULA): If the Reference Example's subtask matches your subtask, COPY the expression character-for-character. If your subtask requires different logic, construct the expression using thresholds from the Task Context, matching the expression STYLE of the example (field references like "band@1", logical operators like AND/OR, NOT).
- **Enum/boolean parameters**: COPY the exact value from the Reference Example.

**Step C — Self-check before output:**
- Are ALL keys from the Reference Example present? If not, go back to Step B.
- Did you add any extra keys not in the Reference Example? If yes, remove them.
- Are all file paths inside square brackets [ ]?

## 5. Output
Output ONLY the valid JSON object (no explanations, no markdown):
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

    This prompt contains:
      1. The original task context (anchoring)
      2. The previous (failed) parameters as a negative example
      3. The error message, interpreted through the error rule base
      4. Actionable fix guidance from the rule base
      5. Reference examples as positive anchors

    Args:
        subtask: The current subtask description.
        tool_name: The selected QGIS tool display name.
        tool_params: The tool's parameter definitions.
        examples: RAG-retrieved parameter examples.
        original_task: The original high-level task context.
        previous_parameters: The previously generated (failed) parameter dict.
        error_message: The error message extracted from QGIS execution.
        attempt_number: Current retry attempt number (1, 2, 3...).

    Returns:
        A formatted feedback prompt string for the LLM.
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

    prompt = f"""Role: You are an expert GIS analyst. Your previous parameter output caused a QGIS execution error. Fix the error and regenerate CORRECTED parameters.

## 1. Parameter Definitions (only the parameters you need to fill)
{tool_params_desc}

## 2. Task Context
Overall Goal (provides thresholds, constraints, and domain knowledge):
{original_task}

Your Current Subtask:
{subtask}

## 3. Reference Example (CORRECT format to follow)
{examples_str}

## 4. Error Analysis
--- Your Previous (FAILED) Output ---
{previous_params_json}

--- QGIS Execution Error ---
Error Message: {matched['raw_error']}
Error Category: {matched['category']}
Error Explanation: {matched['explanation']}

--- Fix Guidance ---
{matched['fix_guidance']}

## 5. Step-by-Step Reasoning
Think through these steps, then output ONLY the final JSON object:

**Step A — Understand the error:**
Read the Error Explanation and Fix Guidance above. Identify WHICH parameter(s) caused the error and WHY. This is attempt #{attempt_number} — learn from the previous failure.

**Step B — Determine parameter keys:**
Look at the Reference Example. The keys it uses are the EXACT keys you must output. Do NOT add or omit keys.

**Step C — For each key, determine the corrected value:**
- **Parameters mentioned in Fix Guidance**: Apply the fix EXACTLY as described.
- **File path parameters** (types: source, sink, multilayer, rasterDestination): If the error was "file not found", use an ACTUAL filename (e.g., "dem.tif", "roads.shp") instead of a placeholder. Otherwise use descriptive placeholders inside square brackets [ ].
- **Expression parameters**: Fix syntax errors — field names in double quotes ("band@1"), logical operators in UPPERCASE (AND, OR, NOT), balanced parentheses. If the Reference Example's subtask matches yours, COPY its correct expression.
- **Numeric parameters**: Ensure correct type (number without quotes). COPY values from the Reference Example unless the Task Context explicitly specifies different values.
- **Unchanged parameters**: Keep the same values from your previous output if they were not the cause of the error.

**Step D — Self-check before output:**
- Did you address the specific error from the Fix Guidance? If not, go back to Step C.
- Are ALL keys from the Reference Example present? No extra keys?
- Are all file paths in square brackets [ ]?

## 6. Output
Output ONLY the valid JSON object (no explanations, no markdown):
{{"""
    return prompt


# =====================================================================
# User Modification Prompt
# =====================================================================

def build_user_modification_prompt(
    subtask: str,
    tool_name: str,
    tool_params: Dict,
    examples: List[str],
    example_keys: set,
    original_task: str,
    previous_parameters: Dict,
    user_feedback: str,
) -> str:
    """
    Build a prompt for parameter regeneration based on user-provided modifications.

    Args:
        subtask: The current subtask description.
        tool_name: The selected QGIS tool display name.
        tool_params: The tool's parameter definitions.
        examples: RAG-retrieved parameter examples.
        original_task: The original high-level task context.
        previous_parameters: The previously generated parameter dict.
        user_feedback: The user's modification instructions.

    Returns:
        A formatted prompt string for the LLM.
    """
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

    prompt = f"""Role: You are an expert GIS analyst. The user has reviewed your parameter output and requested specific modifications. Regenerate the parameters incorporating the user's feedback.

## 1. Parameter Definitions (only the parameters you need to fill)
{tool_params_desc}

## 2. Task Context
Overall Goal:
{original_task}

Your Current Subtask:
{subtask}

## 3. Reference Example (CORRECT format to follow)
{examples_str}

## 4. User Modification Request
--- Your Previous Output ---
{previous_params_json}

--- User's Requested Changes ---
{user_feedback}

## 5. Step-by-Step Reasoning
Think through these steps, then output ONLY the final JSON object:

**Step A — Understand the request:**
Read the User's Requested Changes carefully. Identify WHICH parameter(s) need to change and HOW they should change.

**Step B — Determine parameter keys:**
Look at the Reference Example. The keys it uses are the EXACT keys you must output. Do NOT add or omit keys.

**Step C — For each key, determine the value:**
- **Parameters the user asked to change**: Apply the user's requested modifications EXACTLY as described.
- **All other parameters**: Keep the exact same values from your Previous Output — do NOT change them.
- **File path parameters**: If the user specified a filename, use it. Otherwise use a descriptive placeholder inside square brackets [ ].
- **Expression parameters**: Use double quotes for field names ("band@1"), UPPERCASE for logical operators (AND, OR, NOT).

**Step D — Self-check before output:**
- Did you apply ALL of the user's requested changes? If not, go back to Step C.
- Did you accidentally change any parameter the user did NOT ask to change? If yes, revert it.
- Are ALL keys from the Reference Example present?
- Are all file paths in square brackets [ ]?

## 6. Output
Output ONLY the valid JSON object (no explanations, no markdown):
{{"""
    return prompt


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
