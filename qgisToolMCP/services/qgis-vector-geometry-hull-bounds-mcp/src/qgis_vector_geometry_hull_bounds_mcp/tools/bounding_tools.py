"""
Bounding Tools for QGIS Vector Geometry Hull & Bounds MCP
Implements 5 bounding box and extent tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_bounding_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register bounding box and extent tools"""

    @mcp.tool()
    def bounding_boxes(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Calculate bounding boxes for features

        Args:
            input_layer: Path to input vector layer
            output: Path for output polygon layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:boundingboxes
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:boundingboxes', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:boundingboxes"
        }

    @mcp.tool()
    def minimum_bounding_geometry(
        input_layer: str,
        output: str,
        field: str = None,
        type: int = 0
    ) -> Dict[str, Any]:
        """
        Calculate minimum bounding geometry for features

        Args:
            input_layer: Path to input vector layer
            output: Path for output layer
            field: Field to group features by (optional)
            type: Geometry type - 0:Envelope, 1:Minimum oriented rectangle, 2:Minimum enclosing circle, 3:Convex hull (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:minimumboundinggeometry
        """
        params = {
            'INPUT': input_layer,
            'TYPE': type,
            'OUTPUT': output
        }

        if field is not None:
            params['FIELD'] = field

        result = executor.run_algorithm('qgis:minimumboundinggeometry', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:minimumboundinggeometry"
        }

    @mcp.tool()
    def minimum_enclosing_circle(
        input_layer: str,
        output: str,
        segments: int = 72
    ) -> Dict[str, Any]:
        """
        Calculate minimum enclosing circle for features

        Args:
            input_layer: Path to input vector layer
            output: Path for output polygon layer
            segments: Number of segments to approximate circle (default: 72)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:minimumenclosingcircle
        """
        params = {
            'INPUT': input_layer,
            'SEGMENTS': segments,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:minimumenclosingcircle', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:minimumenclosingcircle"
        }

    @mcp.tool()
    def oriented_minimum_bounding_box(
        input_layer: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Calculate oriented minimum bounding box for features

        Args:
            input_layer: Path to input vector layer
            output: Path for output polygon layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:orientedminimumboundingbox
        """
        params = {
            'INPUT': input_layer,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:orientedminimumboundingbox', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:orientedminimumboundingbox"
        }

    @mcp.tool()
    def extent_to_layer(
        extent: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Create polygon layer from extent coordinates

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            output: Path for output polygon layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:extenttolayer
        """
        params = {
            'INPUT': extent,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:extenttolayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:extenttolayer"
        }
