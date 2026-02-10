import os
import sys
from qgis.core import QgsApplication
from processing.core.Processing import Processing

# 设置环境变量
os.environ["QGIS_PREFIX_PATH"] = "/mnt/data/wzy/conda_envs/AIGIS"
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, '/mnt/data/wzy/conda_envs/AIGIS/share/qgis/python')

# 初始化QGIS
QgsApplication.setPrefixPath(os.environ["QGIS_PREFIX_PATH"], True)
qgs = QgsApplication([], False)
qgs.initQgis()

import processing
Processing.initialize()

# 设置工作目录
work_dir = "/home/wzy/大论文实验补齐/参数填写/图像生成/11"
os.chdir(work_dir)

result = processing.run("native:dtmslopebasedfilter", {
    "INPUT": "dem_terrain.tif",
    "BAND": 1,
    "RADIUS": 5,
    "TERRAIN_SLOPE": 45,
    "FILTER_MODIFICATION": 0,
    "STANDARD_DEVIATION": 0.1,
    "OUTPUT_GROUND": "ground_pointsLLR.tif",
    "OUTPUT_NONGROUND": "nonground_pointsLLR.tif"
})

print(f"地面点: {result['OUTPUT_GROUND']}, 非地面点: {result['OUTPUT_NONGROUND']}")
qgs.exitQgis()