"""
任务1：已知道路信息(位置，限速)和两点坐标信息，计算两点间最短路径

任务2：显示两点250m范围内的可达道路

任务3：如果行驶速度为50km/h，在考虑道路限速的情况下，计算两点间的最快路径
"""
import os
import sys
from qgis.core import QgsApplication, QgsProject, QgsVectorLayer , QgsRectangle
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
work_dir = "/home/wzy/大论文实验补齐/QGISTest/NetworkAnalysis"

# 最短路径计算
shortest_path_params={
    "INPUT" : os.path.join(work_dir, "network_lines.shp") ,
    "STRATEGY" : "0" ,
    "START_POINT" : "-337683.4612964916741475,14891793.3248812425881624" ,
    "END_POINT" : "-338394.3781897454755381,14891385.9418196231126785" ,
    "OUTPUT" : os.path.join(work_dir, "shortest_path.shp")
}

processing.run("native:shortestpathpointtopoint", shortest_path_params)

service_area_params={
    "INPUT" : os.path.join(work_dir, "network_lines.shp") ,
    "START_POINTS" : os.path.join(work_dir, "network_points.shp"),
    "STRATEGY" : "0" ,
    "TRAVEL_COST" : 250 ,
    "OUTPUT" : os.path.join(work_dir, "service.shp")
}

processing.run("qgis:serviceareafromlayer", service_area_params)

fast_path_params={
    "INPUT" : os.path.join(work_dir, "network_lines.shp") ,
    "STRATEGY" : "1" ,
    "START_POINT" : "-337683.4612964916741475,14891793.3248812425881624" ,
    "END_POINT" : "-338394.3781897454755381,14891385.9418196231126785" ,
    "SPEED_FIELD" : "speed" ,
    "DEFAULT_SPEED" : 50 ,
    "OUTPUT" : os.path.join(work_dir, "fast_path.shp")
}

processing.run("native:shortestpathpointtopoint", fast_path_params)

# 加载保存后的图层
shortest_path_layer = QgsVectorLayer(os.path.join(work_dir, "shortest_path.shp"), "Shortest Path", "ogr")
service_layer = QgsVectorLayer(os.path.join(work_dir, "service.shp"), "Service Area", "ogr")
fast_path_layer = QgsVectorLayer(os.path.join(work_dir, "fast_path.shp"), "Shortest Path With Speed Limit", "ogr")

if not shortest_path_layer.isValid() or not service_layer.isValid() or not fast_path_layer.isValid():
    print("One or more layers failed to load!")
else:
    project.addMapLayer(shortest_path_layer)
    project.addMapLayer(service_layer)
    project.addMapLayer(fast_path_layer)

# 计算包含所有图层的合并范围
combined_extent = QgsRectangle()
combined_extent.combineExtentWith(shortest_path_layer.extent())
combined_extent.combineExtentWith(service_layer.extent())
combined_extent.combineExtentWith(fast_path_layer.extent())

# 保存项目
project.write(os.path.join(work_dir, "networkAnalysis.qgs"))

print("所有处理完成!")
print(f"输出文件保存在: {work_dir}")

# 清理
qgs.exitQgis()





