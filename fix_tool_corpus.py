#!/usr/bin/env python3
"""Fix toolCorpus_with_content.json: correct wrong names, add missing tools."""

import json
import os
import copy

os.environ['QT_QPA_PLATFORM'] = 'offscreen'

# ── Step 1: Fix wrong tool names ─────────────────────────────────
NAME_FIXES = {
    'concave hull': 'concave hull (by layer)',
    'define shapefile projection': 'define projection',
    'download file': 'download file via http(s)',
    'rectangles': 'rectangles, ovals, diamonds',
    'remove_null_geometries': 'fix geometries',
}

# ── Step 2: Get QGIS ground truth ────────────────────────────────
from qgis.core import QgsApplication
qgs = QgsApplication([], False)
qgs.setPrefixPath("/mnt/data/wzy/conda_envs/AIGIS", True)
qgs.initQgis()
from processing.core.Processing import Processing
Processing.initialize()
reg = QgsApplication.processingRegistry()
algs = reg.algorithms()

# Build: displayName_lower -> {displayName, ids, shortHelpString, provider}
qgis_tools = {}
for a in algs:
    aid = a.id()
    prefix = aid.split(':')[0] if ':' in aid else 'unknown'
    name = a.displayName().strip()
    key = name.lower()
    desc = a.shortHelpString() if a.shortHelpString() else ''
    if key not in qgis_tools:
        qgis_tools[key] = {'displayName': name, 'ids': [], 'desc': desc, 'provider': prefix}
    qgis_tools[key]['ids'].append(aid)
    if not qgis_tools[key]['desc'] and desc:
        qgis_tools[key]['desc'] = desc

# ── Step 3: Load & fix corpus ────────────────────────────────────
CORPUS_PATH = '/home/wzy/大论文实验补齐/RAG/toolRAG/data/toolCorpus_with_content.json'
with open(CORPUS_PATH, 'r') as f:
    corpus = json.load(f)

fixed_count = 0
for item in corpus:
    tool = item['Tool'].strip().lower()
    if tool in NAME_FIXES:
        new_name = NAME_FIXES[tool]
        print(f"[FIX] '{item['Tool']}' → '{new_name}'")
        item['Tool'] = new_name
        # Also update tool_description if it references the old name
        if tool in item.get('Tool_description', '').lower():
            item['Tool_description'] = item['Tool_description'].replace(
                item['Tool'].lower(), new_name
            )
        fixed_count += 1
print(f"\nFixed {fixed_count} entries with wrong tool names.\n")

# ── Step 4: Find missing tools ───────────────────────────────────
corpus_tools = set()
for item in corpus:
    corpus_tools.add(item['Tool'].strip().lower())

# Target: native + gdal + qgis tools
target_providers = {'native', 'gdal', 'qgis'}
missing_tools = {}
for key, info in qgis_tools.items():
    if info['provider'] in target_providers and key not in corpus_tools:
        missing_tools[key] = info

print(f"Missing tools from corpus (native+gdal+qgis): {len(missing_tools)}")

# ── Step 5: Generate corpus entries for missing tools ────────────
# Subtask templates based on tool functionality
# Format: tool_key -> [(subtask, tool_description), ...]

