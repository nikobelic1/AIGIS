#!/usr/bin/env python
"""
Test script for QGISAgent - Intelligent Tool Selection Demo (HTTP SSE Mode)
Tests the agent's ability to understand natural language and automatically select/call the right tools

Requirements:
    1. Start MCP services first: bash services/start.sh
    2. Set OPENAI_API_KEY environment variable
    3. Run this test: python client_demo/test_agent.py
"""

import asyncio
import os
from agent import QGISAgent
from dotenv import load_dotenv


async def test_intelligent_tool_calling():
    """Test agent's intelligent tool selection and execution"""
    load_dotenv()

    # Check if API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        return

    print("🧪 Testing Intelligent Tool Calling with QGISAgent (HTTP SSE Mode)...")
    print("=" * 70)

    # Input parameters
    input_shapefile = "/home/zx23/project/github/qgisToolMCP/client_demo/data/gis_osm_railways_free_1.shp" # path to an existing shapefile for testing
    output_dir = "/home/zx23/project/github/qgisToolMCP/client_demo/data/" # path to output directory for results

    print(f"\n📋 Test Setup:")
    print(f"  Input: {input_shapefile}")
    print(f"  Output Directory: {output_dir}")
    print(f"  Agent will intelligently select and use appropriate tools")

    # Create agent with selected services via HTTP SSE
    # Note: Services must be already running (started with services/start.sh)
    agent = QGISAgent(
        service_urls=[
            # Vector Geometry Services
            "http://localhost:32821/sse",  # qgis-vector-geometry-buffer-mcp
            "http://localhost:32822/sse",  # qgis-vector-geometry-hull-bounds-mcp
            "http://localhost:32826/sse",  # qgis-vector-geometry-transform-mcp
            "http://localhost:32823/sse",  # qgis-vector-geometry-vertex-mcp

            # Uncomment to add more services:
            # "http://localhost:32824/sse",  # qgis-vector-analysis-overlay-mcp
            # "http://localhost:32825/sse",  # qgis-vector-general-creation-mcp
            # "http://localhost:32827/sse",  # qgis-vector-polygon-line-mcp
            # "http://localhost:32828/sse",  # qgis-vector-table-selection-mcp
            # "http://localhost:32829/sse",  # qgis-raster-analysis-mcp
            # "http://localhost:32830/sse",  # qgis-raster-tools-creation-mcp
            # "http://localhost:32831/sse",  # qgis-gdal-raster-mcp
            # "http://localhost:32832/sse",  # qgis-gdal-vector-mcp
            # "http://localhost:32833/sse",  # qgis-cartography-plots-mcp
            # "http://localhost:32834/sse",  # qgis-database-network-mcp
        ],
        model=os.getenv("OPENAI_MODEL", "deepseek-v3.2"),
        verbose=True
    )

    try:
        # Connect to services
        print("\n📡 Connecting to services...")
        await agent.connect()

        # Show what tools are available
        print("\n📦 Connected Services:")
        services_tools = agent.list_tools_by_service()
        for service_name, tools in services_tools.items():
            print(f"  - {service_name}: {len(tools)} tools")

        print(f"\n✓ Total: {len(agent.list_tools())} tools available")
        print("  The agent will intelligently choose from these tools")

        # Test 1: Simple buffer task - should choose buffer tool
        print("\n" + "=" * 70)
        print("🎯 Test 1: Simple Buffer Task")
        print("=" * 70)

        task1 = f"""
        I need to create a safety zone around the features in {input_shapefile}.
        The zone should extend 0.005 degrees from each feature.
        Save the result to {output_dir}safety_zone.shp
        """

        print(f"\n💭 Task: {task1.strip()}")
        print("\n🤖 Agent is thinking and selecting tools...")
        print("-" * 70)

        async for update in agent.process_task(task1):
            print(update, end='', flush=True)

        # Verify output
        output_file1 = f"{output_dir}safety_zone.shp"
        if os.path.exists(output_file1):
            print(f"\n\n✅ Test 1 Passed: Output file created ({os.path.getsize(output_file1):,} bytes)")
        else:
            print(f"\n\n⚠️ Test 1: Output file not found")

    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        # Disconnect
        print("\n" + "=" * 70)
        print("🔌 Disconnecting...")
        await agent.disconnect()
        print("✓ Disconnected")
        print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_intelligent_tool_calling())
