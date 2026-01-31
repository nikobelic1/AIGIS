#!/usr/bin/env python
"""
快速测试QGIS环境并提取工具映射
Quick test QGIS environment and extract tool mapping
"""

import sys
import os

# 设置环境变量
os.environ['QGIS_PREFIX_PATH'] = '/mnt/data/wzy/conda_envs/AIGIS'
os.environ['QT_QPA_PLATFORM'] = 'offscreen'  # 无显示器模式
sys.path.insert(0, '/mnt/data/wzy/conda_envs/AIGIS/share/qgis/python')

print("正在导入QGIS...")
try:
    from qgis.core import QgsApplication
    print("✅ QGIS导入成功")
    
    # 初始化QGIS（无GUI）
    QgsApplication.setPrefixPath('/mnt/data/wzy/conda_envs/AIGIS', True)
    qgs = QgsApplication([], False)
    qgs.initQgis()
    print("✅ QGIS初始化成功")
    
    # 获取处理算法
    print("正在初始化Processing框架...")
    from qgis.analysis import QgsNativeAlgorithms
    
    # 注册native算法提供者
    QgsApplication.processingRegistry().addProvider(QgsNativeAlgorithms())
    print("✅ Processing框架初始化成功")
    
    # 获取算法列表
    registry = QgsApplication.processingRegistry()
    algorithms = list(registry.algorithms())
    print(f"✅ 共找到 {len(algorithms)} 个处理算法")
    
    # 导入正则表达式用于清理HTML
    import re
    
    def clean_html(text):
        """清理HTML标签"""
        if not text:
            return ""
        # 移除HTML标签
        text = re.sub(r'<[^>]+>', '', text)
        # 清理多余空白
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def safe_get(func, default=""):
        """安全获取属性值"""
        try:
            result = func()
            return clean_html(result) if result else default
        except:
            return default
    
    # 创建映射表（简单格式）
    tool_mapping = {}
    # 创建工具语料库（详细格式）
    tool_corpus = []
    
    for alg in algorithms:
        display_name = alg.displayName()
        algorithm_id = alg.id()
        
        # 简单映射表
        tool_mapping[display_name] = algorithm_id
        
        # 提取所有描述信息
        short_description = safe_get(lambda: alg.shortDescription())
        long_description = safe_get(lambda: alg.longDescription())
        help_string = safe_get(lambda: alg.helpString())
        short_help_string = safe_get(lambda: alg.shortHelpString())
        
        # 提取参数信息
        parameters = []
        try:
            for param in alg.parameterDefinitions():
                param_info = {
                    "name": param.name(),
                    "description": param.description(),
                    "type": param.type(),
                    "optional": param.flags() & 0x02 != 0,  # FlagOptional = 2
                }
                
                # 添加默认值（如果有）
                try:
                    default_value = param.defaultValue()
                    if default_value is not None:
                        param_info["default_value"] = str(default_value)
                except:
                    pass
                
                parameters.append(param_info)
        except Exception as e:
            pass
        
        # 提取输出信息
        outputs = []
        try:
            for output in alg.outputDefinitions():
                output_info = {
                    "name": output.name(),
                    "description": output.description(),
                    "type": output.type()
                }
                outputs.append(output_info)
        except:
            pass
        
        # 其他元信息
        try:
            group_name = alg.group()
            group_id = alg.groupId()
            tags = alg.tags()
            svg_icon_path = alg.svgIconPath() if hasattr(alg, 'svgIconPath') else ""
        except:
            group_name = ""
            group_id = ""
            tags = []
            svg_icon_path = ""
        
        # 添加到语料库
        tool_info = {
            "Tool": display_name,
            "Tool_id": algorithm_id,
            "Tool_description": short_help_string or short_description or long_description or help_string or f"QGIS processing algorithm: {display_name}",
            "short_description": short_description,
            "long_description": long_description,
            "help_string": help_string,
            "short_help_string": short_help_string,
            "group": group_name,
            "group_id": group_id,
            "tags": tags if isinstance(tags, list) else [],
            "parameters": parameters,
            "outputs": outputs
        }
        
        tool_corpus.append(tool_info)
    
    
    # 显示前3个示例（完整信息）
    print("\n前3个算法详细信息示例:")
    for i, item in enumerate(tool_corpus[:3]):
        print(f"\n{'='*60}")
        print(f"  {i+1}. {item['Tool']}")
        print(f"     ID: {item['Tool_id']}")
        print(f"     Group: {item['group']}")
        print(f"     描述: {item['Tool_description'][:150]}...")
        if item['parameters']:
            print(f"     参数数量: {len(item['parameters'])}")
            for j, param in enumerate(item['parameters'][:3]):
                print(f"       - {param['name']}: {param['description']} ({'可选' if param['optional'] else '必需'})")
        if item['outputs']:
            print(f"     输出数量: {len(item['outputs'])}")
    print(f"{'='*60}\n")
    
    # 保存映射表（简单格式）
    import json
    mapping_file = '/home/wzy/大论文实验补齐/tool_toolMapping/qgis_tool_mapping.json'
    with open(mapping_file, 'w', encoding='utf-8') as f:
        json.dump(tool_mapping, f, ensure_ascii=False, indent=2, sort_keys=True)
    print(f"✅ 映射表已保存到: {mapping_file}")
    
    # 保存工具语料库（详细格式）
    corpus_file = '/home/wzy/大论文实验补齐/tool_toolMapping/qgis_tool_corpus.json'
    with open(corpus_file, 'w', encoding='utf-8') as f:
        json.dump(tool_corpus, f, ensure_ascii=False, indent=2)
    print(f"✅ 工具语料库已保存到: {corpus_file}")
    
    # 统计信息
    total_params = sum(len(t['parameters']) for t in tool_corpus)
    total_outputs = sum(len(t['outputs']) for t in tool_corpus)
    print(f"\n📊 统计信息:")
    print(f"   - 工具总数: {len(tool_corpus)}")
    print(f"   - 参数总数: {total_params}")
    print(f"   - 输出总数: {total_outputs}")
    print(f"   - 平均参数数: {total_params/len(tool_corpus):.1f}")
    print(f"   - 平均输出数: {total_outputs/len(tool_corpus):.1f}")
    
    # 清理
    qgs.exitQgis()
    print("✅ 测试完成，QGIS环境工作正常")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
