#!/usr/bin/env python3
"""
QGIS Processing Error Rule Base.

Maps raw QGIS exception messages to structured error interpretations,
enabling the LLM to understand execution failures and self-correct.

Each rule contains:
  - pattern:     regex pattern to match against the error message
  - category:    human-readable error category label
  - explanation: why this error typically occurs (for the model to understand)
  - fix_guidance: actionable advice for the model to regenerate correct parameters
"""

import re
from typing import Optional, Dict

# =====================================================================
# Error Rule Definitions (ordered by specificity — first match wins)
# =====================================================================
ERROR_RULES = [
    # ---- Expression / Formula Errors ----
    {
        "pattern": r"(Error parsing formula|Error parsing expression|Parser error|syntax error|unexpected token|Unexpected end of expression)",
        "category": "Expression Syntax Error",
        "explanation": "The QGIS expression engine cannot parse the formula. Common causes: (1) field names not enclosed in double quotes (e.g., slope@1 should be \"slope@1\"); (2) logical operators not uppercase (AND, OR, NOT required); (3) mismatched parentheses; (4) function name misspelled; (5) missing or extra commas; (6) unescaped special characters in string literals.",
        "fix_guidance": "Check and fix the EXPRESSION syntax: ensure all field references use double quotes like \"band@1\", use uppercase logical operators (AND, OR, NOT), verify parentheses are balanced, and confirm function names are spelled correctly. For raster calculator expressions, the band reference format is \"layer_name@band_number\".",
    },
    {
        "pattern": r"(Unknown variable|Cannot find (field|column)|column .* not found|field .* not found|no such column|Could not evaluate expression)",
        "category": "Unknown Field or Variable in Expression",
        "explanation": "The expression references a field name or variable that does not exist in the input data. Possible causes: (1) field name is misspelled; (2) wrong band number in raster reference (e.g., \"raster@2\" when only band 1 exists); (3) referencing a column that was renamed or removed; (4) using a variable name not defined in the context.",
        "fix_guidance": "Verify the field/band names in your EXPRESSION exactly match the input data. For raster calculator, use \"layer_name@1\" for the first band. Check that all referenced fields actually exist in the input layer.",
    },
    {
        "pattern": r"(Cannot evaluate expression|Could not evaluate|evaluation error|Division by zero)",
        "category": "Expression Evaluation Error",
        "explanation": "The expression syntax is valid but cannot be evaluated. Common causes: (1) division by zero; (2) numeric overflow; (3) type mismatch (e.g., comparing string to number); (4) NULL values in arithmetic operations; (5) out-of-range array index.",
        "fix_guidance": "Review the expression logic: check for potential division by zero, ensure data types are compatible (e.g., don't compare strings to numbers), and handle NULL values if needed. Use conditional checks like CASE WHEN to guard against edge cases.",
    },

    # ---- File / Path Errors ----
    {
        "pattern": r"(Could not load source layer|Cannot open.*layer|Unable to load.*source|Failed to load|could not be opened|does not exist|No such file|Cannot find file)",
        "category": "Input File Not Found",
        "explanation": "The specified input file does not exist at the given path or cannot be opened. Common causes: (1) placeholder text used instead of actual file path (e.g., 'Please input DEM raster layer path'); (2) file name misspelled; (3) file is not in the current working directory; (4) absolute path is incorrect; (5) file extension missing or wrong.",
        "fix_guidance": "Replace placeholder text with the actual file path. Use a simple filename (e.g., 'dem.tif') if the file is in the working directory. Ensure the file extension is correct (.tif for raster, .shp for vector). Use absolute paths only when necessary.",
    },
    {
        "pattern": r"(Could not create output|Cannot create output|Unable to create output|Cannot write|Permission denied|access denied|Could not write)",
        "category": "Output File Cannot Be Created",
        "explanation": "The output file cannot be created at the specified path. Common causes: (1) output directory does not exist; (2) no write permission in the output directory; (3) output path contains illegal characters; (4) disk is full; (5) output file is locked by another process.",
        "fix_guidance": "Set OUTPUT to a valid path where you have write permissions. Use a simple filename like 'output.tif' to write to the current working directory. Ensure the output directory exists before running the tool. Avoid special characters in filenames.",
    },
    {
        "pattern": r"(File format.*not supported|Unsupported (file|format)|Unknown format|Cannot determine format)",
        "category": "Unsupported File Format",
        "explanation": "The input file format is not recognized or supported by the tool. Common causes: (1) file extension does not match the actual format; (2) using a non-GIS file as input (e.g., .txt where .tif is needed); (3) file is corrupted; (4) required GDAL driver is not available.",
        "fix_guidance": "Ensure the input file is a valid GIS format (GeoTIFF .tif for raster, Shapefile .shp for vector). Verify the file extension matches the actual data format. Check that the file is not corrupted by opening it in QGIS desktop first.",
    },

    # ---- Parameter Errors ----
    {
        "pattern": r"(Missing parameter|Required parameter|parameter.*required|parameter.*mandatory|not specified)",
        "category": "Missing Required Parameter",
        "explanation": "One or more required parameters were not provided in the tool call. Each QGIS tool has mandatory parameters that must be filled. Common cause: the model omitted a required key from the parameter JSON.",
        "fix_guidance": "Check the reference example and ensure ALL parameter keys from the example are included in your output. Do not omit any keys that appear in the reference example. Every key shown in the example is required.",
    },
    {
        "pattern": r"(Invalid parameter|Wrong parameter value|Unexpected parameter|Invalid value|parameter.*invalid|unacceptable value)",
        "category": "Invalid Parameter Value",
        "explanation": "A parameter value is not accepted by the tool. Common causes: (1) numeric value out of allowed range (e.g., negative distance); (2) enum value not in the allowed options; (3) data type mismatch (string where number expected, or vice versa); (4) array expected but single value provided; (5) boolean expected but string provided.",
        "fix_guidance": "Check each parameter value: numbers should be numeric (no quotes), booleans should be true/false (no quotes), file paths should be strings, enum values must match allowed options exactly. Match the value types from the reference example precisely.",
    },
    {
        "pattern": r"(Could not convert|Cannot convert|type.*mismatch|unexpected type|wrong type)",
        "category": "Parameter Type Mismatch",
        "explanation": "A parameter value has the wrong data type for what the tool expects. Common causes: (1) numeric parameter received a string; (2) string parameter received a number; (3) list/array expected but scalar provided; (4) boolean parameter received a non-boolean value.",
        "fix_guidance": "Match parameter value types exactly to the reference example. Use unquoted numbers for numeric parameters, unquoted true/false for booleans, double-quoted strings for text and paths, and square brackets [...] only for multi-value array parameters.",
    },
    {
        "pattern": r"(enum.*value.*not|invalid.*option|unknown.*option|not a valid.*choice|must be one of)",
        "category": "Invalid Enum Value",
        "explanation": "An enum-type parameter received a value that is not among the allowed options. Common causes: (1) case mismatch (e.g., 'left' vs 'Left'); (2) using a descriptive label instead of the enum key; (3) misspelling of the option value.",
        "fix_guidance": "For enum parameters, use the exact option value as shown in the tool definition or reference example. Pay attention to case sensitivity. Common QGIS enum values include: SIDE (0=left, 1=right), METHOD (0-3 for different algorithms), JOIN_STYLE (0=round, 1=miter, 2=bevel).",
    },

    # ---- Data Quality Errors ----
    {
        "pattern": r"(raster.*not valid|not a valid raster|invalid raster|unsupported raster|could not open raster|GDAL.*failed|Failed to open raster)",
        "category": "Invalid Raster Data",
        "explanation": "The input raster file is not valid or cannot be read by GDAL. Common causes: (1) file is not a valid raster format; (2) file is corrupted; (3) file header/metadata is damaged; (4) file is not a raster but has a raster-like extension; (5) GDAL driver for the format is missing.",
        "fix_guidance": "Verify the input raster is a valid GeoTIFF or other supported format. Check that the file can be opened in QGIS desktop. If the file is corrupted, regenerate it from the source data.",
    },
    {
        "pattern": r"(layer.*not valid|invalid layer|layer.*invalid|not a valid (vector|layer))",
        "category": "Invalid Vector Layer",
        "explanation": "The input vector layer is not valid. Common causes: (1) missing .shp/.dbf/.shx component of a Shapefile; (2) file is corrupted; (3) using a file that is not a vector format; (4) encoding issues in the attribute table.",
        "fix_guidance": "Verify the input vector file is complete (Shapefile requires .shp, .dbf, and .shx files). Check that the layer loads correctly in QGIS desktop. Use 'Fix geometries' tool if geometry errors are suspected.",
    },
    {
        "pattern": r"(No features|empty layer|0 features|no features.*found|layer.*empty|No data)",
        "category": "Empty Input Layer or No Matching Features",
        "explanation": "The input layer contains no features, or the operation (filter/selection) resulted in zero matching features. Common causes: (1) expression filter conditions are too strict; (2) input file is genuinely empty; (3) the area of interest does not overlap with the input data.",
        "fix_guidance": "Check whether the input data actually contains features. If using a filter expression, try relaxing the threshold values to be less restrictive. Verify that the input data coverage area includes your study region.",
    },
    {
        "pattern": r"(band.*not (found|exist)|invalid band|band number.*invalid|Requested band)",
        "category": "Invalid Raster Band Reference",
        "explanation": "The specified band number does not exist in the raster file. Common causes: (1) referencing band 2 or 3 when the raster only has 1 band; (2) using a band index starting from 0 instead of 1; (3) the raster band naming in the expression does not match the file.",
        "fix_guidance": "Check the number of bands in your input raster. Band numbering starts at 1 in QGIS. For raster calculator expressions, ensure the band reference format is correct: \"layer_name@band_number\". Verify the layer name in quotes matches the LAYERS parameter value.",
    },

    # ---- CRS / Projection Errors ----
    {
        "pattern": r"(CRS.*(not defined|missing|undefined)|Coordinate Reference System|crs.*invalid|projection.*(error|missing)|Proj.*error|reproject.*(error|fail))",
        "category": "Coordinate Reference System (CRS) Error",
        "explanation": "There is a problem with the coordinate reference system. Common causes: (1) one or more input layers have no CRS defined; (2) CRS mismatch between input layers; (3) reprojection between incompatible CRS; (4) the CRS definition is invalid or unrecognized; (5) datum transformation parameters are missing.",
        "fix_guidance": "Ensure all input layers have a defined CRS. Use the 'Assign projection' tool if CRS is missing. Ensure all inputs use the same CRS, or that appropriate datum transformations are available. Use EPSG codes (e.g., EPSG:4326) for clarity.",
    },

    # ---- Geometry Errors ----
    {
        "pattern": r"(geometry.*(not valid|invalid|null|error)|Invalid geometry|Self.intersect|self-intersect|Topology.*error|Ring.*error|Polygon.*invalid|non.simple)",
        "category": "Invalid Geometry Error",
        "explanation": "One or more features in the input vector layer have invalid geometries. Common causes: (1) self-intersecting polygons; (2) duplicate nodes; (3) rings with incorrect winding order; (4) zero-length segments; (5) non-simple (self-touching) lines; (6) NULL or empty geometries.",
        "fix_guidance": "Run the 'Fix geometries' tool on the input layer before the current operation. This will repair most common geometry issues automatically. Alternatively, filter out features with invalid geometries using 'Extract by expression' with is_valid(geom).",
    },

    # ---- Distance / Buffer Errors ----
    {
        "pattern": r"(distance.*(negative|zero|invalid)|buffer.*(negative|error)|invalid distance|non-negative|Distance must be)",
        "category": "Invalid Distance or Buffer Parameter",
        "explanation": "A distance parameter has an invalid value. Common causes: (1) negative distance value; (2) zero distance where a positive value is required; (3) distance unit mismatch with the layer CRS; (4) extremely large distance causing computational overflow.",
        "fix_guidance": "Ensure DISTANCE is a positive number. The distance unit depends on the input layer CRS: meters for projected CRS, degrees for geographic CRS. For geographic CRS, reproject to a projected CRS first for meaningful distance values.",
    },

    # ---- Memory / Resource Errors ----
    {
        "pattern": r"(out of memory|memory.*(error|allocation|exceeded)|Could not allocate|insufficient memory|MemoryError|bad_alloc|Cannot allocate)",
        "category": "Out of Memory",
        "explanation": "The processing operation exceeded available system memory. Common causes: (1) input raster is too large for available RAM; (2) processing extent covers too large an area; (3) output resolution is too high; (4) tiling is not enabled for large datasets.",
        "fix_guidance": "Reduce the processing extent by clipping the input data to a smaller area of interest first. Alternatively, reduce the output resolution or increase the pixel size. Consider using GDAL tools that support tiled processing for large rasters.",
    },
    {
        "pattern": r"(timeout|timed out|process.*killed|killed|Terminated|SIGKILL|SIGTERM)",
        "category": "Processing Timeout or Process Killed",
        "explanation": "The operation took too long or was terminated by the system. Common causes: (1) input data is extremely large; (2) complex algorithm with many iterations; (3) system resource limits enforced by the OS; (4) infinite loop in expression evaluation.",
        "fix_guidance": "Consider reducing the input data size (clip to area of interest), simplifying complex expressions, or reducing output resolution. For large datasets, split the processing into smaller tiles.",
    },

    # ---- GDAL-specific Errors ----
    {
        "pattern": r"(GDAL command.*failed|GDAL.*error|ogr2ogr.*error|gdal.*error|process.*returned error code|returned error code|non-zero return code)",
        "category": "GDAL/GRASS Processing Error",
        "explanation": "The underlying GDAL, OGR, or GRASS command failed during execution. This is a low-level processing error. Common causes: (1) invalid input data for the GDAL algorithm; (2) incompatible parameter combination for the GDAL tool; (3) GDAL version incompatibility; (4) file locking conflict.",
        "fix_guidance": "Check that all input data meets the GDAL tool requirements. Review the tool documentation for parameter constraints. Try simplifying the parameter values. For vector operations, ensure the input file is not open in another application.",
    },

    # ---- Algorithm-specific Errors ----
    {
        "pattern": r"(No.*result|result.*empty|Nothing.*computed|No output|produced no result|Algorithm.*no output)",
        "category": "Algorithm Produced No Output",
        "explanation": "The algorithm completed without an error but produced no output. Common causes: (1) input data is completely outside the processing area; (2) all features were filtered out; (3) the operation resulted in an empty dataset; (4) threshold values exclude all data.",
        "fix_guidance": "Verify the input data actually covers the area of interest. Relax any filter or threshold parameters. Check that the input data values are within the expected range for the thresholds being applied.",
    },
    {
        "pattern": r"(overlap|extent|boundary|bounds|not within|outside|extent.*error)",
        "category": "Extent or Spatial Overlap Error",
        "explanation": "Input layers do not spatially overlap, or a specified extent is invalid. Common causes: (1) input layers are in different geographic regions; (2) the processing extent does not intersect the input data; (3) vector and raster layers are in different coordinate zones.",
        "fix_guidance": "Verify all input layers cover the same geographic area. Check that their CRS definitions are consistent. If layers have different extents, use 'Clip raster by extent' or 'Clip' tools to align them to a common extent before the operation.",
    },
    {
        "pattern": r"(cannot.*multi.band|single band.*required|multi.band|band count|too many bands|wrong number of bands)",
        "category": "Band Count Mismatch",
        "explanation": "The tool expects a specific number of bands but the input raster has a different number. Common causes: (1) tool requires single-band raster but received multi-band; (2) tool expects RGB (3 bands) but received a different count; (3) multi-band expression references bands that are incompatible.",
        "fix_guidance": "Check the tool requirements for band count. If the tool requires single-band input, extract the needed band first. For raster calculator with multi-band inputs, ensure all referenced bands exist in their respective rasters.",
    },

    # ---- General / Unknown Errors (fallback — must be last) ----
    {
        "pattern": r"(.*)",
        "category": "QGIS Processing Execution Error",
        "explanation": "The QGIS processing tool encountered an error during execution. This may be caused by: (1) incompatible parameter combination; (2) input data that does not meet the tool's requirements; (3) an internal QGIS processing error; (4) environmental issue (missing dependency or plugin).",
        "fix_guidance": "Review all parameter values for correctness and compatibility. Ensure input data types match the tool's expectations. Check that all parameter keys match the reference example exactly. Consider whether the selected tool is appropriate for the given data types.",
    },
]


