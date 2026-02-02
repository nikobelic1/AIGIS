"""
Mesh, GPS, Layer and File Tools for QGIS Database & Network MCP
Implements remaining 17 tools (9 mesh + 4 GPS + 3 layer + 1 file)
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_other_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register mesh, GPS, layer and file tools"""

    # === Mesh Tools (9 tools) ===

    @mcp.tool()
    def mesh_contours(
        input_mesh: str,
        output: str,
        dataset_groups: list,
        increment: float = None,
        minimum: float = None,
        maximum: float = None
    ) -> Dict[str, Any]:
        """
        Export mesh contours

        Args:
            input_mesh: Path to input mesh layer
            output: Path for output layer
            dataset_groups: List of dataset groups to process
            increment: Contour increment (optional)
            minimum: Minimum value (optional)
            maximum: Maximum value (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:meshcontours
        """
        params = {
            'INPUT': input_mesh,
            'DATASET_GROUPS': dataset_groups,
            'OUTPUT': output
        }

        if increment is not None:
            params['INCREMENT'] = increment
        if minimum is not None:
            params['MINIMUM'] = minimum
        if maximum is not None:
            params['MAXIMUM'] = maximum

        result = executor.run_algorithm('native:meshcontours', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:meshcontours"
        }

    @mcp.tool()
    def export_mesh_vertices(
        input_mesh: str,
        output: str,
        dataset_groups: list = None,
        dataset_time: str = None
    ) -> Dict[str, Any]:
        """
        Export mesh vertices

        Args:
            input_mesh: Path to input mesh layer
            output: Path for output layer
            dataset_groups: Dataset groups to export (optional)
            dataset_time: Dataset time (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:exportmeshvertices
        """
        params = {
            'INPUT': input_mesh,
            'OUTPUT': output
        }

        if dataset_groups is not None:
            params['DATASET_GROUPS'] = dataset_groups
        if dataset_time:
            params['DATASET_TIME'] = dataset_time

        result = executor.run_algorithm('native:exportmeshvertices', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:exportmeshvertices"
        }

    @mcp.tool()
    def export_mesh_edges(
        input_mesh: str,
        output: str,
        dataset_groups: list = None,
        dataset_time: str = None
    ) -> Dict[str, Any]:
        """
        Export mesh edges

        Args:
            input_mesh: Path to input mesh layer
            output: Path for output layer
            dataset_groups: Dataset groups to export (optional)
            dataset_time: Dataset time (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:exportmeshedges
        """
        params = {
            'INPUT': input_mesh,
            'OUTPUT': output
        }

        if dataset_groups is not None:
            params['DATASET_GROUPS'] = dataset_groups
        if dataset_time:
            params['DATASET_TIME'] = dataset_time

        result = executor.run_algorithm('native:exportmeshedges', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:exportmeshedges"
        }

    @mcp.tool()
    def export_mesh_faces(
        input_mesh: str,
        output: str,
        dataset_groups: list = None,
        dataset_time: str = None
    ) -> Dict[str, Any]:
        """
        Export mesh faces

        Args:
            input_mesh: Path to input mesh layer
            output: Path for output layer
            dataset_groups: Dataset groups to export (optional)
            dataset_time: Dataset time (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:exportmeshfaces
        """
        params = {
            'INPUT': input_mesh,
            'OUTPUT': output
        }

        if dataset_groups is not None:
            params['DATASET_GROUPS'] = dataset_groups
        if dataset_time:
            params['DATASET_TIME'] = dataset_time

        result = executor.run_algorithm('native:exportmeshfaces', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:exportmeshfaces"
        }

    @mcp.tool()
    def export_mesh_on_grid(
        input_mesh: str,
        output: str,
        dataset_groups: list,
        dataset_time: str,
        extent: str,
        grid_spacing: float
    ) -> Dict[str, Any]:
        """
        Export mesh on grid

        Args:
            input_mesh: Path to input mesh layer
            output: Path for output layer
            dataset_groups: Dataset groups to export
            dataset_time: Dataset time
            extent: Grid extent
            grid_spacing: Grid spacing

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:exportmeshongrid
        """
        params = {
            'INPUT': input_mesh,
            'DATASET_GROUPS': dataset_groups,
            'DATASET_TIME': dataset_time,
            'EXTENT': extent,
            'GRID_SPACING': grid_spacing,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:exportmeshongrid', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:exportmeshongrid"
        }

    @mcp.tool()
    def mesh_export_cross_section(
        input_mesh: str,
        output: str,
        dataset_groups: list,
        start_point: str,
        end_point: str,
        resolution: float = 10.0
    ) -> Dict[str, Any]:
        """
        Export mesh cross section

        Args:
            input_mesh: Path to input mesh layer
            output: Path for output file
            dataset_groups: Dataset groups to export
            start_point: Start point as "x,y"
            end_point: End point as "x,y"
            resolution: Resolution (default: 10.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:meshexportcrosssection
        """
        params = {
            'INPUT': input_mesh,
            'DATASET_GROUPS': dataset_groups,
            'START_POINT': start_point,
            'END_POINT': end_point,
            'RESOLUTION': resolution,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:meshexportcrosssection', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:meshexportcrosssection"
        }

    @mcp.tool()
    def mesh_export_timeseries(
        input_mesh: str,
        output: str,
        dataset_groups: list,
        points: str,
        start_time: str = None,
        end_time: str = None
    ) -> Dict[str, Any]:
        """
        Export mesh time series

        Args:
            input_mesh: Path to input mesh layer
            output: Path for output file
            dataset_groups: Dataset groups to export
            points: Points layer or coordinates
            start_time: Start time (optional)
            end_time: End time (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:meshexporttimeseries
        """
        params = {
            'INPUT': input_mesh,
            'DATASET_GROUPS': dataset_groups,
            'POINT_LAYER': points,
            'OUTPUT': output
        }

        if start_time:
            params['START_TIME'] = start_time
        if end_time:
            params['END_TIME'] = end_time

        result = executor.run_algorithm('native:meshexporttimeseries', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:meshexporttimeseries"
        }

    @mcp.tool()
    def mesh_rasterize(
        input_mesh: str,
        output: str,
        dataset_groups: list,
        dataset_time: str,
        extent: str,
        pixel_size: float
    ) -> Dict[str, Any]:
        """
        Rasterize mesh dataset

        Args:
            input_mesh: Path to input mesh layer
            output: Path for output raster
            dataset_groups: Dataset groups to rasterize
            dataset_time: Dataset time
            extent: Output extent
            pixel_size: Pixel size

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:meshrasterize
        """
        params = {
            'INPUT': input_mesh,
            'DATASET_GROUPS': dataset_groups,
            'DATASET_TIME': dataset_time,
            'EXTENT': extent,
            'PIXEL_SIZE': pixel_size,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:meshrasterize', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:meshrasterize"
        }

    @mcp.tool()
    def tin_mesh_creation(
        source_data: list,
        output: str
    ) -> Dict[str, Any]:
        """
        Create TIN mesh from vector layers

        Args:
            source_data: List of source layer configurations
            output: Path for output mesh file

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:tinmeshcreation
        """
        params = {
            'SOURCE_DATA': source_data,
            'OUTPUT_MESH': output
        }

        result = executor.run_algorithm('native:tinmeshcreation', params)
        return {
            "output": result.get('OUTPUT_MESH'),
            "status": "success",
            "algorithm": "native:tinmeshcreation"
        }

    # === GPS Tools (4 tools) ===

    @mcp.tool()
    def convert_gps_data(
        input_file: str,
        output: str,
        feature_type: int = 0
    ) -> Dict[str, Any]:
        """
        Convert GPS data file to vector layer

        Args:
            input_file: Path to GPS file (GPX, etc.)
            output: Path for output layer
            feature_type: Feature type - 0:Waypoints, 1:Routes, 2:Tracks (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:convertgpsdata
        """
        params = {
            'INPUT': input_file,
            'FEATURE_TYPE': feature_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:convertgpsdata', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:convertgpsdata"
        }

    @mcp.tool()
    def convert_gpx_feature_type(
        input_layer: str,
        output: str,
        conversion: int = 0
    ) -> Dict[str, Any]:
        """
        Convert GPX feature type

        Args:
            input_layer: Path to input GPX layer
            output: Path for output layer
            conversion: Conversion type - 0:Waypoints from route/track points, 1:Routes from waypoints, 2:Tracks from waypoints (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:convertgpxfeaturetype
        """
        params = {
            'INPUT': input_layer,
            'CONVERSION': conversion,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:convertgpxfeaturetype', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:convertgpxfeaturetype"
        }

    @mcp.tool()
    def download_gps_data(
        device: str,
        output: str,
        feature_type: int = 0,
        port: str = "usb:"
    ) -> Dict[str, Any]:
        """
        Download data from GPS device

        Args:
            device: GPS device type
            output: Path for output file
            feature_type: Feature type - 0:Waypoints, 1:Routes, 2:Tracks (default: 0)
            port: Port name (default: "usb:")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:downloadgpsdata
        """
        params = {
            'DEVICE': device,
            'PORT': port,
            'FEATURE_TYPE': feature_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:downloadgpsdata', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:downloadgpsdata"
        }

    @mcp.tool()
    def upload_gps_data(
        input_layer: str,
        device: str,
        port: str = "usb:"
    ) -> Dict[str, Any]:
        """
        Upload data to GPS device

        Args:
            input_layer: Path to input layer
            device: GPS device type
            port: Port name (default: "usb:")

        Returns:
            Dictionary with status

        Algorithm ID: native:uploadgpsdata
        """
        params = {
            'INPUT': input_layer,
            'DEVICE': device,
            'PORT': port
        }

        result = executor.run_algorithm('native:uploadgpsdata', params)
        return {
            "status": "success",
            "algorithm": "native:uploadgpsdata"
        }

    # === Layer Tools (3 tools) ===

    @mcp.tool()
    def export_layers_information(
        layers: List[str],
        output: str
    ) -> Dict[str, Any]:
        """
        Export layers information to file

        Args:
            layers: List of layer paths
            output: Path for output file

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:exportlayersinformation
        """
        params = {
            'LAYERS': layers,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:exportlayersinformation', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:exportlayersinformation"
        }

    @mcp.tool()
    def export_to_spreadsheet(
        layers: List[str],
        output: str,
        use_alias: bool = False,
        formatted_values: bool = False
    ) -> Dict[str, Any]:
        """
        Export layers to spreadsheet (ODS/XLSX)

        Args:
            layers: List of layer paths
            output: Path for output spreadsheet file
            use_alias: Use field aliases as column headings (default: False)
            formatted_values: Export formatted values (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:exporttospreadsheet
        """
        params = {
            'LAYERS': layers,
            'USE_ALIAS': use_alias,
            'FORMATTED_VALUES': formatted_values,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:exporttospreadsheet', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:exporttospreadsheet"
        }

    @mcp.tool()
    def polygon_from_layer_extent(
        input_layer: str,
        output: str,
        round_to: float = 0.0
    ) -> Dict[str, Any]:
        """
        Create polygon from layer extent

        Args:
            input_layer: Path to input layer
            output: Path for output polygon layer
            round_to: Round extent to (0=no rounding) (default: 0.0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:polygonfromlayerextent
        """
        params = {
            'INPUT': input_layer,
            'ROUND_TO': round_to,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:polygonfromlayerextent', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:polygonfromlayerextent"
        }

    # === File Tools (1 tool) ===

    @mcp.tool()
    def file_downloader(
        url: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Download file from URL

        Args:
            url: URL to download from
            output: Path for output file

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:filedownloader
        """
        params = {
            'URL': url,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:filedownloader', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:filedownloader"
        }
