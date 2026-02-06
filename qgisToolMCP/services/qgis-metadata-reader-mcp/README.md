# QGIS Metadata Reader MCP

File metadata reader service for TIFF, CSV, and SHP files. This service provides tools for extracting metadata from geospatial and tabular data files.

## Features

- **TIFF Metadata Reader**: Extract metadata from GeoTIFF and TIFF files including:
  - Dimensions (width, height, bands)
  - Coordinate Reference System (CRS)
  - Geotransform information
  - Data type and NoData values
  - Band statistics

- **CSV Metadata Reader**: Extract metadata from CSV files including:
  - Column names and data types
  - Row and column counts
  - Basic statistics for numeric columns
  - Sample data preview

- **Shapefile Metadata Reader**: Extract metadata from Shapefile (.shp) including:
  - Geometry type
  - Coordinate Reference System (CRS)
  - Bounding box
  - Feature count
  - Field schema (attribute names and types)

## Installation

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Linux/Mac
# or
.venv\Scripts\activate     # On Windows

# Install package
cd services/qgis-metadata-reader-mcp
pip install -e .
```

## Usage

### Start the Server

```bash
cd src
python -m qgis_metadata_reader_mcp.server --port 32835 --host 127.0.0.1
```

### Available Tools

1. `read_tiff_metadata`: Extract metadata from TIFF/GeoTIFF files
2. `read_csv_metadata`: Extract metadata from CSV files
3. `read_shapefile_metadata`: Extract metadata from Shapefiles

## Integration with Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "qgis-metadata-reader": {
      "command": "python",
      "args": ["-m", "qgis_metadata_reader_mcp.server", "--port", "32835"],
      "cwd": "/path/to/qgisToolMCP/services/qgis-metadata-reader-mcp/src"
    }
  }
}
```

## Dependencies

- GDAL: For TIFF/GeoTIFF metadata reading
- pandas: For CSV metadata extraction
- fiona/shapely: For Shapefile metadata reading
- FastMCP: MCP server framework

## License

MIT
