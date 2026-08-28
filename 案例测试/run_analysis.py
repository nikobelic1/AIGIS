#!/usr/bin/env python3
"""
QGIS Multi-Criteria Overlay Analysis — Assam Suitability Assessment.
Exactly follows the 15-step pipeline from 阿萨姆_parameters.json.

Input:  /home/wzy/大论文实验补齐/案例测试/
Output: /mnt/data/wzy/案例测试结果/
"""

import os, sys, time

os.environ["QGIS_PREFIX_PATH"] = "/mnt/data/wzy/conda_envs/AIGIS"
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, "/mnt/data/wzy/conda_envs/AIGIS/share/qgis/python")

from qgis.core import QgsApplication
from processing.core.Processing import Processing

QgsApplication.setPrefixPath(os.environ["QGIS_PREFIX_PATH"], True)
qgs = QgsApplication([], False)
qgs.initQgis()

import processing
Processing.initialize()

WORK_DIR   = "/home/wzy/大论文实验补齐/案例测试"
OUTPUT_DIR = "/mnt/data/wzy/案例测试结果"
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.chdir(WORK_DIR)

RD = os.path.join(WORK_DIR, "roads.shp")
WP = os.path.join(WORK_DIR, "water_polygons.shp")
WL = os.path.join(WORK_DIR, "water_polylines.shp")
PR = os.path.join(WORK_DIR, "protected_regions.shp")
BD = os.path.join(WORK_DIR, "boundary.shp")

def o(name):
    return os.path.join(OUTPUT_DIR, name)

def run(tid, params, desc):
    print(f"\n{'─'*50}")
    print(f"[Step] {desc}")
    print(f"  Tool: {tid}")
    r = processing.run(tid, params)
    for k, v in r.items():
        if isinstance(v, str) and os.path.exists(v):
            print(f"  -> {v}")
    return r

start = time.time()

# ============ Rasterization (Steps 1–4) ============

run("gdal:rasterize", {
    "INPUT":     RD,
    "BURN":      1,
    "UNITS":     1,
    "WIDTH":     15,
    "HEIGHT":    15,
    "EXTENT":    BD,
    "DATA_TYPE": 0,
    "OUTPUT":    o("roads_raster.tif"),
}, "Step 1/15 — Rasterize road line vectors to binary raster")

run("gdal:rasterize", {
    "INPUT":     WP,
    "BURN":      1,
    "UNITS":     1,
    "WIDTH":     15,
    "HEIGHT":    15,
    "EXTENT":    BD,
    "DATA_TYPE": 0,
    "OUTPUT":    o("water_polygons_raster.tif"),
}, "Step 2/15 — Rasterize water body polygon vectors to binary raster")

run("gdal:rasterize", {
    "INPUT":     WL,
    "BURN":      1,
    "UNITS":     1,
    "WIDTH":     15,
    "HEIGHT":    15,
    "EXTENT":    BD,
    "DATA_TYPE": 0,
    "OUTPUT":    o("water_polylines_raster.tif"),
}, "Step 3/15 — Rasterize water body line vectors to binary raster")

run("gdal:rasterize", {
    "INPUT":     PR,
    "BURN":      1,
    "UNITS":     1,
    "WIDTH":     15,
    "HEIGHT":    15,
    "EXTENT":    BD,
    "DATA_TYPE": 0,
    "OUTPUT":    o("protected_raster.tif"),
}, "Step 4/15 — Rasterize protected area polygons to binary raster")

# ============ Fill NoData and Water merge(Steps 5–9) ============

run("native:fillnodata", {
    "INPUT":       o("roads_raster.tif"),
    "BAND":        1,
    "FILL_VALUE":  0,
    "OUTPUT":      o("roads_filled.tif"),
}, "Step 5/15 — Fill NoData areas in the road raster")

run("native:fillnodata", {
    "INPUT":       o("water_polygons_raster.tif"),
    "BAND":        1,
    "FILL_VALUE":  0,
    "OUTPUT":      o("water_polygons_filled.tif"),
}, "Step 6/15 — Fill NoData areas in the water polygon raster")