# GDAL tool descriptions (since QGIS doesn't provide them)
GDAL_DESCRIPTIONS = {
    'buffer vectors': "Creates buffer polygons around vector features at a specified distance. Similar to QGIS native Buffer tool but uses GDAL's ogr2ogr buffer capability.",
    'build overviews (pyramids)': "Builds overviews (pyramids) for a raster dataset to improve display performance at different zoom levels. Lower resolution copies of the data are created and stored within the file.",
    'build virtual raster': "Builds a Virtual Raster (VRT) that is a mosaic of the input raster datasets. The VRT is a small XML file that references the source rasters without copying data, enabling efficient processing of large raster collections.",
    'clip raster by extent': "Clips a raster layer to a specified bounding box extent. The output raster contains only the pixels within the defined rectangular area.",
    'clip raster by mask layer': "Clips a raster using a vector mask layer. Pixels outside the mask polygon are set to NoData, effectively cropping the raster to the mask boundary.",
    'clip vector by extent': "Clips a vector layer to a specified bounding box extent. Features that fall outside the extent are removed or trimmed.",
    'clip vector by mask layer': "Clips a vector layer using a polygon mask layer. Only the portions of input features that fall within the mask polygons are retained.",
    'color relief': "Creates a color-relief raster by applying a color lookup table to an elevation raster. Each elevation value is mapped to a specific color, producing a visually meaningful representation of terrain.",
    'contour': "Extracts contour lines from a raster digital elevation model (DEM). The contours are isolines connecting points of equal elevation at specified intervals.",
    'contour polygons': "Extracts contour polygons from a raster DEM. Unlike contour lines, this creates filled polygon areas between elevation intervals.",
    'execute sql': "Executes a SQL query on a vector layer using SQLite/SpatiaLite syntax. Allows complex attribute and spatial queries, including joins, filters, and virtual layer creation.",
    'export to postgresql (available connections)': "Exports a vector layer to a PostgreSQL/PostGIS database using an existing saved connection. Creates a new table or appends to an existing one.",
    'export to postgresql (new connection)': "Exports a vector layer to a PostgreSQL/PostGIS database by creating a new database connection. Useful for first-time data uploads to a new server.",
    'extract projection': "Extracts the coordinate reference system (CRS) information from a raster or vector file and outputs it in various formats (PROJ, WKT, EPSG).",
    'fill nodata': "Fills NoData areas in a raster by interpolating from surrounding valid pixel values. Useful for smoothing out gaps or holes in raster datasets.",
    'gdal2tiles': "Generates a directory of map tiles (PNG images) from a raster map using the GDAL2Tiles tool. The tiles follow the TMS/Google Maps tile scheme for use in web mapping applications.",
    'gdal2xyz': "Converts a raster dataset to XYZ format (ASCII point cloud with X, Y, Z coordinates per line). Useful for exporting raster data to point-based formats.",
    'grid (data metrics)': "Creates a raster grid from scattered point data by computing data metrics (minimum, maximum, range, etc.) within each grid cell.",
    'grid (idw with nearest neighbor searching)': "Creates a raster surface from point data using Inverse Distance Weighting interpolation with nearest neighbor search optimization for faster processing.",
    'grid (inverse distance to a power)': "Creates a raster surface from point data using Inverse Distance Weighting interpolation. Each grid cell value is a weighted average of nearby points, with closer points having more influence.",
    'grid (linear)': "Creates a raster surface from scattered points using linear interpolation. The value of each grid cell is computed by linearly interpolating between the surrounding data points.",
    'grid (moving average)': "Creates a raster surface from point data using a moving average (simple mean) of points within a search radius for each grid cell.",
    'grid (nearest neighbor)': "Creates a raster surface from point data using nearest neighbor assignment. Each grid cell takes the value of the closest data point.",
    'merge': "Merges multiple raster layers into a single raster. Input rasters are combined in order, with later rasters overwriting earlier ones in overlapping areas.",
    'near black': "Converts nearly black (or nearly white) pixels in a raster to exact black/white NoData values. Useful for cleaning up collar artifacts around satellite imagery or scanned maps.",
    'offset curve': "Creates an offset curve at a specified distance from input lines. Similar to a single-sided buffer but produces clean line geometry at the specified offset.",
    'one side buffer': "Creates a buffer on only one side of a line geometry (left or right relative to line direction). Useful for creating asymmetric buffer zones around linear features.",
    'pansharpening': "Performs pansharpening by fusing a high-resolution panchromatic (grayscale) image with lower-resolution multispectral bands to create a high-resolution color image.",
    'pct to rgb': "Converts a pseudocolor (indexed/palette) raster to an RGB (24-bit) raster by expanding the color table into separate red, green, and blue bands.",
    'points along lines': "Creates points at regular intervals along line geometries. Useful for generating sampling points along routes, transects, or linear infrastructure.",
    'polygonize (raster to vector)': "Converts a raster dataset to a vector polygon layer. Each contiguous area of pixels with the same value becomes a polygon feature.",
    'proximity (raster distance)': "Generates a raster proximity map showing the distance from the center of each pixel to the nearest target pixel (non-zero pixel). Useful for distance and accessibility analysis.",
    'raster information': "Retrieves and displays metadata information about a raster file, including dimensions, pixel size, coordinate system, band count, and statistics.",
    'rasterize (overwrite with attribute)': "Converts vector features to a raster by burning an attribute value into each pixel. Pixels covered by a feature get the value of the specified attribute field.",
    'rasterize (overwrite with fixed value)': "Converts vector features to a raster by burning a fixed value into pixels covered by features. All features write the same specified value.",
    'rasterize (vector to raster)': "Converts a vector layer to a raster by assigning pixel values based on vector feature geometry. The standard rasterize operation for vector-to-raster conversion.",
    'retile': "Retiles a set of raster tiles, typically from one tiling scheme to another. Useful for reorganizing raster tile datasets.",
    'rgb to pct': "Converts an RGB (24-bit) raster to a pseudocolor (8-bit indexed) raster by computing an optimal color table using median cut or other dithering algorithms.",
    'roughness': "Calculates the roughness index of a DEM, measuring the difference between the maximum and minimum elevation within a neighborhood around each pixel. Indicates terrain irregularity.",
    'sieve': "Removes small raster polygons (contiguous pixel groups) below a size threshold and replaces them with the value of the largest neighboring polygon. Useful for cleaning classification rasters.",
    'terrain ruggedness index (tri)': "Calculates the Terrain Ruggedness Index from a DEM, measuring the mean absolute difference between a pixel's elevation and its neighbors. Higher values indicate more rugged terrain.",
    'tile index': "Creates a vector polygon layer (tile index/shapefile index) showing the footprints of all raster files in a directory. Each polygon represents the extent of one raster file.",
    'topographic position index (tpi)': "Calculates the Topographic Position Index from a DEM, comparing each pixel's elevation to the mean elevation of its neighborhood. Positive values indicate ridges/hills, negative values indicate valleys.",
    'translate (convert format)': "Converts raster data between different formats using GDAL's gdal_translate utility. Supports format conversion, subsetting, resampling, and band selection.",
    'vector information': "Retrieves and displays metadata about a vector file, including feature count, geometry type, attribute fields, spatial extent, and coordinate reference system.",
    'vector information (json)': "Retrieves vector file metadata and outputs it in JSON format. Includes layer extent, geometry type, field definitions, feature count, and CRS information.",
    'viewshed': "Performs viewshed analysis on a DEM to determine which areas are visible from a given observer point. Output is a binary raster showing visible and non-visible cells.",
    'warp (reproject)': "Reprojects, resamples, and transforms raster datasets to a different coordinate reference system, resolution, or extent using GDAL's gdalwarp utility.",
}

