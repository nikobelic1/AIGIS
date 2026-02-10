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
work_dir = "/home/wzy/大论文实验补齐/参数填写/图像生成/7"
os.chdir(work_dir)

result = processing.run("native:rastercalc", {
    "LAYERS": ["drainage.tif","pH.tif","soil_type.tif"],
    "EXPRESSION": "(\"soil_type@1\" = 1 OR \"soil_type@1\" = 2) AND ((\"pH@1\" >= 6.0) AND (\"drainage@1\" <= 30))",
    "OUTPUT": "suitable_soil_r.tif"
})

print(f"适宜土壤区域计算完成: {result['OUTPUT']}")
qgs.exitQgis()