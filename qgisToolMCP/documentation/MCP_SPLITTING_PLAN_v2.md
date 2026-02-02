# QGIS MCP Service Splitting Plan v2.0 (≤ 50 Tools per MCP)

## Overview
Split approximately 369 QGIS tools into multiple independent MCP services, **with each service containing no more than 50 tools**, to avoid excessive LLM context length.

---

## Complete Splitting Plan (14 MCP Services Total)

### 📦 Vector Geometry Processing (5 Services)

#### 1. **qgis-vector-geometry-transform-mcp**
**Tool Count**: 25 tools
**Function**: Geometry transformation, conversion, correction

**Included Tools**:
- **Geometry Conversion** (8 tools):
  - convertgeometrytype - Convert geometry type
  - converttocurves - Convert to curves
  - multiparttosingleparts - Multi-part to single parts
  - promotetomulti - Promote to multi-part
  - linestopolygons - Lines to polygons
  - polygonstolines - Polygons to lines
  - boundary - Extract boundary
  - explodelines - Explode lines

- **Geometry Transformation** (6 tools):
  - affinetransform - Affine transform
  - rotatefeatures - Rotate features
  - translategeometry - Translate geometry
  - swapxy - Swap XY coordinates
  - projectpointcartesian - Project point (Cartesian)
  - antimeridiansplit - Antimeridian split

- **Geometry Simplification/Correction** (8 tools):
  - simplifygeometries - Simplify geometries
  - smoothgeometry - Smooth geometry
  - densifygeometries - Densify geometries
  - densifygeometriesgivenaninterval - Densify by interval
  - fixgeometries - Fix geometries
  - orthogonalize - Orthogonalize
  - segmentizebymaxangle - Segmentize by maximum angle
  - segmentizebymaxdistance - Segmentize by maximum distance

- **Other** (3 tools):
  - exportaddgeometrycolumns - Add geometry attributes
  - checkvalidity - Check validity
  - geometrybyexpression - Geometry by expression

---

#### 2. **qgis-vector-geometry-buffer-mcp**
**Tool Count**: 12 tools
**Function**: Buffer and offset operations

**Included Tools**:
- **Buffer** (6 tools):
  - buffer - Buffer
  - wedgebuffers - Wedge buffers
  - singlesidedbuffer - Single-sided buffer
  - taperedbuffer - Tapered buffer
  - bufferbym - Buffer by M value
  - multiringconstantbuffer - Multi-ring constant buffer

- **Offset & Line Operations** (6 tools):
  - offsetline - Offset line
  - extendlines - Extend lines
  - linesubstring - Line substring
  - reverselinedirection - Reverse line direction
  - splitlinesbylength - Split lines by length
  - mergelines - Merge lines

---

#### 3. **qgis-vector-geometry-hull-bounds-mcp**
**Tool Count**: 17 tools
**Function**: Boundaries, convex hulls, Voronoi and algorithmic geometry

**Included Tools**:
- **Convex/Concave Hulls** (3 tools):
  - convexhull - Convex hull
  - concavehull - Concave hull
  - knearestconcavehull - K-nearest concave hull

- **Bounding Boxes** (5 tools):
  - boundingboxes - Bounding boxes
  - minimumboundinggeometry - Minimum bounding geometry
  - minimumenclosingcircle - Minimum enclosing circle
  - orientedminimumboundingbox - Oriented minimum bounding box
  - extenttolayer - Extent to layer

- **Algorithmic Geometry** (4 tools):
  - voronoipolygons - Voronoi polygons
  - delaunaytriangulation - Delaunay triangulation
  - tessellate - Tessellate
  - subdivide - Subdivide

- **Shape Generation** (5 tools):
  - rectanglesovalsdiamonds - Rectangles/ovals/diamonds
  - transect - Transect
  - pointtolayer - Point to layer
  - poleofinaccessibility - Pole of inaccessibility
  - interpolatepoint - Interpolate point

---

#### 4. **qgis-vector-geometry-vertex-mcp**
**Tool Count**: 20 tools
**Function**: Vertex operations, M/Z value processing

**Included Tools**:
- **Vertex Operations** (7 tools):
  - extractvertices - Extract vertices
  - extractspecificvertices - Extract specific vertices
  - removeduplicatevertices - Remove duplicate vertices
  - snappointstogrid - Snap points to grid
  - snapgeometries - Snap geometries
  - filterverticesbym - Filter vertices by M value
  - filterverticesbyz - Filter vertices by Z value