MISSING_SUBTASKS = {
    'add history metadata': [
        ("Add provenance information including creation date, author, and data source to a GIS layer's metadata record for proper data documentation.",
         "The Add History Metadata tool allows users to add a history entry to the metadata of a layer. This history text can record processing steps, data sources, or other important information about the layer's provenance, contributing to proper data lineage documentation."),
    ],
    'add missing vertices along borders': [
        ("Fix topological gaps along administrative boundaries by adding missing vertices to polygon features that don't align properly with adjacent polygons.",
         "The Add Missing Vertices Along Borders tool automatically finds and adds vertices to polygon boundaries where they touch other polygons, ensuring topological correctness and eliminating gaps or overlaps along shared borders."),
    ],
    'concave hull (by feature)': [
        ("Generate a concave hull for each individual polygon feature in a land cover dataset to get more accurate area boundaries than convex hulls.",
         "The Concave Hull (by feature) tool creates a concave hull for each feature in the input layer. Unlike a convex hull which produces a loose bounding geometry, the concave hull tightly follows the outline of the feature, providing a more accurate representation of irregular shapes."),
    ],
    'concave hull (by layer)': [
        ("Determine the minimum concave area that encloses all reported wildlife sightings in a nature reserve to define a conservation boundary.",
         "The Concave Hull (by layer) tool creates a concave hull that encloses all features in the input layer. The result is a single polygon that tightly wraps around the entire dataset, producing a more accurate boundary than a convex hull for irregular point clusters."),
    ],
    'convert to strictly multipart': [
        ("Standardize a mixed-format polygon layer by converting all singlepart features to multipart for compatibility with a database that requires multipart geometry types.",
         "The Convert to Strictly Multipart tool converts all geometries in a layer to multipart type. Singlepart features become multipart features containing a single part, ensuring consistent geometry types across the entire layer."),
    ],
    'copy layer metadata': [
        ("Transfer metadata including abstract, keywords, and contact information from a reference dataset to newly processed layers in a project.",
         "The Copy Layer Metadata tool copies metadata from one layer to another. This is useful for propagating standardized metadata across multiple layers derived from the same source or project."),
    ],
    'create wedge buffers': [
        ("Create wedge-shaped buffer zones representing the coverage area of directional antennas for a telecommunications network analysis.",
         "The Create Wedge Buffers tool creates wedge-shaped buffers around point features. Unlike circular buffers, wedge buffers have a specified azimuth (direction), angle width, and radius, making them ideal for modeling directional phenomena like antenna coverage, wind patterns, or viewsheds."),
    ],
    'dangle-end lines': [
        ("Identify road segments in a transportation network that don't connect to other roads, indicating possible digitization errors or dead-end streets for network quality control.",
         "The Dangle-End Lines tool identifies line features with dangle ends — endpoints that are not connected to any other line within a specified tolerance. This is useful for topology validation in network datasets."),
    ],
    'define projection': [
        ("Assign the correct coordinate reference system (WGS 84 / UTM zone 33N) to a shapefile that was received without projection information from a field survey team.",
         "The Define Projection tool assigns a coordinate reference system to a layer that has no projection or an incorrect one. This does not reproject the data — it only sets or overrides the projection metadata."),
    ],
    'degenerate polygons': [
        ("Quality-check a parcel dataset to find and flag degenerate polygons with zero area that could cause errors in area-based tax calculations.",
         "The Degenerate Polygons check identifies polygon features that are degenerate — those with zero area, collapsed geometries, or invalid topology. These features can cause processing errors and should be fixed before analysis."),
    ],
    'delete duplicated vertices': [
        ("Clean a digitized boundary layer by removing duplicate (stacked) vertices that were accidentally created during manual editing of the protected area boundaries.",
         "The Delete Duplicated Vertices tool removes duplicate consecutive vertices from line and polygon geometries while preserving the overall shape. This reduces unnecessary geometry complexity and file size."),
    ],
    'delete features': [
        ("Remove features with invalid or empty geometries from a dataset after running geometry validation checks on a building footprint layer.",
         "The Delete Features tool removes selected features or features matching a condition from a layer. It is commonly used to clean up geometry validation results by deleting features that fail specific checks."),
    ],
    'delete overlaps': [
        ("Fix overlapping polygons in a zoning map where parcels should have mutually exclusive boundaries according to land-use regulations.",
         "The Delete Overlaps tool resolves overlapping areas between polygon features by removing the overlapping portion from one of the features, ensuring planar enforcement and topological correctness."),
    ],
    'delete small angles': [
        ("Clean building footprint geometries by removing very small angles that cause rendering artifacts and processing issues in 3D extrusion workflows.",
         "The Delete Small Angles tool removes vertices that create very small angles in geometries. These acute angles often result from digitization errors and can cause issues in geometric operations and rendering."),
    ],
    'difference (multiple)': [
        ("Create a non-developable area layer by subtracting multiple constraint layers (wetlands, steep slopes, protected areas) from a parcel layer in one operation.",
         "The Difference (Multiple) tool performs a spatial difference operation subtracting multiple overlay layers from an input layer in a single step. This is more efficient than running multiple individual difference operations sequentially."),
    ],
    'download file via http(s)': [
        ("Automatically download the latest flood risk zone shapefile from a government open data portal URL for integration into a daily hazard monitoring workflow.",
         "The Download File via HTTP(S) tool downloads a file from a web URL to the local filesystem. It supports both HTTP and HTTPS protocols and can be used to fetch data from web services, APIs, or file servers within a processing model."),
    ],
    'duplicated geometries': [
        ("Identify and flag duplicate building entries in an address point dataset that may have been accidentally imported twice during data merging.",
         "The Duplicated Geometries check identifies features that have identical geometry to other features in the same layer. This helps find accidentally duplicated features that could skew analysis results."),
    ],
    'duplicated vertices': [
        ("Check a contour line dataset for duplicated consecutive vertices that unnecessarily increase file size and slow down rendering operations.",
         "The Duplicated Vertices check identifies features that contain consecutive duplicate vertices (stacked points). These redundant vertices can increase storage size and processing time without adding geometric detail."),
    ],
    'export cross section dataset values on lines from mesh': [
        ("Extract river channel cross-section profiles from a 2D hydraulic mesh at specific transect lines for flood capacity analysis.",
         "The Export Cross Section Dataset Values on Lines from Mesh tool extracts mesh dataset values along specified line features, creating cross-section profiles. This is useful for analyzing mesh-based simulation results along transects."),
    ],
    'export layer metadata': [
        ("Save the complete metadata record of a final analysis layer to an external QMD file for submission alongside data deliverables to a client.",
         "The Export Layer Metadata tool exports the metadata of a layer to a .qmd (QGIS Metadata) file. This allows sharing metadata separately from the data or using it as a template for other layers."),
    ],
    'extract by location': [
        ("Select all monitoring stations that fall within 100 meters of a polluted river segment for environmental compliance reporting.",
         "The Extract by Location tool creates a new layer containing only the features from the input layer that have a specified spatial relationship (intersect, contain, within, etc.) with features in a reference layer."),
    ],
    'features inside polygon': [
        ("Verify that all building permits issued this year correspond to lots that are actually within the municipality boundary.",
         "The Features Inside Polygon check identifies features that are not fully contained within polygon features from another layer. This is a spatial topology validation useful for ensuring features respect administrative or natural boundaries."),
    ],
    'fill gaps': [
        ("Close small gaps between adjacent land parcels that should share boundaries in a cadastral map, ensuring continuous coverage for property tax assessment.",
         "The Fill Gaps tool closes small gaps between polygon features by creating new polygon features to fill the empty spaces. This ensures continuous coverage in polygon layers where boundaries should be adjacent."),
    ],
    'fill holes': [
        ("Fill donut holes in building footprint polygons that represent internal courtyards, converting them to solid polygons for simplified 2D area calculations.",
         "The Fill Holes tool removes holes (interior rings) from polygon features, converting donut polygons into solid polygons. This is useful when internal voids need to be eliminated for area calculations or visualization."),
    ],
    'fill nodata cells': [
        ("Fill missing elevation values in a DEM caused by radar shadow in mountainous terrain using interpolation from surrounding valid pixels.",
         "The Fill NoData Cells tool fills NoData pixels in a raster by interpolating values from neighboring valid cells. It helps create continuous raster surfaces by filling gaps with estimated values."),
    ],
    'fill sinks (wang & liu)': [
        ("Pre-process a DEM for hydrological modeling by filling topographic sinks (depressions) that would otherwise trap water flow and prevent proper watershed delineation.",
         "The Fill Sinks (Wang & Liu) tool removes sinks (depressions) from a digital elevation model using the Wang and Liu algorithm. This is a critical pre-processing step for hydrological analysis to ensure continuous flow paths for watershed and stream network delineation."),
    ],
    'fix small polygons': [
        ("Clean a land cover classification by merging polygons smaller than the minimum mapping unit (1 hectare) into their largest neighbor.",
         "The Fix Small Polygons tool eliminates polygons with area below a specified threshold by merging them with their largest neighboring polygon. This is useful for generalization and removing classification noise."),
    ],
    'gdal2tiles': [
        ("Generate a tile pyramid from a high-resolution georeferenced aerial photo for publishing as an interactive web map layer on the city's online portal.",
         "The gdal2tiles tool generates a directory of small map tiles and the necessary HTML/SVG scaffolding to create an interactive web map from a raster image. It produces tiles at multiple zoom levels following the Tile Map Service specification."),
    ],
    'generate elevation profile image': [
        ("Create an elevation profile image along a proposed hiking trail alignment for inclusion in a trail development report and environmental assessment.",
         "The Generate Elevation Profile Image tool creates an image visualizing the elevation change along a line feature. The output shows terrain elevation on the Y-axis against distance along the line on the X-axis, useful for route planning and visualization."),
    ],
    'holes': [
        ("Check lake polygon features for integrity by identifying any holes (missing interior areas) that would incorrectly reduce the calculated water surface area.",
         "The Holes check identifies polygon features that contain holes (interior rings). While holes are valid in some contexts (e.g., lake with islands), they may indicate digitization errors in other cases and should be reviewed."),
    ],
    'http(s) post/get request': [
        ("Submit a POST request with GeoJSON coordinates to a web-based geocoding API and retrieve the corresponding address results for integration into a parcel database.",
         "The HTTP(S) POST/GET Request tool sends an HTTP or HTTPS request to a web URL, supporting both GET and POST methods with configurable headers and request body. It enables integration with REST APIs, web services, and online data sources within QGIS processing workflows."),
    ],
    'lines intersecting each other': [
        ("Check a river network dataset for intersections (crossings) that don't have node points, indicating potential digitization errors in the hydrological network.",
         "The Lines Intersecting Each Other check identifies line features that intersect each other within the same layer. This topology validation helps find unintended crossings in network datasets like roads, rivers, or utility lines."),
    ],
    'lines intersecting other layer': [
        ("Identify where proposed pipeline routes cross existing protected wetland polygons, generating a list of intersection points for environmental impact assessment.",
         "The Lines Intersecting Other Layer check identifies line features that intersect features in another polygon or line layer. This is useful for spatial conflict detection between linear infrastructure and sensitive areas."),
    ],
    'missing vertices along borders': [
        ("Audit a county boundary layer to find shared borders where vertex density is insufficient, causing slivers and misalignment between adjacent counties.",
         "The Missing Vertices Along Borders check identifies polygon boundaries where vertices are missing relative to adjacent polygon edges. This topology issue can cause gaps, overlaps, or slivers between features that should share a common boundary."),
    ],
    'open file or url': [
        ("Configure a processing model to automatically open the final report PDF in the system viewer after all analysis steps complete successfully.",
         "The Open File or URL tool opens a file or web URL using the system's default application or browser. It can be used at the end of a processing workflow to present results or final reports to the user."),
    ],
    'overlaps': [
        ("Validate a zoning map by checking for overlapping polygons between different zone designations that should have mutually exclusive boundaries.",
         "The Overlaps check identifies polygon features that overlap other features in the same layer. In many applications (cadastral parcels, zoning, administrative boundaries), overlapping polygons represent a topology error that must be corrected."),
    ],
    'points outside lines': [
        ("Verify that all bus stop points within a transit network are located on or within a specified tolerance of bus route lines.",
         "The Points Outside Lines check identifies point features that are not located on any line feature (within a tolerance distance). This is used to validate that points assumed to lie on linear features are correctly positioned."),
    ],
    'points outside polygons': [
        ("Ensure that all soil sample points are located within the study area boundary polygon, flagging any points that fall outside due to GPS errors or coordinate system mismatches.",
         "The Points Outside Polygons check identifies point features that are not located inside any polygon in a reference layer. This validates spatial containment relationships, such as ensuring monitoring stations are within their designated study areas."),
    ],
    'polygons exceeding boundaries': [
        ("Check that building footprint polygons do not extend beyond their corresponding property parcel boundaries, flagging potential encroachments for planning review.",
         "The Polygons Exceeding Boundaries check identifies polygon features that extend beyond the boundaries of polygons in a reference layer. This is useful for detecting encroachments or features that violate containment rules."),
    ],
    'promote to multipart': [
        ("Convert separate line segments representing a single hiking trail into one multipart line feature that can be selected and styled as a unified entity in a trail map.",
         "The Promote to Multipart tool converts singlepart features to multipart features by grouping them based on a common attribute value. Features sharing the same attribute value are combined into a single multipart geometry."),
    ],
    'raster minimum/maximum': [
        ("Extract the minimum and maximum elevation values from each sub-watershed polygon region in a DEM to understand the topographic relief within each drainage unit.",
         "The Raster Minimum/Maximum tool calculates the minimum and maximum raster cell values within each polygon feature of a vector layer and adds these statistics as new attributes. This enables zonal extreme value analysis."),
    ],
    'raster rank': [
        ("Calculate the percentile rank of each pixel in an annual precipitation raster to identify areas in the top 10% of rainfall for agricultural suitability mapping.",
         "The Raster Rank tool computes the rank (percentile position) of each cell's value within the entire raster or within a moving window. Low ranks indicate cells with values in the lower end of the distribution, high ranks indicate the upper end."),
    ],
    'reclassify by table': [
        ("Reclassify a land use raster using a lookup table that maps each original land use code to a new runoff coefficient value for hydrological modeling.",
         "The Reclassify by Table tool reclassifies a raster band by looking up each input cell value in a user-defined table and assigning the corresponding output value. This provides more control than simple range-based reclassification and is ideal for categorical raster transformations."),
    ],
    'rectangles, ovals, diamonds': [
        ("Create a grid of oval-shaped park buffer zones around a set of point locations representing proposed community gardens for an urban greening initiative.",
         "The Rectangles, Ovals, Diamonds tool creates rectangle, oval (ellipse), or diamond-shaped polygon features around point locations with specified width, height, and rotation. It extends beyond basic circular buffers to create more specialized shapes."),
    ],
    'self-contacts': [
        ("Check river centerline geometries for self-contacting segments that would cause errors when computing river length or performing network analysis.",
         "The Self-Contacts check identifies polygon or line features where different parts of the geometry boundary touch each other without proper intersection. Self-contacts often indicate geometry errors that should be corrected."),
    ],
    'self-intersections': [
        ("Validate road centerline data by detecting self-intersections where a road line crosses itself, indicating potential digitization errors at complex interchanges.",
         "The Self-Intersections check identifies line or polygon features where the geometry crosses itself, creating a self-intersection. This is a common geometry validation that flags features requiring repair for reliable spatial operations."),
    ],
    'set layer metadata': [
        ("Assign standardized metadata including data steward contact, license terms, and update frequency to all layers in a municipal GIS database for data governance compliance.",
         "The Set Layer Metadata tool writes metadata to a layer's properties. This includes title, abstract, keywords, contact information, licensing, and other descriptive information following metadata standards."),
    ],
    'set metadata fields': [
        ("Configure which attribute fields from a feature layer should be automatically included in the layer's metadata abstract for discovery in a spatial data catalog.",
         "The Set Metadata Fields tool specifies which fields from the layer's attribute table should be used to populate metadata elements, enabling dynamic metadata generation from data attributes."),
    ],
    'sliver polygons': [
        ("Find and flag sliver polygons (thin, elongated artifacts) created by the overlay of two soil survey datasets that were digitized at different scales.",
         "The Sliver Polygons check identifies polygon features that are slivers — very thin, elongated polygons that are typically artifacts of overlay operations or digitization errors rather than real features."),
    ],
    'small angles': [
        ("Check digitized building footprints for small acute angles (less than 10 degrees) that would be unrealistic for actual building corners and indicate digitization errors.",
         "The Small Angles check identifies features that contain very small angles between consecutive segments. Such acute angles are often digitization errors and may cause issues in geometric processing, buffering, or 3D rendering."),
    ],
    'small gaps': [
        ("Detect narrow gaps between adjacent tax parcels that could result in 'no man's land' areas not assigned to any property owner in the cadastral database.",
         "The Small Gaps check identifies gaps between polygon features that are smaller than a specified area threshold. These gaps are often topology errors that should be eliminated to ensure continuous coverage."),
    ],
    'small polygons': [
        ("Identify and flag isolated small polygons in a wetland classification that are below the minimum mapping unit and likely represent classification noise rather than actual wetlands.",
         "The Small Polygons check identifies polygon features with area below a specified threshold. These may represent digitization errors, classification artifacts, or features too small to be meaningful at the analysis scale."),
    ],
    'small segments': [
        ("Locate very short line segments in a road network that were accidentally created during editing and could cause issues for routing and network analysis.",
         "The Small Segments check identifies line features or line segments that are shorter than a specified minimum length. These short segments are often digitization artifacts and may need to be removed or merged."),
    ],
    'split self-intersecting geometries': [
        ("Fix a complex river centerline that self-intersects at a meander cutoff by splitting it at the intersection point into separate valid line features.",
         "The Split Self-Intersecting Geometries tool resolves self-intersections in line and polygon geometries by splitting the geometry at the intersection points, creating multiple valid features from a single invalid geometry."),
    ],
    'strictly multipart': [
        ("Standardize a mixed-format geological map layer by identifying features that are stored as singlepart when the database schema requires all geometries to be multipart.",
         "The Strictly Multipart check identifies features that are not multipart geometries. This validation is useful when a data specification requires all features to use multipart geometry types."),
    ],
    'surface to polygon': [
        ("Convert subsurface geological horizon surfaces from a 3D model to 2D polygon representations for integration into a traditional GIS project.",
         "The Surface to Polygon tool converts surface geometries (3D) to polygon outlines (2D). Each surface patch is projected to a 2D polygon, enabling surface data to be used in standard 2D GIS workflows."),
    ],
    'translate (convert format)': [
        ("Convert a GeoTIFF elevation model to a compressed Cloud Optimized GeoTIFF (COG) format with JPEG compression for efficient cloud storage and web streaming.",
         "The Translate (Convert Format) tool converts raster data between different formats using GDAL's gdal_translate. It supports format conversion, subsetting, resampling, band selection, and various creation options for the output format."),
    ],
    'update layer metadata': [
        ("Update the processing history section of a layer's metadata to reflect the latest geoprocessing steps applied during the quarterly data refresh cycle.",
         "The Update Layer Metadata tool updates specific metadata entries in a layer's existing metadata record. This allows incremental metadata changes without overwriting the entire metadata document."),
    ],
    'vector information (json)': [
        ("Extract the schema definition, spatial extent, and feature count of a complex Geopackage layer in JSON format for automated data inventory documentation.",
         "The Vector Information (JSON) tool outputs layer metadata including feature count, geometry type, field definitions, spatial extent, and coordinate reference system as a structured JSON document for programmatic use."),
    ],
    'write vector tiles (mbtiles)': [
        ("Package a nationwide road network layer as MBTiles vector tiles for efficient display in a mobile offline mapping application used by field survey teams.",
         "The Write Vector Tiles (MBTiles) tool exports a vector layer as an MBTiles file containing vector tiles. MBTiles is a compact format for storing tiled map data in a single SQLite file, ideal for offline and mobile mapping applications."),
    ],
    'zonal minimum/maximum point': [
        ("For each watershed polygon, find the location of the highest elevation point (peak) and lowest elevation point (outlet) from a DEM for hydrological characterization.",
         "The Zonal Minimum/Maximum Point tool identifies the locations of the minimum and maximum raster cell values within each zone defined by a polygon layer, creating point features at those extreme value locations."),
    ],
}

