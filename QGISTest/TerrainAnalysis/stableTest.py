"""
任务1：计算斜率
任务2：计算坡向
任务3：寻找朝北的坡向(最终结果false:0，true:1)
任务4：计算斜率小于2度与小于5度的区域
任务5：寻找最佳区域：坡度小于5度并且坡向朝北，如果坡度小于2度则坡向不作考虑
"""
import os
import sys
from qgis.core import QgsApplication, QgsProject, QgsRasterLayer
from qgis.analysis import QgsNativeAlgorithms

# 设置环境变量
os.environ["QGIS_PREFIX_PATH"] = "/mnt/data/wzy/conda_envs/AIGIS"
os.environ["QT_QPA_PLATFORM"] = "offscreen"  # 无显示器模式
sys.path.insert(0, '/mnt/data/wzy/conda_envs/AIGIS/share/qgis/python')

# 初始化QGIS应用
QgsApplication.setPrefixPath(os.environ["QGIS_PREFIX_PATH"], True)
qgs = QgsApplication([], False)
qgs.initQgis()

# 初始化 Processing 工具箱
QgsApplication.processingRegistry().addProvider(QgsNativeAlgorithms())
import processing

# 读取QGIS项目
project = QgsProject.instance()

# 设置工作目录
work_dir = "/home/wzy/大论文实验补齐/QGISTest/TerrainAnalysis"

# 斜率计算
slope_params = {
    "INPUT": os.path.join(work_dir, "srtm_41_19.tif"),
    "Z_FACTOR": 1,
    "OUTPUT": os.path.join(work_dir, "slope.tif")
}

processing.run("native:slope", slope_params)

# 坡向计算
aspect_params = {
    "INPUT": os.path.join(work_dir, "srtm_41_19.tif"),
    "Z_FACTOR": 1,
    "OUTPUT": os.path.join(work_dir, "aspect.tif")
}

processing.run("native:aspect", aspect_params)

# 寻找朝北的坡向(name@1:图层名称@波段)
north_facing_aspect_params = {
    "LAYERS" : os.path.join(work_dir, "aspect.tif"),
    "EXPRESSION" : "\"aspect@1\" <= 90 OR \"aspect@1\" >= 270",
    "OUTPUT" : os.path.join(work_dir, "aspect_north.tif")
}

processing.run("native:rastercalc", north_facing_aspect_params)

# 计算坡度小于2度的区域
slope_lte2_params ={
    "LAYERS": os.path.join(work_dir, "slope.tif"),
    "EXPRESSION": "\"slope@1\" <= 2",
    "OUTPUT": os.path.join(work_dir, "slope_lte2.tif")
}

processing.run("native:rastercalc", slope_lte2_params)

# 计算坡度小于5度的区域
slope_lte5_params ={
    "LAYERS": os.path.join(work_dir, "slope.tif"),
    "EXPRESSION": "\"slope@1\" <= 5",
    "OUTPUT": os.path.join(work_dir, "slope_lte5.tif")
}

processing.run("native:rastercalc", slope_lte5_params)

# 寻找最佳区域
finding_areas_params ={
    "LAYERS": [os.path.join(work_dir, "aspect_north.tif"),os.path.join(work_dir, "slope_lte2.tif"),os.path.join(work_dir, "slope_lte5.tif")],
    "EXPRESSION": "( \"aspect_north@1\" = 1 AND \"slope_lte5@1\" = 1 ) OR \"slope_lte2@1\" = 1",
    "OUTPUT": os.path.join(work_dir, "best_areas.tif")
}

processing.run("native:rastercalc", finding_areas_params)

# 加载保存后的图层
slope_layer = QgsRasterLayer(os.path.join(work_dir, "slope.tif"), "Slope", "gdal")
aspect_layer = QgsRasterLayer(os.path.join(work_dir, "aspect.tif"), "Aspect", "gdal")
aspect_north_layer = QgsRasterLayer(os.path.join(work_dir, "aspect_north.tif"), "Aspect North", "gdal")
slope_lte2_layer = QgsRasterLayer(os.path.join(work_dir, "slope_lte2.tif"), "slope_lte2", "gdal")
slope_lte5_layer = QgsRasterLayer(os.path.join(work_dir, "slope_lte5.tif"), "slope_lte5", "gdal")
best_areas_layer = QgsRasterLayer(os.path.join(work_dir, "best_areas.tif"), "Best Areas", "gdal")

if not best_areas_layer.isValid():
    print("Layer failed to load!")
else:
    project.addMapLayer(best_areas_layer)

# 保存项目
project.write(os.path.join(work_dir, "best_areas.qgs"))

print("所有处理完成!")
print(f"输出文件保存在: {work_dir}")

# 清理
qgs.exitQgis()







