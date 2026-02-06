# QGIS Metadata Reader MCP - API Documentation

## Overview

This service provides three tools for extracting metadata from common geospatial and tabular data file formats.

## Tools

### 1. read_tiff_metadata

Extract comprehensive metadata from TIFF and GeoTIFF files.

**Parameters:**
- `file_path` (str, required): Path to the TIFF or GeoTIFF file

**Returns:**
- `file_path`: Path to the file
- `width`: Number of columns/pixels in width
- `height`: Number of rows/pixels in height
- `bands`: Number of bands in the raster
- `crs_wkt`: Coordinate Reference System in WKT format
- `crs_proj4`: Coordinate Reference System in PROJ4 format
- `geotransform`: 6-element array [origin_x, pixel_width, rotation_x, origin_y, rotation_y, pixel_height]
- `bounds`: Geographic bounds [min_x, min_y, max_x, max_y]
- `band_info`: Array of band information containing:
  - `band_number`: Band index (1-based)
  - `data_type`: Data type (e.g., 'Byte', 'Float32')
  - `nodata_value`: NoData value
  - `statistics`: Min, max, mean, std dev (if available)
  - `metadata`: Band-level metadata
- `file_metadata`: File-level metadata dictionary

**Example:**
```python
result = read_tiff_metadata("/path/to/raster.tif")
print(f"Dimensions: {result['width']} x {result['height']}")
print(f"Bands: {result['bands']}")
print(f"CRS: {result['crs_proj4']}")
```

---

### 2. read_csv_metadata

Extract structure and content information from CSV files.

**Parameters:**
- `file_path` (str, required): Path to the CSV file
- `delimiter` (str, optional): Field delimiter character (default: ',')
- `encoding` (str, optional): File encoding (default: 'utf-8')
- `sample_rows` (int, optional): Number of sample rows to include (default: 5)

**Returns:**
- `file_path`: Path to the file
- `row_count`: Total number of rows (excluding header)
- `column_count`: Total number of columns
- `columns`: Array of column information containing:
  - `name`: Column name
  - `dtype`: Data type
  - `non_null_count`: Number of non-null values
  - `null_count`: Number of null values
  - `unique_count`: Number of unique values
  - `statistics`: For numeric columns (min, max, mean, std, quartiles)
  - `most_common`: For non-numeric columns (top 5 most common values)
- `sample_data`: First N rows as array of dictionaries
- `file_size_bytes`: File size in bytes
- `encoding`: File encoding used
- `delimiter`: Delimiter used

**Example:**
```python
result = read_csv_metadata("/path/to/data.csv", delimiter=",", sample_rows=10)
print(f"Rows: {result['row_count']}, Columns: {result['column_count']}")
for col in result['columns']:
    print(f"  {col['name']}: {col['dtype']}")
```

---

### 3. read_shapefile_metadata

Extract metadata from ESRI Shapefiles.

**Parameters:**
- `file_path` (str, required): Path to the Shapefile (.shp file)

**Returns:**
- `file_path`: Path to the file
- `geometry_type`: Type of geometries (e.g., 'Point', 'LineString', 'Polygon')
- `crs`: Coordinate Reference System information containing:
  - `crs_string`: CRS as string
  - `wkt`: CRS in WKT format (if available)
  - `proj4`: CRS in PROJ4 format (if available)
  - `epsg`: EPSG code (if available)
- `bounds`: Geographic bounding box [min_x, min_y, max_x, max_y]
- `feature_count`: Number of features in the shapefile
- `fields`: Array of attribute fields containing:
  - `name`: Field name
  - `type`: Field type (e.g., 'str', 'int', 'float')
  - `type_string`: Detailed type information
- `file_sizes`: Dictionary of file sizes for each component (.shp, .shx, .dbf, etc.)
- `total_size_bytes`: Total size of all shapefile components

**Example:**
```python
result = read_shapefile_metadata("/path/to/vectors.shp")
print(f"Geometry: {result['geometry_type']}")
print(f"Features: {result['feature_count']}")
print(f"CRS EPSG: {result['crs'].get('epsg', 'Unknown')}")
print(f"Bounds: {result['bounds']}")
```

## Error Handling

All tools raise exceptions for common error cases:

- `FileNotFoundError`: When the specified file does not exist
- `RuntimeError`: When the file cannot be read or parsed
- `ValueError`: When invalid parameters are provided

## Dependencies

- **GDAL**: Required for TIFF/GeoTIFF metadata reading
- **pandas**: Required for CSV metadata extraction
- **fiona**: Required for Shapefile metadata reading
- **FastMCP**: MCP server framework

## Installation Notes

### Installing GDAL

GDAL can be challenging to install. Here are platform-specific instructions:

**Ubuntu/Debian:**
```bash
sudo apt-get install gdal-bin libgdal-dev
pip install gdal==$(gdal-config --version)
```

**macOS (with Homebrew):**
```bash
brew install gdal
pip install gdal==$(gdal-config --version)
```

**Windows:**
```bash
# Use conda for easier installation
conda install -c conda-forge gdal
```

**Or use pre-built wheels:**
```bash
pip install GDAL-3.6.4-cp311-cp311-win_amd64.whl
```

## Usage Examples

### Batch Processing

```python
import os
from pathlib import Path

# Process all TIFFs in a directory
tiff_dir = Path("/data/rasters")
for tiff_file in tiff_dir.glob("*.tif"):
    metadata = read_tiff_metadata(str(tiff_file))
    print(f"{tiff_file.name}: {metadata['width']}x{metadata['height']}, {metadata['bands']} bands")
```

### Data Validation

```python
# Check CSV structure before processing
csv_meta = read_csv_metadata("/data/input.csv")
required_columns = ['latitude', 'longitude', 'value']
present_columns = [col['name'] for col in csv_meta['columns']]

if all(col in present_columns for col in required_columns):
    print("All required columns present!")
else:
    print("Missing columns:", set(required_columns) - set(present_columns))
```

### Spatial Data Inventory

```python
# Create inventory of shapefiles
shp_files = Path("/data/vectors").glob("*.shp")
inventory = []

for shp_file in shp_files:
    meta = read_shapefile_metadata(str(shp_file))
    inventory.append({
        'name': shp_file.name,
        'type': meta['geometry_type'],
        'features': meta['feature_count'],
        'epsg': meta['crs'].get('epsg', 'Unknown')
    })

# Print inventory
for item in inventory:
    print(f"{item['name']}: {item['type']}, {item['features']} features, EPSG:{item['epsg']}")
```
