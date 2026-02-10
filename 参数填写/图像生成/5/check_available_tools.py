import os
import sys
from qgis.core import QgsApplication

# 设置环境变量
os.environ["QGIS_PREFIX_PATH"] = "/mnt/data/wzy/conda_envs/AIGIS"
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, '/mnt/data/wzy/conda_envs/AIGIS/share/qgis/python')

# 初始化QGIS应用
QgsApplication.setPrefixPath(os.environ["QGIS_PREFIX_PATH"], True)
qgs = QgsApplication([], False)
qgs.initQgis()

from qgis.analysis import QgsNativeAlgorithms
QgsApplication.processingRegistry().addProvider(QgsNativeAlgorithms())

# 列出所有包含 hypsometric 或 terrain 的算法
print("搜索包含 'hypsometric' 或 'terrain' 的算法:\n")
found = False
for alg in QgsApplication.processingRegistry().algorithms():
    alg_id = alg.id().lower()
    alg_name = alg.displayName().lower()
    
    if 'hypsometric' in alg_id or 'hypsometric' in alg_name:
        print(f"✓ 找到: {alg.id()} - {alg.displayName()}")
        print(f"  Provider: {alg.provider().name()}")
        found = True
    elif 'terrain' in alg_name and 'raster' in alg_name:
        print(f"  地形工具: {alg.id()} - {alg.displayName()}")

if not found:
    print("❌ 没有找到 Hypsometric curves 工具")
    print("\n可用的提供者:")
    for provider in QgsApplication.processingRegistry().providers():
        print(f"  - {provider.id()}: {provider.name()}")

qgs.exitQgis()
