#!/usr/bin/env python3
"""
从qgisToolMCP源代码提取精确的algorithm_id映射
扫描所有services/*/src/*/tools/*.py文件，提取工具函数和Algorithm ID注释
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Any


def extract_algorithm_id_from_docstring(docstring: str) -> str:
    """从docstring中提取Algorithm ID"""
    if not docstring:
        return None
    
    # 匹配 "Algorithm ID: native:xxx" 或 "Algorithm ID: gdal:xxx"
    pattern = r'Algorithm ID:\s*([a-z]+:[a-z0-9_]+)'
    match = re.search(pattern, docstring, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


def extract_tool_info_from_file(file_path: str) -> List[Dict[str, Any]]:
    """从Python文件中提取工具信息"""
    tools = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 匹配 @mcp.tool() 装饰的函数
        # 捕获函数名和完整的docstring
        pattern = r'@mcp\.tool\(\)\s+def\s+([a-z_][a-z0-9_]*)\s*\([^)]*\)\s*->[^:]*:\s*"""(.*?)"""'
        matches = re.finditer(pattern, content, re.DOTALL)
        
        for match in matches:
            function_name = match.group(1)
            docstring = match.group(2)
            
            # 从docstring提取算法ID
            algorithm_id = extract_algorithm_id_from_docstring(docstring)
            
            if algorithm_id:
                # 提取工具描述（第一行）
                description_lines = [line.strip() for line in docstring.split('\n') if line.strip()]
                description = description_lines[0] if description_lines else ""
                
                tools.append({
                    "mcp_function_name": function_name,
                    "algorithm_id": algorithm_id,
                    "description": description,
                    "source_file": file_path
                })
    
    except Exception as e:
        print(f"✗ 读取文件失败 {file_path}: {e}")
    
    return tools


def scan_qgis_mcp_services(base_path: str = "/home/wzy/qgisToolMCP/services") -> Dict[str, Any]:
    """扫描所有MCP服务目录，提取工具映射"""
    
    all_tools = {}
    service_summary = {}
    
    services_dir = Path(base_path)
    
    # 遍历所有服务目录
    for service_dir in services_dir.glob("qgis-*-mcp"):
        service_name = service_dir.name
        print(f"\n扫描服务: {service_name}")
        
        # 查找tools目录
        tools_dirs = list(service_dir.glob("src/*/tools"))
        
        if not tools_dirs:
            print(f"  ⚠ 未找到tools目录")
            continue
        
        service_tools = []
        
        for tools_dir in tools_dirs:
            # 扫描所有Python文件
            for py_file in tools_dir.glob("*.py"):
                if py_file.name.startswith("__"):
                    continue
                
                print(f"  扫描文件: {py_file.name}")
                tools = extract_tool_info_from_file(str(py_file))
                service_tools.extend(tools)
                
                for tool in tools:
                    print(f"    ✓ {tool['mcp_function_name']} → {tool['algorithm_id']}")
        
        if service_tools:
            service_summary[service_name] = {
                "tool_count": len(service_tools),
                "tools": service_tools
            }
            
            # 建立algorithm_id到MCP工具的映射
            for tool in service_tools:
                alg_id = tool["algorithm_id"]
                all_tools[alg_id] = {
                    "mcp_service": service_name,
                    "mcp_function_name": tool["mcp_function_name"],
                    "description": tool["description"],
                    "source_file": tool["source_file"]
                }
        
        print(f"  ✓ 找到 {len(service_tools)} 个工具")
    
    return {
        "services": service_summary,
        "mapping": all_tools,
        "total_tools": len(all_tools),
        "total_services": len(service_summary)
    }


def merge_with_corpus(source_code_mapping: Dict, corpus_file: str = "qgis_tool_corpus.json"):
    """合并源代码映射和工具语料库"""
    
    # 加载工具语料库
    with open(corpus_file, 'r', encoding='utf-8') as f:
        corpus = json.load(f)
    
    # 建立完整映射
    complete_mapping = {}
    matched = 0
    unmatched_in_source = []
    
    for tool in corpus:
        algorithm_id = tool["Tool_id"]
        
        if algorithm_id in source_code_mapping["mapping"]:
            # 找到精确匹配
            mcp_info = source_code_mapping["mapping"][algorithm_id]
            
            complete_mapping[algorithm_id] = {
                "tool_name": tool["Tool"],
                "algorithm_id": algorithm_id,
                "mcp_function_name": mcp_info["mcp_function_name"],
                "mcp_service": mcp_info["mcp_service"],
                "description": tool["Tool_description"],
                "group": tool["group"],
                "match_type": "exact_from_source",
                "source_file": mcp_info["source_file"]
            }
            matched += 1
        else:
            unmatched_in_source.append({
                "algorithm_id": algorithm_id,
                "tool_name": tool["Tool"],
                "group": tool["group"]
            })
    
    return {
        "metadata": {
            "total_corpus_tools": len(corpus),
            "matched_from_source": matched,
            "unmatched": len(unmatched_in_source),
            "source_code_services": source_code_mapping["total_services"],
            "source_code_tools": source_code_mapping["total_tools"]
        },
        "mapping": complete_mapping,
        "unmatched_tools": unmatched_in_source
    }


def main():
    print("=" * 70)
    print("从qgisToolMCP源代码提取精确映射")
    print("=" * 70)
    
    # 扫描源代码
    print("\n步骤1: 扫描源代码...")
    source_mapping = scan_qgis_mcp_services()
    
    print(f"\n扫描结果:")
    print(f"  总服务数: {source_mapping['total_services']}")
    print(f"  总工具数: {source_mapping['total_tools']}")
    
    # 保存源代码映射
    source_output = "/home/wzy/大论文实验补齐/tool_toolMapping/mcp_source_code_mapping.json"
    with open(source_output, 'w', encoding='utf-8') as f:
        json.dump(source_mapping, f, ensure_ascii=False, indent=2)
    print(f"\n✓ 源代码映射已保存: {source_output}")
    
    # 合并语料库
    print("\n步骤2: 合并工具语料库...")
    complete_mapping = merge_with_corpus(source_mapping)
    
    print(f"\n合并结果:")
    print(f"  语料库工具总数: {complete_mapping['metadata']['total_corpus_tools']}")
    print(f"  精确匹配: {complete_mapping['metadata']['matched_from_source']}")
    print(f"  未匹配: {complete_mapping['metadata']['unmatched']}")
    
    # 保存完整映射
    complete_output = "/home/wzy/大论文实验补齐/tool_toolMapping/complete_mcp_mapping.json"
    with open(complete_output, 'w', encoding='utf-8') as f:
        json.dump(complete_mapping, f, ensure_ascii=False, indent=2)
    print(f"\n✓ 完整映射已保存: {complete_output}")
    
    # 显示示例
    print("\n" + "=" * 70)
    print("映射示例 (前10个):")
    print("=" * 70)
    for i, (alg_id, info) in enumerate(list(complete_mapping["mapping"].items())[:10]):
        print(f"\n{i+1}. {info['tool_name']}")
        print(f"   Algorithm ID: {alg_id}")
        print(f"   MCP Function: {info['mcp_function_name']}")
        print(f"   Service: {info['mcp_service']}")
        print(f"   Group: {info['group']}")
    
    # 按服务统计
    print("\n" + "=" * 70)
    print("按服务统计:")
    print("=" * 70)
    service_stats = {}
    for info in complete_mapping["mapping"].values():
        service = info["mcp_service"]
        service_stats[service] = service_stats.get(service, 0) + 1
    
    for service, count in sorted(service_stats.items(), key=lambda x: x[1], reverse=True):
        print(f"  {service}: {count} 个工具")


if __name__ == "__main__":
    main()
