#!/usr/bin/env python3
"""
QGIS Processing Executor.

Wraps QGIS processing.run() with error capture, tool ID resolution,
and QGIS application lifecycle management.
"""

import os
import sys
import json
from typing import Dict, Tuple, Optional, Any

import config


# =====================================================================
# QGIS Application Lifecycle
# =====================================================================

_qgis_initialized = False


def init_qgis() -> None:
    """
    Initialize QGIS application in headless (offscreen) mode.

    This must be called once before any tool execution. Subsequent calls
    are no-ops if QGIS is already initialized.
    """
    global _qgis_initialized
    if _qgis_initialized:
        return

    os.environ["QGIS_PREFIX_PATH"] = config.QGIS_PREFIX_PATH
    os.environ["QT_QPA_PLATFORM"] = config.QT_QPA_PLATFORM
    sys.path.insert(0, config.QGIS_PYTHON_PATH)

    from qgis.core import QgsApplication
    from processing.core.Processing import Processing

    QgsApplication.setPrefixPath(os.environ["QGIS_PREFIX_PATH"], True)
    qgs = QgsApplication([], False)
    qgs.initQgis()

    import processing
    Processing.initialize()

    _qgis_initialized = True
    print("QGIS initialized in offscreen mode.")


def exit_qgis() -> None:
    """Shut down the QGIS application."""
    global _qgis_initialized
    if not _qgis_initialized:
        return

    from qgis.core import QgsApplication
    QgsApplication.exitQgis()
    _qgis_initialized = False
    print("QGIS shut down.")


# =====================================================================
# Tool Library
# =====================================================================

_tool_map: Optional[Dict[str, Dict]] = None


def load_tool_library(tools_file: str = None) -> Dict[str, Dict[str, Any]]:
    """
    Load the QGIS tool parameter definition library.

    Builds a mapping from displayName -> tool_info for O(1) lookup.
    Native tools (id starts with 'native:') take priority over QGIS/GDAL tools
    with the same display name.

    Args:
        tools_file: Path to the filtered tools JSON file.

    Returns:
        Dict mapping tool displayName to tool info dict (id, parameters, etc.).
    """
    global _tool_map

    if tools_file is None:
        tools_file = config.TOOLS_FILE

    with open(tools_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    algorithms = data.get("algorithms", data) if isinstance(data, dict) else data

    _tool_map = {}
    for tool in algorithms:
        name = tool.get("displayName", "")
        if name:
            # Prefer native: tools over duplicates with the same display name
            if name not in _tool_map or tool.get("id", "").startswith("native:"):
                _tool_map[name] = tool

    print(f"Tool library loaded: {len(_tool_map)} tools available.")
    return _tool_map


def get_tool_id_and_params(
    tool_name: str,
    tool_map: Dict[str, Dict[str, Any]] = None
) -> Tuple[Optional[str], Dict[str, Dict[str, Any]], str]:
    """
    Look up a tool's processing ID and parameter definitions by display name.

    Args:
        tool_name: The display name of the tool (e.g., "Raster calculator").
        tool_map: The tool library dict from load_tool_library().

    Returns:
        Tuple of (tool_id, params_dict, resolved_name):
          - tool_id: The QGIS processing ID (e.g., "native:rastercalc"), or None.
          - params_dict: {param_name: {description, type}} for non-noise params.
          - resolved_name: The resolved display name after alias mapping.
    """
    if tool_map is None:
        tool_map = _tool_map

    if tool_map is None:
        raise RuntimeError("Tool library not loaded. Call load_tool_library() first.")

    # Display name aliases (some models use alternate names)
    aliases = {
        "Select by expression": "Extract by expression",
    }
    resolved = aliases.get(tool_name, tool_name)

    tool = tool_map.get(resolved)
    if tool is None:
        print(f"Tool not found in library: {tool_name} (resolved: {resolved})")
        return None, {}, resolved

    tool_id = tool.get("id")

    params = {}
    for p in tool.get("parameters", []):
        name = p["name"]
        if name in config.NOISE_PARAMS:
            continue
        params[name] = {
            "description": p.get("description", ""),
            "type": p.get("type", ""),
        }

    return tool_id, params, resolved


# =====================================================================
# Parameter Preparation
# =====================================================================

def prepare_params_for_execution(generated_params: Dict, work_dir: str) -> Dict:
    """
    Prepare model-generated parameters for QGIS execution.

    Transforms:
      - Array-format single-element paths (e.g., ["dem.tif"]) -> scalar ("dem.tif")
      - Can add work_dir prefix logic if needed

    Args:
        generated_params: The parameter dict from the model output.
        work_dir: The working directory for file resolution.

    Returns:
        A parameter dict ready for processing.run().
    """
    prepared = {}

    for key, value in generated_params.items():
        # Convert single-element arrays to scalars (common model output pattern)
        if isinstance(value, list) and len(value) == 1 and isinstance(value[0], str):
            val = value[0]
            # Keep placeholder text as-is (will cause execution error → triggers feedback)
            prepared[key] = val
        elif isinstance(value, list) and len(value) > 1:
            # Multi-value stays as list
            prepared[key] = value
        else:
            prepared[key] = value

    return prepared


# =====================================================================
# Tool Execution
# =====================================================================

def execute_qgis_tool(
    tool_id: str,
    params: Dict[str, Any],
    work_dir: str
) -> Tuple[bool, Dict[str, Any]]:
    """
    Execute a single QGIS processing tool.

    Args:
        tool_id: The QGIS processing tool ID (e.g., "native:rastercalc").
        params: The prepared parameter dict for processing.run().
        work_dir: Working directory for the execution (files resolved here).

    Returns:
        Tuple of (success, result):
          - success: True if execution completed without error.
          - result: On success, dict of output key -> output value.
                    On failure, dict with "error" key containing error message.
    """
    if not _qgis_initialized:
        init_qgis()

    original_cwd = os.getcwd()
    try:
        if work_dir and os.path.isdir(work_dir):
            os.chdir(work_dir)

        import processing
        result = processing.run(tool_id, params)
        return True, dict(result)

    except Exception as e:
        error_str = str(e)
        return False, {"error": error_str}

    finally:
        os.chdir(original_cwd)


def execute_with_feedback_check(
    tool_id: str,
    params: Dict[str, Any],
    work_dir: str
) -> Tuple[bool, Dict[str, Any], str]:
    """
    Execute a QGIS tool and return structured result with error extraction.

    This is the primary execution interface for the feedback loop.
    On failure, extracts only the last line of the error for key information.

    Args:
        tool_id: The QGIS processing tool ID.
        params: The parameter dict for execution.
        work_dir: Working directory.

    Returns:
        Tuple of (success, result_dict, error_summary):
          - success: True if execution succeeded.
          - result_dict: Output dict on success, error dict on failure.
          - error_summary: Empty string on success, last line of error on failure.
    """
    if not _qgis_initialized:
        init_qgis()

    original_cwd = os.getcwd()
    try:
        if work_dir and os.path.isdir(work_dir):
            os.chdir(work_dir)

        import processing
        result = processing.run(tool_id, params)
        return True, dict(result), ""

    except Exception as e:
        error_str = str(e)

        # Extract only the last non-empty line (key error information)
        lines = [line.strip() for line in error_str.split('\n') if line.strip()]
        if lines:
            error_summary = lines[-1]
        else:
            error_summary = error_str[:200]

        return False, {"error": error_str, "error_summary": error_summary}, error_summary

    finally:
        os.chdir(original_cwd)