- **M Value Operations** (3 tools):
  - setmvalue - Set M value
  - setmfromraster - Set M value from raster
  - extractmvalues - Extract M values

- **Z Value Operations** (4 tools):
  - setzvalue - Set Z value
  - setzfromraster - Set Z value from raster
  - extractzvalues - Extract Z values
  - dropmzvalues - Drop M/Z values

- **Point Operations** (6 tools):
  - centroids - Centroids
  - pointonsurface - Point on surface
  - pointsalonglines - Points along lines
  - pointsdisplacement - Points displacement
  - forcerhr - Force right-hand rule
  - removenullgeometries - Remove null geometries

---

#### 5. **qgis-vector-polygon-line-mcp**
**Tool Count**: 7 tools
**Function**: Specialized polygon and line operations

**Included Tools**:
- **Polygon Operations** (4 tools):
  - deleteholes - Delete holes
  - eliminateselectedpolygons - Eliminate selected polygons
  - keepnbiggestparts - Keep N biggest parts
  - polygonize - Polygonize

- **Aggregation Operations** (3 tools):
  - aggregate - Aggregate
  - collect - Collect
  - dissolve - Dissolve

---

### 📐 Vector Analysis & Data Processing (3 Services)

#### 6. **qgis-vector-analysis-overlay-mcp**
**Tool Count**: 24 tools
**Function**: Vector analysis and overlay operations

**Included Tools**:
- `vectoranalysis.rst.txt` (16 tools):
  - Buffer analysis, Distance matrix, Line intersections, Mean coordinates, Nearest neighbor, Sum line lengths, Count points in polygon, List unique values, Basic statistics, etc.

- `vectoroverlay.rst.txt` (8 tools):
  - clip - Clip
  - difference - Difference
  - intersection - Intersection
  - symmetricaldifference - Symmetrical difference
  - union - Union
  - split with lines - Split with lines
  - etc.

---

#### 7. **qgis-vector-general-creation-mcp**
**Tool Count**: 47 tools
**Function**: General vector operations and creation

**Included Tools**:
- `vectorgeneral.rst.txt` (30 tools):
  - Join attributes by location, Join by field value, Merge vector layers, Reproject layer, Save selected features, Extract by attribute/expression/location, Random selection, Select by location, etc.

- `vectorcreation.rst.txt` (17 tools):
  - Create grid, Create points layer, Generate points, Random points, Regular points, Points to path, Array features, etc.

---

#### 8. **qgis-vector-table-selection-mcp**
**Tool Count**: 27 tools
**Function**: Table operations, selection, vector tiles

**Included Tools**:
- `vectortable.rst.txt` (13 tools):
  - Add autoincremental field, Add field to attributes table, Advanced Python field calculator, Delete field, Drop field(s), Explode HStore field, Field calculator, Refactor fields, Rename field, Retain fields, Text to float, etc.

- `vectorselection.rst.txt` (12 tools):
  - Extract by attribute, Extract by expression, Extract by location, Random extract, Random selection, Select by attribute, Select by expression, Select by location, etc.

- `vectortiles.rst.txt` (2 tools):
  - Write vector tiles (MBTiles), Write vector tiles (XYZ)

---

### 🗺️ Raster Processing (2 Services)

#### 9. **qgis-raster-analysis-mcp**
**Tool Count**: 36 tools
**Function**: Raster analysis and terrain analysis

**Included Tools**:
- `rasteranalysis.rst.txt` (30 tools):
  - Raster calculator, Raster layer statistics, Raster layer unique values, Zonal statistics, Zonal histogram, Sample raster values, etc.

- `rasterterrainanalysis.rst.txt` (6 tools):
  - Aspect, Hillshade, Relief, Ruggedness, Slope, etc.

---

#### 10. **qgis-raster-tools-creation-mcp**
**Tool Count**: 13 tools
**Function**: Raster tools and creation

**Included Tools**:
- `rastercreation.rst.txt` (9 tools):
  - Create constant raster layer, Create random raster layer, Fill nodata, Generate XYZ tiles, etc.

- `rastertools.rst.txt` (4 tools):
  - Raster layer properties, Tile index, Build virtual raster, etc.

---

### 🔧 GDAL Tools (2 Services)

#### 11. **qgis-gdal-raster-mcp**
**Tool Count**: 40 tools
**Function**: GDAL raster processing

**Included Tools**:
- `gdal/rasteranalysis.rst.txt` (17 tools):
  - Aspect, Fill nodata, Grid (data metrics), Hillshade, Near black, Proximity, Roughness, Slope, TPI, TRI, etc.

