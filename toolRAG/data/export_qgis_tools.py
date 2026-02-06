import json
from qgis.core import (
    QgsApplication,
    QgsProcessingAlgorithm,
    QgsProcessingProvider,
    QgsApplication
)
from qgis.analysis import QgsNativeAlgorithms

# 初始化 QGIS 应用程序
QgsApplication.setPrefixPath("/usr", True)  # 替换为你的 QGIS 安装路径
qgs = QgsApplication([], False)
qgs.initQgis()

# 添加处理工具提供者
qgs.processingRegistry().addProvider(QgsNativeAlgorithms())

# 获取所有处理工具的信息
def get_all_tools():
    tools_info = []
    for provider in qgs.processingRegistry().providers():
        for algorithm in provider.algorithms():
            tool_info = {
                "Provider": provider.name(),
                "Tool": algorithm.displayName(),
                "Name": algorithm.name(),
                "Description": algorithm.shortHelpString(),
                "Parameters": []
            }
            for param in algorithm.parameterDefinitions():
                param_info = {
                    "Name": param.name(),
                    "Description": param.description(),
                    "Type": param.metaType()
                }
                tool_info["Parameters"].append(param_info)
            tools_info.append(tool_info)
    return tools_info

# 导出工具信息到 JSON 文件
def export_tools_to_json(file_path):
    tools_info = get_all_tools()
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(tools_info, f, ensure_ascii=False, indent=4)

# 执行导出
if __name__ == "__main__":
    output_file = "qgis_tools_info.json"  # 输出文件路径
    export_tools_to_json(output_file)
    print(f"工具信息已导出到 {output_file}")

# 释放 QGIS 应用程序资源
qgs.exitQgis()