"""
Vector Overlay Tools for QGIS Vector Analysis & Overlay MCP
Implements 8 vector overlay geoprocessing tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_overlay_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register vector overlay geoprocessing tools"""

    @mcp.tool()
    def clip(
        input_layer: str,
        overlay: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Clip features from input layer using polygons from overlay layer

        Args:
            input_layer: Path to input vector layer to be clipped
            overlay: Path to overlay polygon layer for clipping
            output: Path for output clipped layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:clip
        """
        params = {
            'INPUT': input_layer,
            'OVERLAY': overlay,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:clip', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:clip"
        }

    @mcp.tool()
    def difference(
        input_layer: str,
        overlay: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Extract features from input layer that don't overlap with overlay layer

        Args:
            input_layer: Path to input vector layer
            overlay: Path to overlay vector layer
            output: Path for output difference layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:difference
        """
        params = {
            'INPUT': input_layer,
            'OVERLAY': overlay,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:difference', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:difference"
        }

    @mcp.tool()
    def extract_by_extent(
        input_layer: str,
        extent: str,
        output: str,
        clip: bool = False
    ) -> Dict[str, Any]:
        """
        Extract features that intersect with specified extent

        Args:
            input_layer: Path to input vector layer
            extent: Extent string (xmin,xmax,ymin,ymax) or layer path
            output: Path for output layer
            clip: Clip features to extent (default: False)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:extractbyextent
        """
        params = {
            'INPUT': input_layer,
            'EXTENT': extent,
            'CLIP': clip,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:extractbyextent', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:extractbyextent"
        }

    @mcp.tool()
    def intersection(
        input_layer: str,
        overlay: str,
        output: str,
        input_fields: List[str] = None,
        overlay_fields: List[str] = None
    ) -> Dict[str, Any]:
        """
        Extract overlapping portions of features from input and overlay layers

        Args:
            input_layer: Path to input vector layer
            overlay: Path to overlay vector layer
            output: Path for output intersection layer
            input_fields: List of fields to retain from input layer (optional)
            overlay_fields: List of fields to retain from overlay layer (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:intersection
        """
        params = {
            'INPUT': input_layer,
            'OVERLAY': overlay,
            'OUTPUT': output
        }

        if input_fields is not None:
            params['INPUT_FIELDS'] = input_fields
        if overlay_fields is not None:
            params['OVERLAY_FIELDS'] = overlay_fields

        result = executor.run_algorithm('qgis:intersection', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:intersection"
        }

    @mcp.tool()
    def line_intersections(
        input_layer: str,
        intersect_layer: str,
        output: str,
        input_fields: List[str] = None,
        intersect_fields: List[str] = None
    ) -> Dict[str, Any]:
        """
        Create point features where lines from two layers intersect

        Args:
            input_layer: Path to input line layer
            intersect_layer: Path to intersecting line layer
            output: Path for output point layer
            input_fields: List of fields to retain from input layer (optional)
            intersect_fields: List of fields to retain from intersect layer (optional)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:lineintersections
        """
        params = {
            'INPUT': input_layer,
            'INTERSECT': intersect_layer,
            'OUTPUT': output
        }

        if input_fields is not None:
            params['INPUT_FIELDS'] = input_fields
        if intersect_fields is not None:
            params['INTERSECT_FIELDS'] = intersect_fields

        result = executor.run_algorithm('qgis:lineintersections', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:lineintersections"
        }

    @mcp.tool()
    def split_with_lines(
        input_layer: str,
        lines: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Split polygon or line features using lines from another layer

        Args:
            input_layer: Path to input polygon or line layer to split
            lines: Path to line layer to split with
            output: Path for output split layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:splitwithlines
        """
        params = {
            'INPUT': input_layer,
            'LINES': lines,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:splitwithlines', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:splitwithlines"
        }

    @mcp.tool()
    def symmetrical_difference(
        input_layer: str,
        overlay: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Create layer with non-overlapping parts from input and overlay layers

        Args:
            input_layer: Path to input vector layer
            overlay: Path to overlay vector layer
            output: Path for output symmetrical difference layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:symmetricaldifference
        """
        params = {
            'INPUT': input_layer,
            'OVERLAY': overlay,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:symmetricaldifference', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:symmetricaldifference"
        }

    @mcp.tool()
    def union(
        input_layer: str,
        overlay: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Create layer containing all features and split overlapping areas

        Args:
            input_layer: Path to input vector layer
            overlay: Path to overlay vector layer
            output: Path for output union layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:union
        """
        params = {
            'INPUT': input_layer,
            'OVERLAY': overlay,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:union', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:union"
        }
