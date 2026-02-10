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
work_dir = "/home/wzy/大论文实验补齐/参数填写/图像生成/2"
os.chdir(work_dir)

# 筛选朝东坡向 45-135 度的区域
result = processing.run("native:rastercalc", {
    "LAYERS": "aspect.tif",
    "EXPRESSION": "(\"aspect@1\" >= 45) AND (\"aspect@1\" <= 135)",
    "OUTPUT": "aspect45_135.tif"
})

print(f"处理完成: {result['OUTPUT']}")
qgs.exitQgis()