# =====================================================================
# Error Matching Engine
# =====================================================================

def match_error(error_message: str) -> Dict[str, str]:
    """
    Match a raw QGIS error message against the error rule base.

    Args:
        error_message: The raw error string from QGIS processing exception.
                       Should be the last line of the traceback for best results.

    Returns:
        A dict with keys: category, explanation, fix_guidance, raw_error
    """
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

    # Should never reach here due to the fallback rule, but be safe
    return {
        "category": "Unknown Error",
        "explanation": "An unexpected error occurred during QGIS tool execution.",
        "fix_guidance": "Review all parameter values and ensure they match the reference example format. Check that input files exist and are accessible.",
        "raw_error": error_message.strip(),
    }


def extract_last_error_line(exception_message: str) -> str:
    """
    Extract the most informative line from a QGIS exception trace.

    The last line of a QGIS processing exception typically contains the key
    error information (e.g., '_core.QgsProcessingException: Error parsing formula').
    Multi-line traceback information above it is usually file paths and line numbers
    that are not useful for the model to understand the error.

    Args:
        exception_message: The full exception message string (str(e) from except block).

    Returns:
        The last non-empty line of the error message.
    """
    if not exception_message:
        return "Unknown error"

    lines = [line.strip() for line in exception_message.strip().split('\n') if line.strip()]

    if not lines:
        return "Unknown error"

    # Return the last non-empty line (key error information)
    return lines[-1]
