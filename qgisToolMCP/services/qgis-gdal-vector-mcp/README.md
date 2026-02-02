# QGIS GDAL Vector

GDAL vector processing tools

## Overview

- **Tool Count**: 16
- **Priority**: ⭐⭐ Medium
- **Categories**: gdal/vectorgeoprocessing, gdal/vectorconversion, gdal/vectormiscellaneous

## Installation

```bash
cd qgis-gdal-vector-mcp
uv pip install -e .
```

## Usage

```bash
qgis-gdal-vector-mcp
```

Or with Python:

```python
from qgis_gdal_vector_mcp.server import main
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

Total: 16 tools

### Vector Geoprocessing (7 tools)
- `gdal_buffer` - Create buffer around features
- `gdal_clip_vector_by_extent` - Clip by extent
- `gdal_clip_vector_by_mask_layer` - Clip by mask layer
- `gdal_dissolve` - Dissolve features
- `gdal_intersection` - Intersection
- `gdal_offset_curve` - Offset curves
- `gdal_onesidebuffer` - One-sided buffer

### Vector Conversion (4 tools)
- `gdal_convertformat` - Convert format
- `gdal_rasterize` - Rasterize (vector to raster)
- `gdal_rasterize_over` - Rasterize (overwrite with attribute)
- `gdal_rasterize_over_fixed_value` - Rasterize (overwrite with fixed value)

### Vector Miscellaneous (5 tools)
- `gdal_build_virtual_vector` - Build virtual vector (VRT)
- `gdal_execute_sql` - Execute SQL
- `gdal_ogrinfo` - Vector information
- `gdal_import_into_postgis_available_connections` - Import to PostGIS (existing connection)
- `gdal_import_into_postgis_new_connection` - Import to PostGIS (new connection)

## Development

### Project Structure

```
qgis-gdal-vector-mcp/
├── src/
│   └── qgis_gdal_vector_mcp/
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
