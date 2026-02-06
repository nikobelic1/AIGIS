#!/usr/bin/env python
"""
Direct tool call test - bypasses LLM to test MCP connection and tool execution
"""

import asyncio
import json
from agent import QGISAgent


async def test_direct_tool_call():
    """Test direct tool calling without LLM"""

    print("=" * 70)
    print("🧪 Direct Tool Call Test (No LLM)")
    print("=" * 70)

    # Create agent
    agent = QGISAgent(
        service_urls=["http://localhost:32821/sse"],  # buffer service
        verbose=True
    )

    try:
        # Connect
        print("\n📡 Connecting to service...")
        await agent.connect()

        # List tools
        print("\n📋 Available tools:")
        for tool_name in agent.list_tools():
            tool_info = agent.get_tool_info(tool_name)
            print(f"  - {tool_name}")
            print(f"    Schema: {json.dumps(tool_info.get('schema', {}), indent=6)}")

        # Test direct tool call
        print("\n" + "=" * 70)
        print("🔧 Testing direct buffer tool call")
        print("=" * 70)

        test_params = {
            "input_layer": "/home/zx23/project/github/qgisToolMCP/client_demo/data/gis_osm_railways_free_1.shp",
            "distance": 0.005,
            "output": "/home/zx23/project/github/qgisToolMCP/client_demo/data/test_direct_buffer.shp"
        }

        print(f"\nCalling buffer with parameters:")
        print(json.dumps(test_params, indent=2))

        result = await agent.execute_tool("buffer", test_params)

        print(f"\n📊 Result:")
        print(json.dumps(result, indent=2))

        if result["success"]:
            print("\n✅ Direct tool call succeeded!")
        else:
            print(f"\n❌ Direct tool call failed: {result['error']}")

    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        print("\n🔌 Disconnecting...")
        await agent.disconnect()
        print("✓ Done")


if __name__ == "__main__":
    asyncio.run(test_direct_tool_call())