- `gdal/rasterconversion.rst.txt` (6 tools):
  - PCT to RGB, Polygonize, Rasterize, RGB to PCT, Translate, etc.

- `gdal/rastermiscellaneous.rst.txt` (10 tools):
  - Build overviews, Build virtual raster, Gdal information, Merge, Retile, Tile index, etc.

- `gdal/rasterextraction.rst.txt` (4 tools):
  - Clip raster by extent, Clip raster by mask layer, Contour, Contour polygons

- `gdal/rasterprojections.rst.txt` (3 tools):
  - Assign projection, Extract projection, Warp (reproject)

---

#### 12. **qgis-gdal-vector-mcp**
**Tool Count**: 16 tools
**Function**: GDAL vector processing

**Included Tools**:
- `gdal/vectorgeoprocessing.rst.txt` (7 tools):
  - Buffer, Clip, Dissolve, Offset curve, One side buffer, Point along line, etc.

- `gdal/vectorconversion.rst.txt` (4 tools):
  - Convert format, Rasterize, Execute SQL, Import vector into PostGIS

- `gdal/vectormiscellaneous.rst.txt` (5 tools):
  - Build virtual vector, Execute SQL, Information, Merge vector layers, Reproject layer

---

### 🎨 Specialized Tools (4 Services)

#### 13. **qgis-cartography-plots-mcp**
**Tool Count**: 20 tools
**Function**: Cartography and plotting

**Included Tools**:
- `cartography.rst.txt` (12 tools):
  - Categorize using style, Combine style categories, Create grid, Import categories from layer, Merge style categories, Set style for vector layer, Topological coloring, Transfer categorized style, etc.

- `plots.rst.txt` (8 tools):
  - Bar plot, Box plot, Mean and standard deviation plot, Polar plot, Raster layer histogram, Vector layer histogram, Vector layer scatterplot, etc.

---

#### 14. **qgis-database-network-mcp**
**Tool Count**: 29 tools
**Function**: Database, network analysis, mesh, GPS, file tools

**Included Tools**:
- `database.rst.txt` (7 tools):
  - Execute SQL, Export to PostgreSQL, Export to Spatialite, Import geotagged photos, Import into PostGIS, Package layers, Shapefile encoding fixer

- `networkanalysis.rst.txt` (5 tools):
  - Service area (from layer), Service area (from point), Shortest path (layer to point), Shortest path (point to layer), Shortest path (point to point)

- `mesh.rst.txt` (9 tools):
  - Export contours, Export cross section dataset, Export mesh edges/faces/vertices, Export time series, Rasterize mesh dataset, TIN mesh creation, etc.

- `interpolation.rst.txt` (4 tools):
  - Heatmap, IDW interpolation, TIN interpolation

- `gps.rst.txt` (4 tools):
  - Convert GPX feature type, Download GPS data, Upload GPS data

- `layertools.rst.txt` (3 tools):
  - Extract layer extent, Create layer from extent, Create layer from point

- `filetools.rst.txt` (1 tool):
  - Create directory

- `modelertools.rst.txt` (some core tools, kept within total ≤30)

---

## Service Overview Table

| # | Service Name | Tool Count | Function Domain | Priority |
|---|-------------|-----------|----------------|----------|
| 1 | qgis-vector-geometry-transform-mcp | 25 | Geometry transform/conversion/correction | ⭐⭐⭐ High |
| 2 | qgis-vector-geometry-buffer-mcp | 12 | Buffer/offset operations | ⭐⭐⭐ High |
| 3 | qgis-vector-geometry-hull-bounds-mcp | 17 | Boundaries/hulls/algorithmic geometry | ⭐⭐ Medium |
| 4 | qgis-vector-geometry-vertex-mcp | 20 | Vertex/M/Z value operations | ⭐⭐ Medium |
| 5 | qgis-vector-polygon-line-mcp | 7 | Specialized polygon/line operations | ⭐⭐ Medium |
| 6 | qgis-vector-analysis-overlay-mcp | 24 | Vector analysis/overlay | ⭐⭐⭐ High |
| 7 | qgis-vector-general-creation-mcp | 47 | General operations/creation | ⭐⭐⭐ High |
| 8 | qgis-vector-table-selection-mcp | 27 | Table operations/selection | ⭐⭐⭐ High |
| 9 | qgis-raster-analysis-mcp | 36 | Raster analysis/terrain | ⭐⭐⭐ High |
| 10 | qgis-raster-tools-creation-mcp | 13 | Raster tools/creation | ⭐⭐ Medium |
| 11 | qgis-gdal-raster-mcp | 40 | GDAL raster processing | ⭐⭐⭐ High |
| 12 | qgis-gdal-vector-mcp | 16 | GDAL vector processing | ⭐⭐ Medium |
| 13 | qgis-cartography-plots-mcp | 20 | Cartography/plotting | ⭐ Low |
| 14 | qgis-database-network-mcp | 29 | Database/network/other | ⭐⭐ Medium |

