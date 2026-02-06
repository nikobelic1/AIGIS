#!/usr/bin/env python3
"""
使用精确映射表调用QGIS MCP工具
演示如何通过algorithm_id找到并调用对应的MCP工具
"""

import json
import asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client


class QGISMCPCaller:
    """使用精确映射调用QGIS MCP工具"""
    
    def __init__(self, mapping_file="precise_qgis_mcp_mapping.json"):
        with open(mapping_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.mapping = data["mapping"]
        self.mcp_services = data["mcp_services"]
        self.metadata = data["metadata"]
        
        print(f"✓ 加载映射表: {self.metadata['matched']} 个工具")
        print(f"✓ 连接到 {self.metadata['mcp_services']} 个MCP服务")
    
    def get_mcp_info(self, algorithm_id: str):
        """根据algorithm_id获取MCP工具信息"""
        if algorithm_id in self.mapping:
            return self.mapping[algorithm_id]
        return None
    
    async def call_tool(self, algorithm_id: str, parameters: dict):
        """
        通过algorithm_id调用对应的MCP工具
        
        Args:
            algorithm_id: QGIS算法ID，如 "native:buffer"
            parameters: 工具参数字典
        
        Returns:
            工具执行结果
        """
        # 获取映射信息
        mcp_info = self.get_mcp_info(algorithm_id)
        if not mcp_info:
            raise ValueError(f"未找到算法 {algorithm_id} 的MCP映射")
        
        url = mcp_info["mcp_url"]
        tool_name = mcp_info["mcp_tool_name"]
        
        print(f"\n调用信息:")
        print(f"  Algorithm ID: {algorithm_id}")
        print(f"  工具名称: {mcp_info['tool_name']}")
        print(f"  MCP工具: {tool_name}")
        print(f"  MCP服务: {mcp_info['mcp_service']}")
        print(f"  服务地址: {url}")
        print(f"  参数: {parameters}")
        
        # 连接到MCP服务并调用工具
        try:
            async with sse_client(url) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    
                    # 调用工具
                    result = await session.call_tool(tool_name, parameters)
                    
                    print(f"\n✓ 调用成功!")
                    return result
                    
        except Exception as e:
            print(f"\n✗ 调用失败: {e}")
            raise
    
    def search_tools(self, keyword: str):
        """搜索包含关键词的工具"""
        results = []
        for alg_id, info in self.mapping.items():
            if (keyword.lower() in info["tool_name"].lower() or 
                keyword.lower() in alg_id.lower()):
                results.append({
                    "algorithm_id": alg_id,
                    "tool_name": info["tool_name"],
                    "mcp_tool": info["mcp_tool_name"],
                    "service": info["mcp_service"]
                })
        return results
    
    def list_services(self):
        """列出所有MCP服务及其工具数量"""
        services = {}
        for info in self.mapping.values():
            service = info["mcp_service"]
            if service not in services:
                services[service] = {
                    "port": info["mcp_port"],
                    "url": info["mcp_url"],
                    "tools": []
                }
            services[service]["tools"].append(info["mcp_tool_name"])
        
        print("\n可用MCP服务:")
        print("=" * 70)
        for service, data in services.items():
            print(f"\n{service} (端口 {data['port']})")
            print(f"  工具数量: {len(data['tools'])}")
            print(f"  URL: {data['url']}")
        
        return services


async def demo_call():
    """演示调用示例"""
    caller = QGISMCPCaller()
    
    print("\n" + "=" * 70)
    print("示例1: 搜索buffer相关工具")
    print("=" * 70)
    buffer_tools = caller.search_tools("buffer")
    for tool in buffer_tools[:5]:
        print(f"\n  {tool['tool_name']}")
        print(f"    Algorithm ID: {tool['algorithm_id']}")
        print(f"    MCP Tool: {tool['mcp_tool']}")
        print(f"    Service: {tool['service']}")
    
    print("\n" + "=" * 70)
    print("示例2: 列出所有服务")
    print("=" * 70)
    caller.list_services()
    
    print("\n" + "=" * 70)
    print("示例3: 获取特定工具的MCP信息")
    print("=" * 70)
    
    test_algorithms = [
        "native:buffer",
        "native:simplifygeometries", 
        "native:centroids"
    ]
    
    for alg_id in test_algorithms:
        info = caller.get_mcp_info(alg_id)
        if info:
            print(f"\n✓ {alg_id}")
            print(f"    工具名: {info['tool_name']}")
            print(f"    MCP: {info['mcp_tool_name']} @ {info['mcp_service']}:{info['mcp_port']}")
            print(f"    置信度: {info['match_confidence']}")
        else:
            print(f"\n✗ {alg_id}: 未找到映射")
    
    # 如果要实际调用工具，取消下面的注释
    # print("\n" + "=" * 70)
    # print("示例4: 实际调用buffer工具")
    # print("=" * 70)
    # try:
    #     result = await caller.call_tool(
    #         "native:buffer",
    #         {
    #             "INPUT": "/path/to/input.shp",
    #             "DISTANCE": 100,
    #             "OUTPUT": "/path/to/output.shp"
    #         }
    #     )
    #     print(f"\n结果: {result}")
    # except Exception as e:
    #     print(f"调用示例跳过（需要实际文件路径）")


def main():
    """主函数"""
    print("QGIS MCP 精确映射使用示例")
    print("=" * 70)
    asyncio.run(demo_call())
    
    print("\n" + "=" * 70)
    print("使用说明:")
    print("=" * 70)
    print("""
1. 通过algorithm_id查找MCP工具:
   caller = QGISMCPCaller()
   info = caller.get_mcp_info("native:buffer")
   
2. 调用MCP工具:
   result = await caller.call_tool("native:buffer", parameters)
   
3. 搜索工具:
   tools = caller.search_tools("buffer")
   
4. 集成到你的toolRAG系统:
   - toolRAG返回工具名 → 从corpus获取algorithm_id
   - 使用get_mcp_info()获取MCP信息
   - 使用call_tool()直接调用
    """)


if __name__ == "__main__":
    main()
