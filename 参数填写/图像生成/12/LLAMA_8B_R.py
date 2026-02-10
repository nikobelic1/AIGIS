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
work_dir = "/home/wzy/大论文实验补齐/参数填写/图像生成/12"
os.chdir(work_dir)

result = processing.run("qgis:relief", {
    "INPUT": "dem_terrain.tif",
    "Z_FACTOR": 1,
    "AUTO_COLORS": False,
    "COLORS": "Relief colors",
    "OUTPUT": "output_relief_map_R.tif",
    "FREQUENCY_DISTRIBUTION": "output_frequency_distribution_R.tif"
})

print(f"ok  {result['OUTPUT']}")
qgs.exitQgis()