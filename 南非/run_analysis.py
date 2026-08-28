#!/usr/bin/env python3
"""
QGIS Fynbos Habitat Suitability Analysis — Cape Peninsula, South Africa.
Follows 菲波_parameters.json (13 steps).

Input:  /home/wzy/大论文实验补齐/南非/
Output: /mnt/data/wzy/案例测试结果2/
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

WORK_DIR   = "/home/wzy/大论文实验补齐/南非"
OUTPUT_DIR = "/mnt/data/wzy/案例测试结果2"
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.chdir(WORK_DIR)

DEM      = os.path.join(WORK_DIR, "DEM30.tif")
RAINFALL = os.path.join(WORK_DIR, "Rainfall30.tif")
RURAL    = os.path.join(WORK_DIR, "rural.shp")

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

# ====== L1-1: Raster terrain and climate analysis (Steps 1-6) ======

run("native:slope", {
    "INPUT":      DEM,
    "Z_FACTOR":   1,
    "AS_PERCENT": True,
    "OUTPUT":     o("slope_percent.tif"),
}, "Step 1/13 — Compute slope from DEM (percent)")

run("native:rastercalc", {
    "LAYERS":     [o("slope_percent.tif")],
    "EXPRESSION": '("slope_percent@1" >= 15) AND ("slope_percent@1" <= 60)',
    "OUTPUT":     o("slope_binary.tif"),
}, "Step 2/13 — Extract cells with gradient 15%–60%")

run("native:aspect", {
    "INPUT":    DEM,
    "Z_FACTOR": 1,
    "OUTPUT":   o("aspect.tif"),
}, "Step 3/13 — Compute aspect from DEM")

run("native:rastercalc", {
    "LAYERS":     [o("aspect.tif")],
    "EXPRESSION": '("aspect@1" >= 45) AND ("aspect@1" <= 135)',
    "OUTPUT":     o("aspect_binary.tif"),
}, "Step 4/13 — Extract east-facing cells 45°–135°")

run("native:rastercalc", {
    "LAYERS":     [RAINFALL],
    "EXPRESSION": '"Rainfall30@1" > 1000',
    "OUTPUT":     o("rainfall_binary.tif"),
}, "Step 5/13 — Reclassify rainfall raster (>1000 mm)")

run("native:rastercalc", {
    "LAYERS":     [
        o("slope_binary.tif"),
        o("aspect_binary.tif"),
        o("rainfall_binary.tif"),
    ],
    "EXPRESSION": '"slope_binary@1" * "aspect_binary@1" * "rainfall_binary@1"',
    "OUTPUT":     o("suitability.tif"),
}, "Step 6/13 — Combine three binary rasters (AND logic)")

# ====== L1-2: Convert suitability raster to vector polygons (Steps 7-9) ======

run("gdal:polygonize", {
    "INPUT":  o("suitability.tif"),
    "FIELD":  "suitable",
    "OUTPUT": o("suitability_polygons.shp"),
}, "Step 7/13 — Convert suitability raster to vector polygons")

run("native:extractbyexpression", {
    "INPUT":      o("suitability_polygons.shp"),
    "EXPRESSION": '"suitable" = 1',
    "OUTPUT":     o("suitable_patches.shp"),
}, "Step 8/13 — Extract polygons with suitable value = 1")

run("native:fixgeometries", {
    "INPUT":  o("suitable_patches.shp"),
    "OUTPUT": o("fixed_patches.shp"),
}, "Step 9/13 — Fix invalid geometries")

# ====== L1-3: Buffer and exclude settlement-adjacent zones (Step 10) ======

run("native:buffer", {
    "INPUT":    RURAL,
    "DISTANCE": -250,
    "DISSOLVE": True,
    "OUTPUT":   o("rural_buffered.shp"),
}, "Step 10/13 — Buffer rural zone inward by 250 m")

# ====== L1-4: Intersect suitable patches with rural land-use zone (Step 11) ======

run("native:intersection", {
    "INPUT":   o("fixed_patches.shp"),
    "OVERLAY": o("rural_buffered.shp"),
    "OUTPUT":  o("intersected_patches.shp"),
}, "Step 11/13 — Intersect suitable patches with buffered rural zone")

# ====== L1-5: Calculate area for each remaining habitat patch (Step 12) ======

run("native:fieldcalculator", {
    "INPUT":      o("intersected_patches.shp"),
    "FIELD_NAME": "area_m2",
    "FIELD_TYPE": 0,
    "FORMULA":    "$area",
    "OUTPUT":     o("patches_with_area.shp"),
}, "Step 12/13 — Calculate area for each patch")

# ====== L1-6: Filter patches with area ≥ 6000 m² (Step 13) ======

run("native:extractbyexpression", {
    "INPUT":      o("patches_with_area.shp"),
    "EXPRESSION": '"area_m2" >= 6000',
    "OUTPUT":     o("final_habitat_patches.shp"),
}, "Step 13/13 — Filter patches with area ≥ 6000 m²")

# ================================================

elapsed = time.time() - start
print(f"\n{'='*60}")
print(f"All 13 steps completed in {elapsed:.1f}s ({elapsed/60:.1f} min)")
print(f"Final output: {o('final_habitat_patches.shp')}")
print(f"{'='*60}")

qgs.exitQgis()
