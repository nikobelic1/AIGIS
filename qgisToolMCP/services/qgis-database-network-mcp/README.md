# QGIS Database & Network

Database, network analysis, mesh, GPS, and file tools

## Overview

- **Tool Count**: 29
- **Priority**: ⭐⭐ Medium
- **Categories**: database, networkanalysis, mesh, interpolation, gps, layertools, filetools

## Installation

```bash
cd qgis-database-network-mcp
uv pip install -e .
```

## Usage

```bash
qgis-database-network-mcp
```

Or with Python:

```python
from qgis_database_network_mcp.server import main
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

Total: 29 tools

### Database (7 tools)
- `import_into_postgis` - Import into PostGIS database
- `import_into_spatialite` - Import into SpatiaLite database
- `export_to_postgis` - Export to PostGIS database
- `export_to_spatialite` - Export to SpatiaLite database
- `execute_sql_postgis` - Execute SQL on PostGIS
- `execute_sql_spatialite` - Execute SQL on SpatiaLite
- `package_layers` - Package layers

### Network Analysis (5 tools)
- `shortest_path_point_to_point` - Shortest path (point to point)
- `shortest_path_layer_to_point` - Shortest path (layer to point)
- `shortest_path_point_to_layer` - Shortest path (point to layer)
- `service_area_from_point` - Service area (from point)
- `service_area_from_layer` - Service area (from layer)

### Mesh (9 tools)
- `mesh_contours` - Export contours from mesh
- `export_mesh_vertices` - Export mesh vertices
- `export_mesh_edges` - Export mesh edges
- `export_mesh_faces` - Export mesh faces
- `export_mesh_on_grid` - Export mesh on grid
- `mesh_export_cross_section` - Export mesh cross section
- `mesh_export_timeseries` - Export mesh time series
- `mesh_rasterize` - Rasterize mesh dataset
- `tin_mesh_creation` - Create TIN mesh

### GPS (4 tools)
- `convert_gps_data` - Convert GPS data format
- `convert_gpx_feature_type` - Convert GPX feature type
- `download_gps_data` - Download data from GPS device
- `upload_gps_data` - Upload data to GPS device

### Layer Tools (3 tools)
- `export_layers_information` - Export layers information
- `export_to_spreadsheet` - Export to spreadsheet
- `polygon_from_layer_extent` - Create polygon from extent

### File Tools (1 tool)
- `file_downloader` - Download file from URL

## Development

### Project Structure

```
qgis-database-network-mcp/
├── src/
│   └── qgis_database_network_mcp/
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
