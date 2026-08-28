import os, sys
os.environ["QGIS_PREFIX_PATH"] = "/mnt/data/wzy/conda_envs/AIGIS"
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, '/mnt/data/wzy/conda_envs/AIGIS/share/qgis/python')

from qgis.core import QgsApplication
from processing.core.Processing import Processing

QgsApplication.setPrefixPath(os.environ["QGIS_PREFIX_PATH"], True)
qgs = QgsApplication([], False)
qgs.initQgis()

import processing
Processing.initialize()

work_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(work_dir)

# Test: Polygonize (raster to vector)
try:
    result = processing.run("gdal:polygonize", {
        "INPUT": "/home/wzy/大论文实验补齐/参数填写/图像生成/slope.tif",
        "BAND": 1,
        "FIELD": "slope_val",
        "EIGHT_CONNECTEDNESS": False,
        "OUTPUT": os.path.join(work_dir, "slope_polygons.shp")
    })
    print(f"OK: {result['OUTPUT']}")
except Exception as e:
    lines = [l.strip() for l in str(e).split('\n') if l.strip()]
    print(f"FAIL: {lines[-1] if lines else str(e)[:100]}")

qgs.exitQgis()
