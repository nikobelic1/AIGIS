import os
import sys
import json

# 设置QGIS环境
os.environ["QGIS_PREFIX_PATH"] = "/home/wzy/miniconda3/envs/AIGIS"
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, '/home/wzy/miniconda3/envs/AIGIS/share/qgis/python')

from qgis.core import QgsApplication
from qgis.analysis import QgsNativeAlgorithms

# 初始化QGIS
QgsApplication.setPrefixPath(os.environ["QGIS_PREFIX_PATH"], True)
qgs = QgsApplication([], False)
qgs.initQgis()

# 添加native provider
QgsApplication.processingRegistry().addProvider(QgsNativeAlgorithms())

# 获取所有算法
registry = QgsApplication.processingRegistry()
algorithms = registry.algorithms()

tools_info = []

for alg in algorithms:
    provider_id = alg.provider().id()
    if provider_id in ['native', 'qgis']:
        tool_info = {
            'id': alg.id(),
            'name': alg.name(),
            'displayName': alg.displayName(),
            'shortDescription': alg.shortDescription(),
            'group': alg.group(),
            'groupId': alg.groupId(),
            'provider': provider_id,
            'tags': alg.tags(),
            'parameters': []
        }
        
        # 获取参数信息
        for param in alg.parameterDefinitions():
            param_info = {
                'name': param.name(),
                'description': param.description(),
                'type': param.type(),
                'defaultValue': str(param.defaultValue()) if param.defaultValue() is not None else None,
                'optional': bool(param.flags() & param.FlagOptional),
                'advanced': bool(param.flags() & param.FlagAdvanced)
            }
            tool_info['parameters'].append(param_info)
        
        # 获取输出信息
        tool_info['outputs'] = []
        for output in alg.outputDefinitions():
            output_info = {
                'name': output.name(),
                'description': output.description(),
                'type': output.type()
            }
            tool_info['outputs'].append(output_info)
        
        tools_info.append(tool_info)

# 保存到json文件
with open('/home/wzy/大论文实验补齐/qgis_tools_export.json', 'w', encoding='utf-8') as f:
    json.dump(tools_info, f, ensure_ascii=False, indent=2)

print(f"Exported {len(tools_info)} tools to qgis_tools_export.json")

# 退出QGIS
qgs.exitQgis()