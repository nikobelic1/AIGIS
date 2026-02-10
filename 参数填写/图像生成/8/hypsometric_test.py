import os
import sys
from qgis.core import (QgsApplication, QgsRasterLayer, QgsVectorLayer, 
                       QgsGeometry, QgsFeature, QgsField, QgsVectorFileWriter)
from PyQt5.QtCore import QVariant
from processing.core.Processing import Processing

# 设置环境变量
os.environ["QGIS_PREFIX_PATH"] = "/mnt/data/wzy/conda_envs/AIGIS"
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, '/mnt/data/wzy/conda_envs/AIGIS/share/qgis/python')

QgsApplication.setPrefixPath(os.environ["QGIS_PREFIX_PATH"], True)
qgs = QgsApplication([], False)
qgs.initQgis()

import processing
Processing.initialize()

work_dir = "/home/wzy/大论文实验补齐/参数填写/图像生成/8"
os.chdir(work_dir)

print("步骤 1/3: 加载 DEM 并获取范围...")
dem_layer = QgsRasterLayer("dem_terrain.tif", "dem", "gdal")
if not dem_layer.isValid():
    raise Exception("无法加载 DEM 图层")

extent = dem_layer.extent()
crs = dem_layer.crs()
print(f"  DEM 范围: {extent.toString()}")
print(f"  坐标系: {crs.authid()}")

print("\n步骤 2/3: 创建边界多边形...")
# 手动创建边界多边形图层
# 创建内存矢量图层
boundary_layer = QgsVectorLayer(f"Polygon?crs={crs.authid()}", "boundary", "memory")
provider = boundary_layer.dataProvider()

# 添加 ID 字段
provider.addAttributes([QgsField("id", QVariant.Int)])
boundary_layer.updateFields()

# 创建矩形几何并添加要素
feature = QgsFeature()
feature.setGeometry(QgsGeometry.fromRect(extent))
feature.setAttributes([1])
provider.addFeatures([feature])
boundary_layer.updateExtents()

# 保存为 shapefile
output_shp = os.path.join(work_dir, "boundary.shp")
QgsVectorFileWriter.writeAsVectorFormat(
    boundary_layer,
    output_shp,
    "UTF-8",
    crs,
    "ESRI Shapefile"
)
print(f"  边界图层已创建: {output_shp}")

print("\n步骤 3/3: 运行 Hypsometric curves...")
# 运行 Hypsometric curves
hypso_result = processing.run("qgis:hypsometriccurves", {
    "INPUT_DEM": "dem_terrain.tif",
    "BOUNDARY_LAYER": output_shp,  # 使用创建的边界 shapefile
    "STEP": 100,
    "USE_PERCENTAGE": True,
    "OUTPUT_DIRECTORY": work_dir
})

print(f"\n✅ 成功！输出目录: {hypso_result['OUTPUT_DIRECTORY']}")
print(f"\n生成的文件:")
for filename in os.listdir(work_dir):
    if filename.startswith('histogram_'):
        print(f"  - {filename}")

# 不调用 exitQgis() 避免段错误
# qgs.exitQgis()
