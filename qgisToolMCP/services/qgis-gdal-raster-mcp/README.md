# QGIS GDAL Raster

GDAL raster processing tools

## Overview

- **Tool Count**: 40
- **Priority**: ⭐⭐⭐ High
- **Categories**: gdal/rasteranalysis, gdal/rasterconversion, gdal/rastermiscellaneous, gdal/rasterextraction, gdal/rasterprojections

## Installation

```bash
cd qgis-gdal-raster-mcp
uv pip install -e .
```

## Usage

```bash
qgis-gdal-raster-mcp
```

Or with Python:

```python
from qgis_gdal_raster_mcp.server import main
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

Total: 40 tools

### Raster Analysis (17 tools)
- `gdal_aspect` - Calculate aspect from DEM
- `gdal_color_relief` - Generate color relief
- `gdal_fillnodata` - Fill NoData values
- `gdal_grid_average` - Grid (Moving Average)
- `gdal_grid_data_metrics` - Grid (Data Metrics)
- `gdal_grid_inverse_distance` - Grid (Inverse Distance to a Power)
- `gdal_grid_linear` - Grid (Linear)
- `gdal_grid_nearest_neighbor` - Grid (Nearest Neighbor)
- `gdal_hillshade` - Generate hillshade
- `gdal_proximity` - Proximity (Raster Distance)
- `gdal_roughness` - Calculate roughness
- `gdal_sieve` - Sieve filter
- `gdal_slope` - Calculate slope
- `gdal_terrain_ruggedness_index` - TRI (Terrain Ruggedness Index)
- `gdal_topographic_position_index` - TPI (Topographic Position Index)
- `gdal_contour` - Generate contours
- `gdal_contour_polygon` - Generate contour polygons

### Raster Conversion (6 tools)
- `gdal_translate` - Translate (convert format)
- `gdal_polygonize` - Polygonize (Raster to Vector)
- `gdal_rasterize` - Rasterize (Vector to Raster)
- `gdal_rasterize_over` - Rasterize (overwrite with attribute)
- `gdal_rasterize_over_fixed_value` - Rasterize (overwrite with fixed value)
- `gdal_gdal2xyz` - Export to XYZ tiles

### Raster Extraction (4 tools)
- `gdal_cliprasterbyextent` - Clip raster by extent
- `gdal_cliprasterbymasklayer` - Clip raster by mask layer
- `gdal_contour` - Extract contours
- `gdal_contour_polygon` - Extract contour polygons

### Raster Miscellaneous (10 tools)
- `gdal_build_overviews` - Build pyramid overviews
- `gdal_build_vrt` - Build virtual raster (VRT)
- `gdal_merge` - Merge rasters
- `gdal_raster_calculator` - Raster calculator
- `gdal_gdalinfo` - Raster information
- `gdal_retile` - Retile raster
- `gdal_tile_index` - Build tile index
- `gdal_gdal2tiles` - Generate XYZ tiles
- `gdal_pansharp` - Pansharpening
- `gdal_viewshed` - Calculate viewshed

### Raster Projection (3 tools)
- `gdal_assignprojection` - Assign projection
- `gdal_extractprojection` - Extract projection
- `gdal_warpreproject` - Warp (reproject)

## Development

### Project Structure

```
qgis-gdal-raster-mcp/
├── src/
│   └── qgis_gdal_raster_mcp/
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