run("native:fillnodata", {
    "INPUT":       o("water_polylines_raster.tif"),
    "BAND":        1,
    "FILL_VALUE":  0,
    "OUTPUT":      o("water_polylines_filled.tif"),
}, "Step 7/15 — Fill NoData areas in the water line raster")

run("native:fillnodata", {
    "INPUT":       o("protected_raster.tif"),
    "BAND":        1,
    "FILL_VALUE":  0,
    "OUTPUT":      o("protected_filled.tif"),
}, "Step 8/15 — Fill NoData areas in the protected area raster")

run("native:rastercalc", {
    "LAYERS": [
        o("water_polygons_filled.tif"),
        o("water_polylines_filled.tif"),
    ],
    "EXPRESSION": '"water_polygons_filled@1" + "water_polylines_filled@1"',
    "OUTPUT":     o("water_unified.tif"),
}, "Step 9/15 — Merge water polygon and water line rasters into a unified water layer")

# ============ Proximity (Steps 10–11) ============

run("gdal:proximity", {
    "INPUT":         o("roads_filled.tif"),
    "BAND":          1,
    "VALUES":        "1",
    "UNITS":         0,
    "MAX_DISTANCE":  5000,
    "NODATA":        5000,
    "DATA_TYPE":     5,
    "OUTPUT":        o("roads_proximity.tif"),
}, "Step 10/15 — Compute raster distance from each cell to the nearest road")

run("gdal:proximity", {
    "INPUT":         o("water_unified.tif"),
    "BAND":          1,
    "VALUES":        "1",
    "UNITS":         0,
    "MAX_DISTANCE":  5000,
    "NODATA":        5000,
    "DATA_TYPE":     5,
    "OUTPUT":        o("water_proximity.tif"),
}, "Step 11/15 — Compute raster distance from each cell to the nearest water body")

# ============ Reclassification (Steps 12–13) ============

run("native:rastercalc", {
    "LAYERS": [o("roads_proximity.tif")],
    "EXPRESSION": (
        '100 * ("roads_proximity@1" <= 1000) + '
        '50 * ("roads_proximity@1" > 1000) * ("roads_proximity@1" <= 2000) + '
        '10 * ("roads_proximity@1" > 2000)'
    ),
    "OUTPUT": o("roads_reclass.tif"),
}, "Step 12/15 — Reclassify road distance raster by threshold")

run("native:rastercalc", {
    "LAYERS": [o("water_proximity.tif")],
    "EXPRESSION": (
        '100 * ("water_proximity@1" > 2000) + '
        '50 * ("water_proximity@1" > 1000) * ("water_proximity@1" <= 2000) + '
        '10 * ("water_proximity@1" < 1000)'
    ),
    "OUTPUT": o("water_reclass.tif"),
}, "Step 13/15 — Reclassify water distance raster by threshold")

# ============ Weighted Overlay (Step 14) ============
run("native:rastercalc", {
    "LAYERS": [
        o("roads_reclass.tif"),
        o("water_reclass.tif"),
    ],
    "EXPRESSION": '("roads_reclass@1" + "water_reclass@1") / 2',
    "OUTPUT":     o("overlay.tif"),
}, "Step 14/15 — Perform weighted overlay of reclassified road and water rasters")

# ============ Protected Area Mask (Step 15) ============

run("native:rastercalc", {
    "LAYERS": [
        o("overlay.tif"),
        o("protected_filled.tif"),
    ],
    "EXPRESSION": '"overlay@1" * ("protected_filled@1" != 1)',
    "OUTPUT":     o("final_suitability.tif"),
}, "Step 15/15 — Multiply overlay result by protected area mask")

# ================================================

elapsed = time.time() - start
print(f"\n{'='*60}")
print(f"All 15 steps completed in {elapsed:.1f}s ({elapsed/60:.1f} min)")
print(f"Final output: {o('final_suitability.tif')}")
print(f"{'='*60}")

qgs.exitQgis()
