"""
任务1：获得主干道50m范围的缓冲区
流程1：road缓冲区处理
工具：native:buffer
参数：buffer_params = {
    "INPUT": "roads.shp",
    "DISTANCE": 50,
    "SEGMENTS": 5,
    "DISSOLVE": True,
    "OUTPUT": "roads_buffer.shp"
}

任务2：获得学校1km的缓冲区，并将其与道路50m缓冲区图层一起显示
流程1：schools缓冲区处理
工具：native:buffer
参数：parameter_dictionary = {
    "INPUT": "schools.shp",
    "DISTANCE": 1000,
    "SEGMENTS": 5,
    "DISSOLVE": True,
    "OUTPUT": "schools_buffer.shp"
}

任务3：重叠区域计算
流程1：重叠区域计算
工具：qgis:intersection
参数：intersection_params = {
    "INPUT": "schools_buffer.shp",
    "OVERLAY": "roads_buffer.shp",
    "OUTPUT": "distance_of_schools_and_roads.shp"
}
"""
import os
import sys
from qgis.core import QgsApplication, QgsProject, QgsVectorLayer, QgsRectangle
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
work_dir = "/home/wzy/大论文实验补齐/QGISTest/DistanceOfSchoolsAndRoads"
os.chdir(work_dir)
print(f"工作目录: {os.getcwd()}")

# 道路缓冲区参数和执行
buffer_params_roads = {
    "INPUT": os.path.join(work_dir, "roads.shp"),
    "DISTANCE": 50,
    "SEGMENTS": 5,
    "DISSOLVE": True,
    "OUTPUT": os.path.join(work_dir, "roads_buffer.shp")
}
processing.run("native:buffer", buffer_params_roads)

# 学校缓冲区参数和执行
buffer_params_schools = {
    "INPUT": os.path.join(work_dir, "schools.shp"),
    "DISTANCE": 1000,
    "SEGMENTS": 5,
    "DISSOLVE": True,
    "OUTPUT": os.path.join(work_dir, "schools_buffer.shp")
}
processing.run("native:buffer", buffer_params_schools)

# 计算两个缓冲区的交叉（重叠）区域
intersection_params = {
    "INPUT": os.path.join(work_dir, "schools_buffer.shp"),
    "OVERLAY": os.path.join(work_dir, "roads_buffer.shp"),
    "OUTPUT": os.path.join(work_dir, "distance_of_schools_and_roads.shp")
}
processing.run("qgis:intersection", intersection_params)

# 加载保存后的图层
buffered_roads_layer = QgsVectorLayer(os.path.join(work_dir, "roads_buffer.shp"), "Buffered Roads", "ogr")
buffered_schools_layer = QgsVectorLayer(os.path.join(work_dir, "schools_buffer.shp"), "Buffered Schools", "ogr")
intersection_layer = QgsVectorLayer(os.path.join(work_dir, "distance_of_schools_and_roads.shp"), "Intersection Area", "ogr")

if not buffered_roads_layer.isValid() or not buffered_schools_layer.isValid() or not intersection_layer.isValid():
    print("❌ One or more layers failed to load!")
else:
    project.addMapLayer(buffered_roads_layer)
    project.addMapLayer(buffered_schools_layer)
    project.addMapLayer(intersection_layer)
    print("✅ All layers loaded successfully")

# 保存项目
project.write(os.path.join(work_dir, "new_project.qgs"))
print(f"✅ Project saved to {os.path.join(work_dir, 'new_project.qgs')}")

print("\n✅ 任务完成！")
print(f"  - 道路缓冲区: roads_buffer.shp")
print(f"  - 学校缓冲区: schools_buffer.shp")
print(f"  - 交集区域: distance_of_schools_and_roads.shp")

# 清理QGIS
qgs.exitQgis()