import os
import sys
from qgis.core import QgsApplication, QgsVectorLayer, QgsField, QgsFeature, QgsGeometry, QgsPointXY, QgsProject
from qgis.PyQt.QtCore import QVariant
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
work_dir = "/home/wzy/大论文实验补齐/参数填写/图像生成/1"
os.chdir(work_dir)

# ---- 构造一个临时矢量图层，只有一个字段 "elevation" ----
layer = QgsVectorLayer("Point?crs=EPSG:4326&field=elevation:double", "test_layer", "memory")
dp = layer.dataProvider()
# 添加一个要素，确保图层非空
f = QgsFeature()
f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(120.0, 30.0)))
f.setAttributes([100.0])
dp.addFeature(f)
layer.updateExtents()

# ---- 故意引用不存在的字段 "nonexistent_field" ----
# 这会触发: _core.QgsProcessingException: Field 'nonexistent_field' was not found in layer
try:
    result = processing.run("qgis:selectbyattribute", {
        "INPUT": layer,
        "FIELD": "nonexistent_field",   # ← 故意写错的字段名，实际字段是 "elevation"
        "OPERATOR": 0,                   # =
        "VALUE": "100",
        "METHOD": 0,                     # 创建新选择
    })
    print(f"处理完成")
except Exception as e:
    print(f"捕获异常: {e}")

qgs.exitQgis()
