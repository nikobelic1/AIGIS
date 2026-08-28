#!/usr/bin/env python3
"""
QGIS Processing Error Rule Base.

This module maps raw QgsProcessingException messages to structured error
interpretations, enabling the LLM to understand execution failures and
self-correct. Each rule is derived from verified exception throw points
in the QGIS Processing framework source code. Only errors caused by model
parameter filling mistakes are covered.
"""

import re
from typing import Dict

# =====================================================================
# Error Rule Definitions (ordered by specificity — first match wins)
#
# Source verification:
#   RasterCalculator.py:234  — self.tr("Error parsing formula")
#   RasterCalculator.py:237  — self.tr("An error occurred while performing the calculation")
#   C++ QgsExpression         — parserErrorString() → "syntax error", "parse error" etc.
#   SelectByAttribute.py:162  — self.tr("Field '{}' was not found in layer")
#   UniqueValues.py:135       — self.tr("Invalid field name {}")
#   ExecuteSQL.py:213         — self.tr("Cannot find geometry field")
#   C++ core                  — "Missing parameter value %1"
#   C++ core                  — "no value specified for parameter"
#   Various Python algs       — self.tr("Invalid value for parameter '{0}'")
#   C++ core                  — "Invalid source type \"%1\" for source \"%2\""
#   C++ core                  — "Incorrect parameter value for %1"
#   C++ core                  — "Could not load source layer for %1: invalid value"
#   C++ core                  — "Could not create destination layer for %1: invalid value"
# =====================================================================
ERROR_RULES = [
    # ---- Expression Error ----
    {
        "pattern": r"(Error parsing formula|syntax error|parse error|unexpected token|Unexpected end|An error occurred while performing the calculation)",
        "category": "Expression Error",
        "explanation": "The expression cannot be parsed or calculated by the QGIS expression engine. Common causes: (1) field names not enclosed in double quotes (e.g., slope@1 should be \"slope@1\"); (2) logical operators not uppercase (AND, OR required); (3) mismatched parentheses; (4) function name misspelled; (5) division by zero in the expression logic.",
        "fix_guidance": "Check the EXPRESSION: ensure field references use double quotes (\"band@1\"), logical operators are uppercase (AND, OR, NOT), parentheses are balanced, and function names are spelled correctly. Verify the expression logic does not contain division-by-zero paths.",
    },

    # ---- Unknown Field Reference ----
    {
        "pattern": r"(Field.*not found in layer|Invalid field name|Cannot find geometry field)",
        "category": "Unknown Field Reference",
        "explanation": "The expression references a field name that does not exist in the input layer, or the specified geometry field cannot be found.",
        "fix_guidance": "Verify that all field names in the EXPRESSION exist in the input layer's attribute table. For raster calculator expressions, ensure band references (e.g., \"layer@1\") match the actual band count of the input rasters.",
    },

    # ---- Missing Required Parameter ----
    {
        "pattern": r"(Missing parameter value|no value specified for parameter)",
        "category": "Missing Required Parameter",
        "explanation": "A required parameter was not provided in the tool call. The model omitted a key that the QGIS tool requires for execution.",
        "fix_guidance": "Check the tool parameter definitions and ensure all required parameters are present in the output JSON. Add any missing parameter keys with appropriate values.",
    },

    # ---- Invalid Parameter Value ----
    {
        "pattern": r"(Invalid value for parameter|Invalid source type|Incorrect parameter value)",
        "category": "Invalid Parameter Value",
        "explanation": "A parameter value does not match the type or format expected by the tool. Common causes: (1) the value is outside the allowed range; (2) the data type is wrong (e.g., string provided where a number is expected).",
        "fix_guidance": "Check each parameter value against the tool definition: numbers should be unquoted, booleans should be true or false without quotes, file paths should be strings, and values must fall within the allowed range.",
    },

    # ---- Fallback ----
    {
        "pattern": r"(.*)",
        "category": "QGIS Processing Execution Error",
        "explanation": "The QGIS processing tool encountered an error during execution. The cause may involve an incompatible parameter combination or an issue not directly attributable to a single parameter.",
        "fix_guidance": "Review all parameter values for correctness and compatibility. Ensure that all parameter keys match the reference example and that the selected tool is appropriate for the current subtask.",
    },
]


# =====================================================================
# Error Matching Engine
# =====================================================================

def match_error(error_message: str) -> Dict[str, str]:
    """Match a raw QGIS error message against the error rule base."""
    if not error_message:
        error_message = "Unknown error (empty error message)"

    for rule in ERROR_RULES:
        try:
            if re.search(rule["pattern"], error_message, re.IGNORECASE):
                return {
                    "category": rule["category"],
                    "explanation": rule["explanation"],
                    "fix_guidance": rule["fix_guidance"],
                    "raw_error": error_message.strip(),
                }
        except re.error:
            continue

    return {
        "category": "Unknown Error",
        "explanation": "An unexpected error occurred during QGIS tool execution.",
        "fix_guidance": "Review all parameter values and ensure they match the reference example format.",
        "raw_error": error_message.strip(),
    }


def extract_last_error_line(exception_message: str) -> str:
    """Extract the key error information from a QGIS processing exception trace."""
    if not exception_message:
        return "Unknown error"

    lines = [line.strip() for line in exception_message.strip().split('\n') if line.strip()]
    if not lines:
        return "Unknown error"

    return lines[-1]
