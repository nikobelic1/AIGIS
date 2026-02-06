# QGIS Vector Geometry Transform

Geometric transformation, conversion, and correction tools

## Overview

- **Tool Count**: 25
- **Priority**: ⭐⭐⭐ High
- **Categories**: vectorgeometry

## Installation

```bash
cd qgis-vector-geometry-transform-mcp
uv pip install -e .
```

## Usage

```bash
qgis-vector-geometry-transform-mcp
```

Or with Python:

```python
from qgis_vector_geometry_transform_mcp.server import main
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

Total: 25 tools

- `convertgeometrytype`
- `converttocurves`
- `multiparttosingleparts`
- `promotetomulti`
- `linestopolygons`
- `polygonstolines`
- `boundary`
- `explodelines`
- `affinetransform`
- `rotatefeatures`
- `translategeometry`
- `swapxy`
- `projectpointcartesian`
- `antimeridiansplit`
- `simplifygeometries`
- `smoothgeometry`
- `densifygeometries`
- `densifygeometriesgivenaninterval`
- `fixgeometries`
- `orthogonalize`
- `segmentizebymaxangle`
- `segmentizebymaxdistance`
- `exportaddgeometrycolumns`
- `checkvalidity`
- `geometrybyexpression`

## Development

### Project Structure

```
qgis-vector-geometry-transform-mcp/
├── src/
│   └── qgis_vector_geometry_transform_mcp/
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
        """Create buffer around features"""

        parameters = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'OUTPUT': output_path
        }

        result = executor.run_algorithm('native:buffer', parameters)
        return result
```

## License

MIT
