#!/usr/bin/env python3
"""
QGIS MCP Services Generator
生成14个独立的MCP服务目录结构
"""

import os
import shutil
from pathlib import Path
from typing import Dict, List

# 服务配置定义
SERVICES_CONFIG = [
    {
        "name": "qgis-vector-geometry-transform-mcp",
        "display_name": "QGIS Vector Geometry Transform",
        "description": "Geometric transformation, conversion, and correction tools",
        "tool_count": 25,
        "priority": "high",
        "categories": ["vectorgeometry"],
        "tools_subset": [
            "convertgeometrytype", "converttocurves", "multiparttosingleparts",
            "promotetomulti", "linestopolygons", "polygonstolines", "boundary",
            "explodelines", "affinetransform", "rotatefeatures", "translategeometry",
            "swapxy", "projectpointcartesian", "antimeridiansplit", "simplifygeometries",
            "smoothgeometry", "densifygeometries", "densifygeometriesgivenaninterval",
            "fixgeometries", "orthogonalize", "segmentizebymaxangle",
            "segmentizebymaxdistance", "exportaddgeometrycolumns", "checkvalidity",
            "geometrybyexpression"
        ]
    },
    {
        "name": "qgis-vector-geometry-buffer-mcp",
        "display_name": "QGIS Vector Geometry Buffer",
        "description": "Buffer and offset operations",
        "tool_count": 12,
        "priority": "high",
        "categories": ["vectorgeometry"],
        "tools_subset": [
            "buffer", "wedgebuffers", "singlesidedbuffer", "taperedbuffer",
            "bufferbym", "multiringconstantbuffer", "offsetline", "extendlines",
            "linesubstring", "reverselinedirection", "splitlinesbylength", "mergelines"
        ]
    },
    {
        "name": "qgis-vector-geometry-hull-bounds-mcp",
        "display_name": "QGIS Vector Geometry Hull & Bounds",
        "description": "Convex hull, boundary, and algorithmic geometry tools",
        "tool_count": 17,
        "priority": "medium",
        "categories": ["vectorgeometry"],
        "tools_subset": [
            "convexhull", "concavehull", "knearestconcavehull", "boundingboxes",
            "minimumboundinggeometry", "minimumenclosingcircle", "orientedminimumboundingbox",
            "extenttolayer", "voronoipolygons", "delaunaytriangulation", "tessellate",
            "subdivide", "rectanglesovalsdiamonds", "transect", "pointtolayer",
            "poleofinaccessibility", "interpolatepoint"
        ]
    },
    {
        "name": "qgis-vector-geometry-vertex-mcp",
        "display_name": "QGIS Vector Geometry Vertex",
        "description": "Vertex operations and M/Z value handling",
        "tool_count": 20,
        "priority": "medium",
        "categories": ["vectorgeometry"],
        "tools_subset": [
            "extractvertices", "extractspecificvertices", "removeduplicatevertices",
            "snappointstogrid", "snapgeometries", "filterverticesbym", "filterverticesbyz",
            "setmvalue", "setmfromraster", "extractmvalues", "setzvalue",
            "setzfromraster", "extractzvalues", "dropmzvalues", "centroids",
            "pointonsurface", "pointsalonglines", "pointsdisplacement", "forcerhr",
            "removenullgeometries"
        ]
    },
    {
        "name": "qgis-vector-polygon-line-mcp",
        "display_name": "QGIS Vector Polygon & Line",
        "description": "Polygon and line specialized operations",
        "tool_count": 7,
        "priority": "medium",
        "categories": ["vectorgeometry"],
        "tools_subset": [
            "deleteholes", "eliminateselectedpolygons", "keepnbiggestparts",
            "polygonize", "aggregate", "collect", "dissolve"
        ]
    },
    {
        "name": "qgis-vector-analysis-overlay-mcp",
        "display_name": "QGIS Vector Analysis & Overlay",
        "description": "Vector analysis and overlay operations",
        "tool_count": 24,
        "priority": "high",
        "categories": ["vectoranalysis", "vectoroverlay"]
    },
    {
        "name": "qgis-vector-general-creation-mcp",
        "display_name": "QGIS Vector General & Creation",
        "description": "General vector operations and creation tools",
        "tool_count": 47,
        "priority": "high",
        "categories": ["vectorgeneral", "vectorcreation"]
    },
    {
        "name": "qgis-vector-table-selection-mcp",
        "display_name": "QGIS Vector Table & Selection",
        "description": "Table operations and selection tools",
        "tool_count": 27,
        "priority": "high",
        "categories": ["vectortable", "vectorselection", "vectortiles"]
    },
    {
        "name": "qgis-raster-analysis-mcp",
        "display_name": "QGIS Raster Analysis",
        "description": "Raster analysis and terrain analysis tools",
        "tool_count": 36,
        "priority": "high",
        "categories": ["rasteranalysis", "rasterterrainanalysis"]
    },
    {
        "name": "qgis-raster-tools-creation-mcp",
        "display_name": "QGIS Raster Tools & Creation",
        "description": "Raster tools and creation utilities",
        "tool_count": 13,
        "priority": "medium",
        "categories": ["rastercreation", "rastertools"]
    },
    {
        "name": "qgis-gdal-raster-mcp",
        "display_name": "QGIS GDAL Raster",
        "description": "GDAL raster processing tools",
        "tool_count": 40,
        "priority": "high",
        "categories": [
            "gdal/rasteranalysis", "gdal/rasterconversion",
            "gdal/rastermiscellaneous", "gdal/rasterextraction",
            "gdal/rasterprojections"
        ]
    },
    {
        "name": "qgis-gdal-vector-mcp",
        "display_name": "QGIS GDAL Vector",
        "description": "GDAL vector processing tools",
        "tool_count": 16,
        "priority": "medium",
        "categories": [
            "gdal/vectorgeoprocessing", "gdal/vectorconversion",
            "gdal/vectormiscellaneous"
        ]
    },
    {
        "name": "qgis-cartography-plots-mcp",
        "display_name": "QGIS Cartography & Plots",
        "description": "Cartography and plotting tools",
        "tool_count": 20,
        "priority": "low",
        "categories": ["cartography", "plots"]
    },
    {
        "name": "qgis-database-network-mcp",
        "display_name": "QGIS Database & Network",
        "description": "Database, network analysis, mesh, GPS, and file tools",
        "tool_count": 29,
        "priority": "medium",
        "categories": [
            "database", "networkanalysis", "mesh", "interpolation",
            "gps", "layertools", "filetools"
        ]
    }
]