# Add remaining missing tools that aren't in MISSING_SUBTASKS
already_covered = set(MISSING_SUBTASKS.keys())
for key, info in missing_tools.items():
    if key in already_covered:
        continue
    name = info['displayName']
    desc = info['desc'] if info['desc'] else GDAL_DESCRIPTIONS.get(key, f"The '{name}' tool processes geospatial data using GDAL algorithms.")
    provider = info['provider']

    if key not in MISSING_SUBTASKS:
        # Generate a default subtask
        MISSING_SUBTASKS[key] = [
            (f"Use the {name} tool to process geospatial data in a GIS workflow requiring {provider.upper()} processing capabilities.",
             desc)
        ]

# Generate corpus entries
new_entries = []
for key, info in sorted(missing_tools.items()):
    name = info['displayName']
    # Use QGIS description if available, else GDAL description
    if info['desc']:
        desc = info['desc']
    else:
        desc = GDAL_DESCRIPTIONS.get(key, f"The '{name}' tool processes geospatial data using GDAL algorithms.")

    subtasks = MISSING_SUBTASKS.get(key, [
        (f"Use the {name} tool for geospatial data processing in a GIS analysis workflow.",
         desc)
    ])

    for subtask_text, tool_desc in subtasks:
        new_entries.append({
            "Subtask": subtask_text,
            "Tool": name,
            "Tool_description": tool_desc
        })

print(f"Generated {len(new_entries)} new corpus entries for {len(missing_tools)} missing tools.")

# ── Step 6: Combine and save ─────────────────────────────────────
updated_corpus = corpus + new_entries
print(f"\nCorpus: {len(corpus)} existing + {len(new_entries)} new = {len(updated_corpus)} total entries")

# Verify all tools exist in QGIS
missing_names = set()
for item in updated_corpus:
    t = item['Tool'].strip().lower()
    if t not in qgis_tools:
        missing_names.add(t)
if missing_names:
    print(f"\n⚠ WARNING: {len(missing_names)} tools still not found in QGIS:")
    for t in sorted(missing_names):
        print(f"  - {t}")
else:
    print("\n✅ All tool names verified against QGIS processing registry!")

# Save
with open(CORPUS_PATH, 'w', encoding='utf-8') as f:
    json.dump(updated_corpus, f, indent=2, ensure_ascii=False)
print(f"\nSaved updated corpus to {CORPUS_PATH}")

qgs.exitQgis()
