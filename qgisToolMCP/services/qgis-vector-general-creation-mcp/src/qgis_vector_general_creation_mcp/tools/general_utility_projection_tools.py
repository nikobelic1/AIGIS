"""
Projection, Index, and Utility Tools for QGIS Vector General MCP
Implements 12 projection, index, encoding, and other utility tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_utility_projection_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register projection, index, and utility tools"""

    @mcp.tool()
    def assign_projection(
        input_layer: str,
        crs: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Assign projection to layer (without reprojecting)

        Args:
            input_layer: Path to input vector layer
            crs: CRS to assign (e.g., "EPSG:4326")
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:assignprojection
        """
        params = {
            'INPUT': input_layer,
            'CRS': crs,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:assignprojection', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:assignprojection"
        }

    @mcp.tool()
    def define_current_projection(
        input_layer: str,
        crs: str
    ) -> Dict[str, Any]:
        """
        Define current projection for layer

        Args:
            input_layer: Path to input vector layer
            crs: CRS to define (e.g., "EPSG:4326")

        Returns:
            Dictionary with status

        Algorithm ID: qgis:definecurrentprojection
        """
        params = {
            'INPUT': input_layer,
            'CRS': crs
        }

        result = executor.run_algorithm('qgis:definecurrentprojection', params)
        return {
            "status": "success",
            "algorithm": "qgis:definecurrentprojection"
        }

    @mcp.tool()
    def find_projection(
        input_layer: str,
        target_crs: str
    ) -> Dict[str, Any]:
        """
        Find matching CRS for layer

        Args:
            input_layer: Path to input vector layer
            target_crs: Target CRS to test (e.g., "EPSG:4326")

        Returns:
            Dictionary with CRS code if found

        Algorithm ID: qgis:findprojection
        """
        params = {
            'INPUT': input_layer,
            'TARGET_CRS': target_crs
        }

        result = executor.run_algorithm('qgis:findprojection', params)
        return {
            "crs": result.get('CRS'),
            "status": "success",
            "algorithm": "qgis:findprojection"
        }

    @mcp.tool()
    def create_spatial_index(
        input_layer: str
    ) -> Dict[str, Any]:
        """
        Create spatial index for layer to speed up spatial queries

        Args:
            input_layer: Path to input vector layer

        Returns:
            Dictionary with status

        Algorithm ID: native:createspatialindex
        """
        params = {
            'INPUT': input_layer
        }

        result = executor.run_algorithm('native:createspatialindex', params)
        return {
            "status": "success",
            "algorithm": "native:createspatialindex"
        }

    @mcp.tool()
    def create_attribute_index(
        input_layer: str,
        field: str
    ) -> Dict[str, Any]:
        """
        Create attribute index on field to speed up queries

        Args:
            input_layer: Path to input vector layer
            field: Field name to create index on

        Returns:
            Dictionary with status

        Algorithm ID: native:createattributeindex
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field
        }

        result = executor.run_algorithm('native:createattributeindex', params)
        return {
            "status": "success",
            "algorithm": "native:createattributeindex"
        }

    @mcp.tool()
    def set_layer_encoding(
        input_layer: str,
        encoding: str
    ) -> Dict[str, Any]:
        """
        Set character encoding for layer

        Args:
            input_layer: Path to input vector layer
            encoding: Encoding name (e.g., "UTF-8", "GBK", "ISO-8859-1")

        Returns:
            Dictionary with status

        Algorithm ID: native:setlayerencoding
        """
        params = {
            'INPUT': input_layer,
            'ENCODING': encoding
        }

        result = executor.run_algorithm('native:setlayerencoding', params)
        return {
            "status": "success",
            "algorithm": "native:setlayerencoding"
        }

    @mcp.tool()
    def shapefile_encoding_info(
        input_layer: str
    ) -> Dict[str, Any]:
        """
        Get encoding information for shapefile

        Args:
            input_layer: Path to input shapefile

        Returns:
            Dictionary with encoding information

        Algorithm ID: native:shpencodinginfo
        """
        params = {
            'INPUT': input_layer
        }

        result = executor.run_algorithm('native:shpencodinginfo', params)
        return {
            "encoding": result.get('ENCODING'),
            "cpg_encoding": result.get('CPG_ENCODING'),
            "ldid_encoding": result.get('LDID_ENCODING'),
            "status": "success",
            "algorithm": "native:shpencodinginfo"
        }

    @mcp.tool()
    def repair_shapefile(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Repair shapefile (recreate SHX index file)

        Args:
            input_layer: Path to input shapefile
            output: Path for output repaired shapefile

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:repairshapefile
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:repairshapefile', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:repairshapefile"
        }

    @mcp.tool()
    def batch_nominatim_geocoder(
        input_layer: str,
        address_field: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Geocode addresses using Nominatim service

        Args:
            input_layer: Path to input table/layer with addresses
            address_field: Field containing address strings
            output: Path for output point layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:batchnominatimgeocoder
        """
        params = {
            'INPUT': input_layer,
            'FIELD': address_field,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:batchnominatimgeocoder', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:batchnominatimgeocoder"
        }

    @mcp.tool()
    def layer_to_bookmarks(
        input_layer: str,
        output: str,
        destination: int = 0,
        name_field: str = None,
        group_field: str = None
    ) -> Dict[str, Any]:
        """
        Convert layer features to spatial bookmarks

        Args:
            input_layer: Path to input vector layer
            output: Path for output bookmarks XML file
            destination: Bookmark destination - 0:Project bookmarks, 1:User bookmarks (default: 0)
            name_field: Field for bookmark names (optional)
            group_field: Field for bookmark groups (optional)

        Returns:
            Dictionary with output path, count, and status

        Algorithm ID: native:layertobookmarks
        """
        params = {
            'INPUT': input_layer,
            'DESTINATION': destination,
            'OUTPUT': output
        }

        if name_field is not None:
            params['NAME_EXPRESSION'] = name_field
        if group_field is not None:
            params['GROUP_EXPRESSION'] = group_field

        result = executor.run_algorithm('native:layertobookmarks', params)
        return {
            "output": result.get('OUTPUT'),
            "count": result.get('COUNT', 0),
            "status": "success",
            "algorithm": "native:layertobookmarks"
        }

    @mcp.tool()
    def bookmarks_to_layer(
        output: str,
        source: int = 0
    ) -> Dict[str, Any]:
        """
        Convert spatial bookmarks to layer

        Args:
            output: Path for output polygon layer
            source: Bookmark source - 0:Project bookmarks, 1:User bookmarks (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:bookmarkstolayer
        """
        params = {
            'SOURCE': source,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:bookmarkstolayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:bookmarkstolayer"
        }

    @mcp.tool()
    def dxf_export(
        layers: List[str],
        output: str,
        symbology_mode: int = 0,
        symbology_scale: float = 1.0,
        encoding: str = "UTF-8"
    ) -> Dict[str, Any]:
        """
        Export layers to DXF file

        Args:
            layers: List of paths to input vector layers
            output: Path for output DXF file
            symbology_mode: Symbology mode - 0:No symbology, 1:Feature symbology, 2:Symbol layer symbology (default: 0)
            symbology_scale: Symbology scale (default: 1.0)
            encoding: File encoding (default: "UTF-8")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:dxfexport
        """
        params = {
            'LAYERS': layers,
            'SYMBOLOGY_MODE': symbology_mode,
            'SYMBOLOGY_SCALE': symbology_scale,
            'ENCODING': encoding,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:dxfexport', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:dxfexport"
        }
