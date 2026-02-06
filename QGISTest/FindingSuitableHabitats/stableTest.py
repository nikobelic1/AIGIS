"""
你的任务是在开普半岛及其周边地区寻找适合一种稀有fynbos植物种类生长的栖息地。你调查的范围覆盖了开普敦和开普半岛，从北部的梅尔克博斯特兰德到南部的斯特兰德。植物学家为你提供了以下该物种表现出的偏好：
1、它生长在朝东的斜坡上
2、生长于坡度9度至30度之间的斜坡上
3、生长于年降雨量>1000毫米的地区
"""

import os
import sys
from qgis.core import QgsApplication, QgsProject, QgsVectorLayer, QgsRectangle, QgsRasterLayer
from qgis.analysis import QgsNativeAlgorithms

# 设置环境变量
os.environ["QGIS_PREFIX_PATH"] = "/mnt/data/wzy/conda_envs/AIGIS"
os.environ["QT_QPA_PLATFORM"] = "offscreen"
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
work_dir = "/home/wzy/大论文实验补齐/QGISTest/FindingSuitableHabitats"
os.chdir(work_dir)
print(f"工作目录: {os.getcwd()}")

# 山体阴影计算
hillshade_params = {
    "INPUT" : os.path.join(work_dir, "DEM30.tif"),
    "Z_FACTOR" : 1 ,
    "AZIMUTH" : 315 ,
    "V_ANGLE" : 45 ,
    "OUTPUT" : os.path.join(work_dir, "hillshade.tif")
}

processing.run("native:hillshade", hillshade_params)

# 坡度计算，原案例中以百分比表示，但是用gdal工具会出现问题，因此换成角度表示
slope_params = {
    "INPUT" : os.path.join(work_dir, "DEM30.tif"),
    "Z_FACTOR" : 1 ,
    "OUTPUT" : os.path.join(work_dir, "slope.tif")
}

processing.run("qgis:slope", slope_params)

# 坡向计算
aspect_params = {
    "INPUT": os.path.join(work_dir, "DEM30.tif"),
    "Z_FACTOR": 1,
    "OUTPUT": os.path.join(work_dir, "aspect.tif")
}

processing.run("qgis:aspect", aspect_params)

# 坡度筛选
slope9_30_params = {
    "LAYERS": os.path.join(work_dir, "slope.tif"),
    "EXPRESSION": "(\"slope@1\" > 9) AND (\"slope@1\" < 30)",
    "OUTPUT": os.path.join(work_dir, "slope9_30.tif")
}

processing.run("native:rastercalc", slope9_30_params)

# 坡向筛选
aspect45_135_params = {
    "LAYERS": os.path.join(work_dir, "aspect.tif"),
    "EXPRESSION": "\"aspect@1\" > 45 AND \"aspect@1\" < 135",
    "OUTPUT": os.path.join(work_dir, "aspect45_135.tif")
}

processing.run("native:rastercalc", aspect45_135_params)

# 降雨量筛选
rainfall_1000_params = {
    "LAYERS": os.path.join(work_dir, "Rainfall30.tif"),
    "EXPRESSION": "\"Rainfall30@1\" > 1000",
    "OUTPUT": os.path.join(work_dir, "rainfall_1000.tif")
}

processing.run("native:rastercalc", rainfall_1000_params)

# 合并栅格
aspect_slope_rainfall_params = {
    "LAYERS": [os.path.join(work_dir, "slope9_30.tif"),os.path.join(work_dir, "aspect45_135.tif"),os.path.join(work_dir, "rainfall_1000.tif")] ,
    "EXPRESSION": "\"aspect45_135@1\" * \"slope9_30@1\" * \"rainfall_1000@1\"",
    "OUTPUT": os.path.join(work_dir, "aspect_slope_rainfall.tif")
}

processing.run("native:rastercalc", aspect_slope_rainfall_params)

# 加载保存后的图层
hillshade_layer = QgsRasterLayer(os.path.join(work_dir, "hillshade.tif"), "hillshade", "gdal")
slope_layer = QgsRasterLayer(os.path.join(work_dir, "slope.tif"), "Slope", "gdal")
aspect_layer = QgsRasterLayer(os.path.join(work_dir, "aspect.tif"), "Aspect", "gdal")
slope9_30_layer = QgsRasterLayer(os.path.join(work_dir, "slope9_30.tif"), "slope9_30", "gdal")
aspect45_135_layer = QgsRasterLayer(os.path.join(work_dir, "aspect45_135.tif"), "aspect45_135", "gdal")
rainfall_1000_layer = QgsRasterLayer(os.path.join(work_dir, "rainfall_1000.tif"), "rainfall_1000", "gdal")
aspect_slope_rainfall_layer = QgsRasterLayer(os.path.join(work_dir, "aspect_slope_rainfall.tif"), "aspect_slope_rainfall", "gdal")

if not aspect_slope_rainfall_layer.isValid():
    print("Layer failed to load!")
else:
    project.addMapLayer(aspect_slope_rainfall_layer)

# 保存项目
project.write(os.path.join(work_dir, "aspect_slope_rainfall.qgs"))

print("所有处理完成!")
print(f"输出文件保存在: {work_dir}")

# 清理
qgs.exitQgis()