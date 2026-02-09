import json
from typing import Dict, List, Any

def simplify_parameters(tools_data: List[Dict]) -> List[Dict]:
    """
    简化 QGIS 工具的参数格式
    
    从详细的参数数组格式：
    "parameters": [
        {"name": "INPUT", "description": "...", "type": "...", ...},
        ...
    ]
    
    转换为简洁的键值对格式：
    "parameters": {
        "INPUT": "...",
        "OUTPUT": "...",
        ...
    }
    """
    simplified_tools = []
    
    for tool in tools_data:
        simplified_tool = {
            "id": tool.get("id", ""),
            "name": tool.get("name", ""),
            "displayName": tool.get("displayName", ""),
            "shortDescription": tool.get("shortDescription", ""),
            "group": tool.get("group", ""),
            "groupId": tool.get("groupId", ""),
            "provider": tool.get("provider", ""),
            "tags": tool.get("tags", [])
        }
        
        # 简化 parameters
        parameters = tool.get("parameters", [])
        if parameters:
            simplified_params = {}
            for param in parameters:
                # 处理两种参数格式
                param_name = param.get("name", "")
                param_desc = param.get("description", "")
                param_type = param.get("type", "") or param.get("typeName", "")
                optional = param.get("optional", False)
                
                if not param_name:
                    continue
                
                # 根据参数类型生成提示信息
                if "Destination" in param_type or "OUTPUT" in param_name.upper() or "output" in param_desc.lower():
                    hint = f"Please input output {param_desc.lower()}" if param_desc else "Please input output path"
                elif "INPUT" in param_name.upper() or "layer" in param_desc.lower() or "raster" in param_type.lower() or "source" in param_type.lower():
                    hint = f"Please input {param_desc.lower()}" if param_desc else "Please input layer path"
                else:
                    # 对于数值/字符串参数，使用默认值或描述
                    default_value = param.get("defaultValue")
                    # 过滤掉无效的默认值（比如内置方法引用）
                    if default_value is not None and not str(default_value).startswith("<built-in"):
                        simplified_params[param_name] = default_value
                        continue
                    else:
                        hint = param_desc if param_desc else f"Please specify {param_name}"
                
                # 对于路径类参数，用列表包装（与 test_unified_extracted.json 保持一致）
                if "path" in hint.lower() or "Destination" in param_type or "output" in param_name.lower():
                    simplified_params[param_name] = [hint] if not optional else hint
                else:
                    simplified_params[param_name] = hint
            
            simplified_tool["parameters"] = simplified_params
        else:
            simplified_tool["parameters"] = {}
        
        # 简化 outputs（可选）
        outputs = tool.get("outputs", [])
        if outputs:
            simplified_outputs = {}
            for output in outputs:
                output_name = output.get("name", "")
                output_desc = output.get("description", "")
                simplified_outputs[output_name] = output_desc
            simplified_tool["outputs"] = simplified_outputs
        else:
            simplified_tool["outputs"] = {}
        
        simplified_tools.append(simplified_tool)
    
    return simplified_tools


def main():
    # 读取原始文件
    input_file = "qgis_tools_full.json"
    output_file = "qgis_tools_simplified_native_qgis.json"
    
    print(f"正在读取 {input_file}...")
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 提取 algorithms 数组
    tools_data = data.get("algorithms", []) if isinstance(data, dict) else data
    
    print(f"共有 {len(tools_data)} 个工具")
    
    # 筛选 native 和 qgis 的工具
    print("正在筛选 native 和 qgis 工具...")
    filtered_tools = []
    for tool in tools_data:
        provider = tool.get("provider", "")
        # 检查 provider 是否包含 "native" 或 "QGIS"
        if "native" in provider.lower() or provider == "QGIS":
            filtered_tools.append(tool)
    
    print(f"筛选后剩余 {len(filtered_tools)} 个工具 (native + QGIS)")
    
    # 简化参数格式
    print("正在简化参数格式...")
    simplified_data = simplify_parameters(filtered_tools)
    
    # 保存简化后的文件
    print(f"正在保存到 {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(simplified_data, f, indent=2, ensure_ascii=False)
    
    print("✅ 完成！")
    print(f"\n原始文件: {input_file}")
    print(f"简化文件: {output_file}")
    
    # 显示示例对比
    print("\n--- 示例对比 ---")
    # 找一个有参数的工具作为示例
    for tool in filtered_tools:
        if tool.get("parameters") and len(tool.get("parameters", [])) > 0:
            original_tool = tool
            tool_id = tool.get("id")
            # 找到对应的简化版本
            simplified_tool = next((t for t in simplified_data if t.get("id") == tool_id), None)
            
            print(f"\n工具: {tool.get('displayName')} (Provider: {tool.get('provider')})")
            print("\n原始格式 (前2个参数):")
            print(json.dumps({"parameters": original_tool.get("parameters")[:2]}, indent=2, ensure_ascii=False))
            print("\n简化格式:")
            print(json.dumps({"parameters": simplified_tool.get("parameters")}, indent=2, ensure_ascii=False))
            break
    
    # 统计信息
    print("\n--- 统计信息 ---")
    provider_counts = {}
    for tool in filtered_tools:
        provider = tool.get("provider", "Unknown")
        provider_counts[provider] = provider_counts.get(provider, 0) + 1
    print("按 Provider 分类:")
    for provider, count in sorted(provider_counts.items()):
        print(f"  {provider}: {count} 个工具")


if __name__ == "__main__":
    main()