**Total**: ~333 tools (modelertools partially counted)

---

## Implementation Strategy

### 🎯 Phase 1: Core Vector Processing (6 Services)
Prioritize most commonly used vector tools:
1. qgis-vector-geometry-transform-mcp
2. qgis-vector-geometry-buffer-mcp
3. qgis-vector-analysis-overlay-mcp
4. qgis-vector-general-creation-mcp
5. qgis-vector-table-selection-mcp
6. qgis-vector-geometry-hull-bounds-mcp

### 🎯 Phase 2: Raster & GDAL (3 Services)
1. qgis-raster-analysis-mcp
2. qgis-gdal-raster-mcp
3. qgis-gdal-vector-mcp

### 🎯 Phase 3: Specialized Tools (5 Services)
1. qgis-vector-geometry-vertex-mcp
2. qgis-vector-polygon-line-mcp
3. qgis-raster-tools-creation-mcp
4. qgis-cartography-plots-mcp
5. qgis-database-network-mcp

---

## Technical Implementation

### Project Structure
```
qgis-mcp-suite/
├── qgis-vector-geometry-transform-mcp/
│   ├── src/
│   │   └── qgis_mcp_server/
│   │       ├── server.py
│   │       ├── executor.py
│   │       └── tools/
│   │           ├── transform.py       # Transform operations
│   │           ├── conversion.py      # Conversion operations
│   │           ├── simplification.py  # Simplification operations
│   │           └── analysis.py        # Analysis operations
│   ├── docs/
│   │   └── processing_algs/
│   │       └── qgis/
│   │           └── vectorgeometry_subset.rst.txt  # Only relevant tools
│   ├── pyproject.toml
│   └── README.md
│
├── qgis-vector-geometry-buffer-mcp/
│   └── ...
│
└── ... (other 12 services)
```

### Shared Components (Optional)
```
qgis-mcp-shared/
├── executor.py          # Generic QGIS executor
├── qgis_runner.py       # QGIS runner script
└── utils.py             # Utility functions
```

---

## Context Optimization Results

### Comparison Analysis
- **Original plan (monolithic)**: 369 tools → Extra large context
- **v1 plan**: Maximum 167 tools/service → Still quite large
- **v2 plan (current)**: Maximum 47 tools/service → ✅ Meets requirements

### Expected Benefits
- ✅ Single MCP context reduced by **85-90%**
- ✅ LLM can more easily understand and use each service
- ✅ Users load on-demand, only starting needed services
- ✅ Better maintainability and extensibility

---

## User Usage Scenarios

### Scenario 1: Daily GIS Analysis (Start 3-4 Services)
```bash
# Vector analysis scenario
mcp run qgis-vector-analysis-overlay-mcp
mcp run qgis-vector-geometry-buffer-mcp
mcp run qgis-vector-table-selection-mcp
```

### Scenario 2: Remote Sensing Raster Processing (Start 2 Services)
```bash
mcp run qgis-raster-analysis-mcp
mcp run qgis-gdal-raster-mcp
```

### Scenario 3: Full-Featured Data Processing (Start On-Demand)
```bash
# Users can gradually add needed services based on specific tasks
mcp run qgis-vector-general-creation-mcp
mcp run qgis-gdal-vector-mcp
...
```

---

## Next Steps

- [ ] Review and confirm splitting plan
- [ ] Create project scaffold generation script
- [ ] Write documentation auto-splitting tool (distribute RST files by service)
- [ ] Implement auto-generation of tool wrappers (parse parameters from RST)
- [ ] Implement first complete service (e.g., qgis-vector-geometry-transform-mcp)
- [ ] Write service deployment and usage documentation

---

## Notes

- modelertools.rst.txt (13 tools) is mainly for graphical modeler, can be placed in qgis-database-network-mcp or as a separate service as needed
- Each service can be further optimized based on actual usage patterns and tool allocation adjusted
- Recommend implementing high-priority (⭐⭐⭐) services first, validate architecture, then expand
