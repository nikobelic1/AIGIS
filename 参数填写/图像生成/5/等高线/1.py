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
work_dir = "/home/wzy/大论文实验补齐/参数填写/图像生成/5/等高线"
os.chdir(work_dir)

print("=" * 60)
print("开始测试多个 GDAL 工具")
print("=" * 60)

# 测试1: gdal:contour - 等高线
print("\n[1/5] 测试 gdal:contour（等高线）...")
result1 = processing.run("gdal:contour", {
    "INPUT": "dem_terrain.tif",
    "INTERVAL": 50,
    "OUTPUT": "test_contours.shp"
})
print(f"✅ 等高线成功: {result1['OUTPUT']}")

# 测试2: gdal:hillshade - 山体阴影
print("\n[2/5] 测试 gdal:hillshade（山体阴影）...")
result2 = processing.run("gdal:hillshade", {
    "INPUT": "dem_terrain.tif",
    "Z_FACTOR": 1,
    "AZIMUTH": 315,
    "ALTITUDE": 45,
    "OUTPUT": "test_hillshade.tif"
})
print(f"✅ 山体阴影成功: {result2['OUTPUT']}")

# 测试3: gdal:slope - 坡度
print("\n[3/5] 测试 gdal:slope（坡度）...")
result3 = processing.run("gdal:slope", {
    "INPUT": "dem_terrain.tif",
    "AS_PERCENT": False,  # 输出角度而非百分比
    "OUTPUT": "test_slope.tif"
})
print(f"✅ 坡度计算成功: {result3['OUTPUT']}")

# 测试4: gdal:aspect - 坡向
print("\n[4/5] 测试 gdal:aspect（坡向）...")
result4 = processing.run("gdal:aspect", {
    "INPUT": "dem_terrain.tif",
    "TRIG_ANGLE": False,
    "ZERO_FLAT": False,
    "OUTPUT": "test_aspect.tif"
})
print(f"✅ 坡向计算成功: {result4['OUTPUT']}")

# 测试5: gdal:translate - 格式转换
print("\n[5/5] 测试 gdal:translate（格式转换）...")
result5 = processing.run("gdal:translate", {
    "INPUT": "dem_terrain.tif",
    "DATA_TYPE": 0,  # Use input layer data type
    "OUTPUT": "test_converted.tif"
})
print(f"✅ 格式转换成功: {result5['OUTPUT']}")

print("\n" + "=" * 60)
print("🎉 所有 GDAL 工具测试通过！")
print("=" * 60)
print("\n生成的文件:")
print("  - test_contours.shp (等高线矢量)")
print("  - test_hillshade.tif (山体阴影)")
print("  - test_slope.tif (坡度栅格)")
print("  - test_aspect.tif (坡向栅格)")
print("  - test_converted.tif (转换后的DEM)")
print(f"\n输出目录: {work_dir}")
qgs.exitQgis()