class ServiceGenerator:
    """生成MCP服务目录结构"""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.services_dir = base_dir / "services"
        self.shared_dir = base_dir / "shared"
        self.docs_dir = base_dir / "docs"

    def generate_all_services(self):
        """生成所有服务"""
        print(f"🚀 开始生成14个QGIS MCP服务...")
        print(f"📁 基础目录: {self.base_dir}")
        print(f"📁 服务目录: {self.services_dir}\n")

        # 创建主目录
        self.services_dir.mkdir(exist_ok=True)

        # 创建共享代码目录
        self._create_shared_code()

        # 生成每个服务
        for idx, config in enumerate(SERVICES_CONFIG, 1):
            print(f"[{idx}/14] 生成服务: {config['name']}")
            self._generate_service(config)

        # 生成根README
        self._generate_root_readme()

        # 生成启动脚本
        self._generate_launch_scripts()

        print(f"\n✅ 所有服务生成完成!")
        print(f"\n📋 下一步:")
        print(f"  1. 查看 services/ 目录下的各个服务")
        print(f"  2. 运行 python scripts/distribute_docs.py 分配文档")
        print(f"  3. 开始实现具体服务的工具函数")

    def _create_shared_code(self):
        """创建共享代码目录"""
        print(f"📦 创建共享代码目录...")
        self.shared_dir.mkdir(exist_ok=True)

        # 复制executor.py
        src_executor = self.base_dir / "src" / "qgis_mcp_server" / "executor.py"
        dst_executor = self.shared_dir / "executor.py"
        if src_executor.exists():
            shutil.copy2(src_executor, dst_executor)

        # 复制qgis_runner.py
        src_runner = self.base_dir / "src" / "qgis_runner.py"
        dst_runner = self.shared_dir / "qgis_runner.py"
        if src_runner.exists():
            shutil.copy2(src_runner, dst_runner)

        # 创建__init__.py
        (self.shared_dir / "__init__.py").write_text('"""Shared code for QGIS MCP services"""\n')

        # 创建README
        readme_content = """# Shared Code

This directory contains code shared across all QGIS MCP services:

- `executor.py` - QGIS algorithm executor (runs algorithms via subprocess)
- `qgis_runner.py` - Script that runs in QGIS Python environment
- Other utilities as needed

Each service imports from this shared directory to avoid code duplication.
"""
        (self.shared_dir / "README.md").write_text(readme_content)

    def _generate_service(self, config: Dict):
        """生成单个服务"""
        service_dir = self.services_dir / config["name"]
        service_dir.mkdir(exist_ok=True)

        # 创建目录结构
        src_dir = service_dir / "src" / config["name"].replace("-", "_")
        src_dir.mkdir(parents=True, exist_ok=True)

        tools_dir = src_dir / "tools"
        tools_dir.mkdir(exist_ok=True)

        # 生成文件
        self._generate_pyproject_toml(service_dir, config)
        self._generate_server_py(src_dir, config)
        self._generate_tools_init(tools_dir, config)
        self._generate_service_readme(service_dir, config)
        self._generate_env_example(service_dir)

        # 创建__init__.py
        (src_dir / "__init__.py").write_text(f'"""{config["display_name"]} MCP Server"""\n__version__ = "0.1.0"\n')
        (tools_dir / "__init__.py").write_text("")

    def _generate_pyproject_toml(self, service_dir: Path, config: Dict):
        """生成pyproject.toml"""
        package_name = config["name"]
        module_name = package_name.replace("-", "_")

        content = f"""[project]
name = "{package_name}"
version = "0.1.0"
description = "{config['description']}"
readme = "README.md"
authors = [
    {{ name = "zhaoxiang", email = "zhaoxiang2000@zju.edu.cn" }}
]
requires-python = ">=3.10,<3.12"
dependencies = [
    "fastmcp>=0.2.0",
    "pydantic>=2.0.0",
]

[project.scripts]
{package_name} = "{module_name}.server:main"

[tool.uv]
package = true

[build-system]
requires = ["uv_build>=0.9.22,<0.10.0"]
build-backend = "uv_build"
"""
        (service_dir / "pyproject.toml").write_text(content)

    def _generate_server_py(self, src_dir: Path, config: Dict):
        """生成server.py"""
        content = f'''"""
{config["display_name"]} MCP Server
{config["description"]}

Tool count: {config["tool_count"]}
Priority: {config["priority"]}
"""

import sys
from pathlib import Path
from fastmcp import FastMCP

# Add shared directory to path
shared_dir = Path(__file__).parent.parent.parent.parent.parent / "shared"
sys.path.insert(0, str(shared_dir))

from executor import QGISExecutor
from .tools import register_tools


# Initialize FastMCP server
mcp = FastMCP("{config["display_name"]}")

# Initialize QGIS executor
executor = QGISExecutor()


def main():
    """Main entry point"""

    # Register tools
    register_tools(mcp, executor)

    # Run the MCP server
    mcp.run()


if __name__ == "__main__":
    main()
'''
        (src_dir / "server.py").write_text(content)

    def _generate_tools_init(self, tools_dir: Path, config: Dict):
        """生成tools/__init__.py"""
        content = f'''"""
Tool registration for {config["display_name"]}

This module registers all {config["tool_count"]} tools with the MCP server.
Categories: {", ".join(config["categories"])}
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """
    Register all tools with the MCP server

    Args:
        mcp: FastMCP server instance
        executor: QGISExecutor instance
    """

    # TODO: Implement tool registration
    # Example structure:
    # from .buffer_tools import register_buffer_tools
    # from .offset_tools import register_offset_tools
    #
    # register_buffer_tools(mcp, executor)
    # register_offset_tools(mcp, executor)

    print(f"✓ Registered tools for {config['display_name']}")
    print(f"  Tool count: {config['tool_count']}")
    print(f"  Categories: {', '.join(config['categories'])}")
'''
        (tools_dir / "__init__.py").write_text(content)

    def _generate_service_readme(self, service_dir: Path, config: Dict):
        """生成服务README"""
        priority_emoji = {
            "high": "⭐⭐⭐",
            "medium": "⭐⭐",
            "low": "⭐"
        }

        content = f"""# {config["display_name"]}

{config["description"]}

## Overview

- **Tool Count**: {config["tool_count"]}
- **Priority**: {priority_emoji.get(config["priority"], "⭐")} {config["priority"].title()}
- **Categories**: {", ".join(config["categories"])}

## Installation

```bash
cd {config["name"]}
uv pip install -e .
```

## Usage

```bash
{config["name"]}
```

Or with Python:

```python
from {config["name"].replace("-", "_")}.server import main
main()
```

## Configuration

Set these environment variables:

- `QGIS_PYTHON_PATH`: Path to QGIS Python interpreter (default: `/usr/bin/python3`)
- `QGIS_PREFIX_PATH`: QGIS installation prefix (default: `/usr`)

Example `.env`:

```
QGIS_PYTHON_PATH=/usr/bin/python3
QGIS_PREFIX_PATH=/usr
```

## Available Tools

"""

        if "tools_subset" in config:
            content += f"Total: {len(config['tools_subset'])} tools\n\n"
            for tool in config["tools_subset"]:
                content += f"- `{tool}`\n"
        else:
            content += "See documentation for full list of tools in categories:\n"
            for cat in config["categories"]:
                content += f"- {cat}\n"

        content += """
## Development

### Project Structure

```
{name}/
├── src/
│   └── {module}/
│       ├── server.py       # Main entry point
│       └── tools/          # Tool implementations
│           └── __init__.py # Tool registration
├── pyproject.toml          # Project configuration
└── README.md               # This file
```

### Adding New Tools

1. Create a new file in `tools/` directory (e.g., `buffer_tools.py`)
2. Implement tool functions using the executor
3. Register tools in `tools/__init__.py`

Example tool implementation:

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

def register_buffer_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    @mcp.tool()
    async def buffer(
        input_layer: str,
        distance: float,
        output_path: str
    ) -> dict:
        \"\"\"Create buffer around features\"\"\"

        parameters = {{
            'INPUT': input_layer,
            'DISTANCE': distance,
            'OUTPUT': output_path
        }}

        result = executor.run_algorithm('native:buffer', parameters)
        return result
```

## License

MIT
""".format(name=config["name"], module=config["name"].replace("-", "_"))

        (service_dir / "README.md").write_text(content)

    def _generate_env_example(self, service_dir: Path):
        """生成.env.example"""
        content = """# QGIS Configuration
QGIS_PYTHON_PATH=/usr/bin/python3
QGIS_PREFIX_PATH=/usr

# Optional: Set to 1 for verbose logging
QGIS_DEBUG=0
"""
        (service_dir / ".env.example").write_text(content)

    def _generate_root_readme(self):
        """生成根README"""
        content = """# QGIS MCP Services

Multi-service architecture for QGIS processing tools via Model Context Protocol.

## Overview

This project provides 14 specialized MCP services, each focusing on a specific domain of QGIS functionality. Each service contains **≤50 tools** to keep LLM context manageable.

## Services

| # | Service | Tools | Priority | Description |
|---|---------|-------|----------|-------------|
"""

        for idx, config in enumerate(SERVICES_CONFIG, 1):
            priority_emoji = {"high": "⭐⭐⭐", "medium": "⭐⭐", "low": "⭐"}
            content += f"| {idx} | [{config['display_name']}](services/{config['name']}) | {config['tool_count']} | {priority_emoji.get(config['priority'], '⭐')} | {config['description']} |\n"

        content += """
## Quick Start

### 1. Install Dependencies

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install a service
cd services/qgis-vector-geometry-buffer-mcp
uv pip install -e .
```

### 2. Configure QGIS

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Edit `.env`:
```
QGIS_PYTHON_PATH=/usr/bin/python3  # Path to QGIS Python
QGIS_PREFIX_PATH=/usr              # QGIS installation path
```

### 3. Run a Service

```bash
qgis-vector-geometry-buffer-mcp
```

## Development Workflow

### Phase 1: Core Vector Services (High Priority)

Start with these 4 services:
1. `qgis-vector-geometry-transform-mcp`
2. `qgis-vector-geometry-buffer-mcp`
3. `qgis-vector-analysis-overlay-mcp`
4. `qgis-vector-general-creation-mcp`

### Phase 2: Raster & GDAL (High Priority)

5. `qgis-raster-analysis-mcp`
6. `qgis-gdal-raster-mcp`
7. `qgis-gdal-vector-mcp`

### Phase 3: Specialized Services

Remaining 7 services as needed.

## Project Structure

```
qgisToolMCP/
├── services/                    # 14 independent MCP services
│   ├── qgis-vector-geometry-buffer-mcp/
│   ├── qgis-vector-geometry-transform-mcp/
│   └── ...
├── shared/                      # Shared code across services
│   ├── executor.py             # QGIS executor
│   └── qgis_runner.py          # QGIS runner script
├── docs/                        # QGIS documentation
│   └── processing_algs/        # Algorithm documentation
└── scripts/                     # Utility scripts
    ├── generate_services.py    # Service generator
    └── distribute_docs.py      # Documentation distributor
```

## Architecture

Each service follows this pattern:

```
User (Claude)
    ↓ (MCP Protocol)
MCP Server (FastMCP)
    ↓ (subprocess)
QGIS Python Environment
    ↓
QGIS Processing Algorithm
```

## Scripts

- `scripts/generate_services.py` - Generate service scaffolding
- `scripts/distribute_docs.py` - Distribute documentation to services
- `scripts/launch_all.sh` - Launch multiple services

## Documentation

- [Splitting Plan v2](MCP_SPLITTING_PLAN_v2.md) - Detailed service breakdown
- Each service has its own README with tool list

## Contributing

1. Choose a service to implement
2. Read the service README
3. Implement tools in `tools/` directory
4. Test with QGIS
5. Update documentation

## License

MIT
"""

        (self.services_dir / "README.md").write_text(content)

    def _generate_launch_scripts(self):
        """生成启动脚本"""
        scripts_dir = self.base_dir / "scripts"
        scripts_dir.mkdir(exist_ok=True)

        # Bash启动脚本
        bash_content = """#!/bin/bash
# Launch multiple QGIS MCP services

echo "🚀 Launching QGIS MCP Services..."

# Phase 1: Core Vector Services
echo "Phase 1: Core Vector Services"
cd services/qgis-vector-geometry-buffer-mcp && qgis-vector-geometry-buffer-mcp &
cd services/qgis-vector-geometry-transform-mcp && qgis-vector-geometry-transform-mcp &
cd services/qgis-vector-analysis-overlay-mcp && qgis-vector-analysis-overlay-mcp &
cd services/qgis-vector-general-creation-mcp && qgis-vector-general-creation-mcp &

echo "✓ Launched 4 core vector services"
echo "Use 'pkill -f qgis-vector' to stop all services"
"""
        launch_script = scripts_dir / "launch_services.sh"
        launch_script.write_text(bash_content)
        launch_script.chmod(0o755)

        print(f"✓ 生成启动脚本: {launch_script}")


def main():
    """主函数"""
    # 获取项目根目录
    script_dir = Path(__file__).parent
    base_dir = script_dir.parent

    generator = ServiceGenerator(base_dir)
    generator.generate_all_services()


if __name__ == "__main__":
    main()
