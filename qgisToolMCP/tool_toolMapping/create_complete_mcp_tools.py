#!/usr/bin/env python3
"""
创建完整的MCP工具映射
直接使用MCP源代码作为权威工具列表
"""

import json
import asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client


async def get_tool_details_from_mcp(service_name, port):
    """从MCP服务获取工具详细信息"""
    url = f"http://localhost:{port}/sse"
    tools = []
    
    try:
        async with sse_client(url) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools_result = await session.list_tools()
                
                for tool in tools_result.tools:
                    tools.append({
                        "name": tool.name,
                        "description": tool.description or "",
                        "inputSchema": tool.inputSchema
                    })
                    
        print(f"✓ {service_name}: {len(tools)} 个工具")
        return tools
    except Exception as e:
        print(f"✗ {service_name}: {e}")
        return []


async def build_complete_mapping():
    """构建完整的工具映射"""
    
    # 1. 加载源代码映射（有algorithm_id）
    with open('/home/wzy/大论文实验补齐/tool_toolMapping/mcp_source_code_mapping.json', 'r') as f:
        source_mapping = json.load(f)
    
    # 2. 定义MCP服务端口（根据源代码映射）
    service_port_mapping = {}
    for service_info in source_mapping['services'].values():
        for tool in service_info['tools']:
            service_name = tool['source_file'].split('/services/')[1].split('/')[0]
            # 根据README中的端口分配
            if 'buffer' in service_name:
                port = 32821
            elif 'hull-bounds' in service_name:
                port = 32822
            elif 'vertex' in service_name:
                port = 32823
            elif 'analysis-overlay' in service_name:
                port = 32824
            elif 'general-creation' in service_name:
                port = 32825
            elif 'geometry-transform' in service_name:
                port = 32826
            elif 'polygon-line' in service_name:
                port = 32827
            elif 'table-selection' in service_name:
                port = 32828
            elif 'raster-analysis' in service_name:
                port = 32829
            elif 'raster-tools-creation' in service_name:
                port = 32830
            elif 'gdal-raster' in service_name:
                port = 32831
            elif 'gdal-vector' in service_name:
                port = 32832
            elif 'cartography-plots' in service_name:
                port = 32833
            elif 'database-network' in service_name:
                port = 32834
            elif 'metadata-reader' in service_name:
                port = 32835
            else:
                port = 0
            service_port_mapping[service_name] = port
            break
    
    mcp_services = {
        "qgis-vector-geometry-buffer-mcp": 32821,
        "qgis-vector-analysis-mcp": 32822,
        "qgis-vector-general-mcp": 32823,
        "qgis-vector-overlay-mcp": 32824,
        "qgis-vector-selection-mcp": 32825,
        "qgis-vector-geometry-transform-mcp": 32826,
        "qgis-vector-creation-mcp": 32827,
        "qgis-vector-table-mcp": 32828,
        "qgis-raster-analysis-mcp": 32829,
        "qgis-raster-terrain-mcp": 32830,
        "qgis-gdal-raster-mcp": 32831,
        "qgis-gdal-vector-mcp": 32832,
        "qgis-layer-tools-mcp": 32833,
        "qgis-modeler-tools-mcp": 32834
    }
    
    # 3. 从运行的MCP服务获取工具详情
    print("从MCP服务获取工具详情...")
    mcp_runtime_tools = {}
    for service, port in mcp_services.items():
        tools = await get_tool_details_from_mcp(service, port)
        for tool in tools:
            mcp_runtime_tools[tool['name']] = {
                "service": service,
                "port": port,
                "description": tool['description'],
                "parameters": tool['inputSchema']
            }
    
    # 4. 合并信息：源代码的algorithm_id + 运行时的参数schema
    complete_tools = []
    
    for algorithm_id, source_info in source_mapping['mapping'].items():
        mcp_func_name = source_info['mcp_function_name']
        service_name = source_info['mcp_service']
        
        # 从service_port_mapping获取正确的端口
        port = service_port_mapping.get(service_name, 0)
        
        # 从运行时工具中获取参数信息
        runtime_info = mcp_runtime_tools.get(mcp_func_name, {})
        
        tool_data = {
            "Tool": source_info['description'],
            "Tool_id": algorithm_id,
            "mcp_function_name": mcp_func_name,
            "mcp_service": service_name,
            "mcp_port": port,
            "mcp_url": f"http://localhost:{port}/sse",
            "description": runtime_info.get('description', source_info['description']),
            "parameters": runtime_info.get('parameters', {}),
            "source_file": source_info['source_file'],
            "type": algorithm_id.split(':')[0]  # native, qgis, gdal
        }
        
        complete_tools.append(tool_data)
    
    # 5. 分类统计
    by_type = {}
    by_service = {}
    
    for tool in complete_tools:
        # 按类型统计
        tool_type = tool['type']
        by_type[tool_type] = by_type.get(tool_type, 0) + 1
        
        # 按服务统计
        service = tool['mcp_service']
        by_service[service] = by_service.get(service, 0) + 1
    
    # 6. 生成最终结果
    result = {
        "metadata": {
            "total_tools": len(complete_tools),
            "by_type": by_type,
            "by_service": by_service,
            "generated_at": "2026-01-31",
            "source": "MCP source code + runtime services"
        },
        "tools": complete_tools,
        "services": {
            service: {
                "port": port,
                "url": f"http://localhost:{port}/sse",
                "tool_count": by_service.get(service, 0)
            }
            for service, port in mcp_services.items()
        }
    }
    
    return result


async def main():
    print("=" * 70)
    print("创建完整的MCP工具映射（333个工具）")
    print("=" * 70)
    print()
    
    result = await build_complete_mapping()
    
    # 保存结果
    output_file = "/home/wzy/大论文实验补齐/tool_toolMapping/complete_mcp_tools.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print()
    print("=" * 70)
    print("完成！")
    print("=" * 70)
    print(f"\n✓ 总工具数: {result['metadata']['total_tools']}")
    print(f"\n按类型分类:")
    for tool_type, count in sorted(result['metadata']['by_type'].items()):
        print(f"  {tool_type}: {count} 个")
    
    print(f"\n✓ 已保存到: {output_file}")
    
    print(f"\n示例工具（前5个）:")
    for i, tool in enumerate(result['tools'][:5]):
        print(f"\n{i+1}. {tool['Tool']}")
        print(f"   Algorithm ID: {tool['Tool_id']}")
        print(f"   MCP Function: {tool['mcp_function_name']}")
        print(f"   Service: {tool['mcp_service']} (:{tool['mcp_port']})")
        print(f"   Type: {tool['type']}")


if __name__ == "__main__":
    asyncio.run(main())
