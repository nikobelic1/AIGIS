#!/usr/bin/env python3
"""Fix tool descriptions for entries whose names were corrected."""
import json

CORPUS_PATH = '/home/wzy/大论文实验补齐/RAG/toolRAG/data/toolCorpus_with_content.json'
with open(CORPUS_PATH, 'r') as f:
    corpus = json.load(f)

# Correct descriptions for each fixed tool name
DESC_FIXES = {
    'rectangles, ovals, diamonds':
        "The 'Rectangles, ovals, diamonds' tool in QGIS creates geometric shapes (rectangles, ovals/ellipses, or diamonds) around point features. Users can specify the shape type, width, height, and rotation angle. This tool is commonly used for creating reference frames, defining areas of interest, generating sampling plots, or visualizing spatial extents with consistent geometric shapes.",

    'concave hull (by layer)':
        "The 'Concave hull (by layer)' tool in QGIS creates a concave hull that encloses all features in the input layer. Unlike a convex hull which produces a loose bounding polygon, the concave hull tightly wraps around the dataset, following the outer boundary more accurately. This is useful for defining the minimum area covering a set of points or polygons while respecting the data's actual distribution shape.",

    'define projection':
        "The 'Define projection' tool in QGIS assigns or overrides the coordinate reference system (CRS) metadata of a layer without reprojecting the data. It is used when a layer's projection information is missing or incorrect — for example, when a Shapefile lacks a .prj file, or when the CRS needs to be corrected. This tool only changes the projection label, not the underlying coordinates.",

    'download file via http(s)':
        "The 'Download file via HTTP(S)' tool in QGIS downloads a file from a remote web server using HTTP or HTTPS protocol and saves it to the local filesystem. It can be integrated into processing models to automatically fetch data from URLs, APIs, or web services before running subsequent analysis steps. This tool supports basic HTTP authentication and configurable request headers.",

    'fix geometries':
        "The 'Fix geometries' tool in QGIS attempts to repair invalid geometries in a vector layer. Given a layer with invalid geometries (self-intersections, duplicate vertices, ring errors, etc.), it produces a new layer with corrected geometries using an automated repair algorithm. This tool is commonly used as a pre-processing step before running spatial analysis that requires valid input geometries.",
}

fixed_count = 0
for item in corpus:
    tool_lower = item['Tool'].strip().lower()
    if tool_lower in DESC_FIXES:
        old_desc = item.get('Tool_description', '')[:80]
        item['Tool_description'] = DESC_FIXES[tool_lower]
        print(f"[FIX DESC] '{item['Tool']}': '{old_desc}...' → updated")
        fixed_count += 1

with open(CORPUS_PATH, 'w', encoding='utf-8') as f:
    json.dump(corpus, f, indent=2, ensure_ascii=False)

print(f"\nFixed {fixed_count} tool descriptions.")
