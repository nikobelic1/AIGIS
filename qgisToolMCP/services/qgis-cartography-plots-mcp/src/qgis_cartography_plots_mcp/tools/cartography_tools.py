"""
Cartography Tools for QGIS Cartography & Plots MCP
Implements 12 cartography and style tools
"""

from typing import Dict, Any, TYPE_CHECKING, List

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_cartography_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register cartography tools"""

    @mcp.tool()
    def angle_to_nearest_hub(
        input_layer: str,
        hubs: str,
        output: str,
        field_name: str = "angle"
    ) -> Dict[str, Any]:
        """
        Calculate angle to nearest hub point

        Args:
            input_layer: Path to input point layer
            hubs: Path to hub points layer
            output: Path for output layer
            field_name: Output field name (default: "angle")

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:angletonearest
        """
        params = {
            'INPUT': input_layer,
            'HUBS': hubs,
            'FIELD_NAME': field_name,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:angletonearest', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:angletonearest"
        }

    @mcp.tool()
    def combine_styles(
        input_layers: List[str],
        output: str
    ) -> Dict[str, Any]:
        """
        Combine multiple layer styles into single style database

        Args:
            input_layers: List of layer paths
            output: Path for output style file

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:combinestyles
        """
        params = {
            'INPUT': input_layers,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:combinestyles', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:combinestyles"
        }

    @mcp.tool()
    def categorize_using_style(
        input_layer: str,
        style_file: str,
        field: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Apply categorized style from style database

        Args:
            input_layer: Path to input layer
            style_file: Path to style file
            field: Field name for categorization
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:categorizeusingstyle
        """
        params = {
            'INPUT': input_layer,
            'STYLE': style_file,
            'FIELD': field,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:categorizeusingstyle', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:categorizeusingstyle"
        }

    @mcp.tool()
    def load_style_from_project(
        input_layer: str,
        style_layer: str
    ) -> Dict[str, Any]:
        """
        Load layer style from project layer

        Args:
            input_layer: Path to input layer
            style_layer: Layer in project to copy style from

        Returns:
            Dictionary with status

        Algorithm ID: native:stylefromproject
        """
        params = {
            'INPUT': input_layer,
            'STYLE_LAYER': style_layer
        }

        result = executor.run_algorithm('native:stylefromproject', params)
        return {
            "status": "success",
            "algorithm": "native:stylefromproject"
        }

    @mcp.tool()
    def set_layer_style(
        input_layer: str,
        style_file: str
    ) -> Dict[str, Any]:
        """
        Set layer style from file

        Args:
            input_layer: Path to input layer
            style_file: Path to QML style file

        Returns:
            Dictionary with status

        Algorithm ID: native:setlayerstyle
        """
        params = {
            'INPUT': input_layer,
            'STYLE': style_file
        }

        result = executor.run_algorithm('native:setlayerstyle', params)
        return {
            "status": "success",
            "algorithm": "native:setlayerstyle"
        }

    @mcp.tool()
    def topological_coloring(
        input_layer: str,
        output: str,
        min_colors: int = 4,
        min_distance: float = 0.0,
        balance: int = 0
    ) -> Dict[str, Any]:
        """
        Assign colors to polygon features ensuring adjacent polygons have different colors

        Args:
            input_layer: Path to input polygon layer
            output: Path for output layer
            min_colors: Minimum number of colors (default: 4)
            min_distance: Minimum distance between features (default: 0.0)
            balance: Color balance - 0:By feature count, 1:By assigned area, 2:By distance between colors (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:topologicalcoloring
        """
        params = {
            'INPUT': input_layer,
            'MIN_COLORS': min_colors,
            'MIN_DISTANCE': min_distance,
            'BALANCE': balance,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:topologicalcoloring', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:topologicalcoloring"
        }

    @mcp.tool()
    def atlas_layout_to_image(
        layout: str,
        output_folder: str,
        layers: List[str] = None,
        dpi: int = 300,
        image_format: int = 0,
        jpeg_quality: int = 85
    ) -> Dict[str, Any]:
        """
        Export atlas layout to images

        Args:
            layout: Layout name
            output_folder: Output folder path
            layers: List of layers to include (optional)
            dpi: DPI (default: 300)
            image_format: Format - 0:PNG, 1:JPEG, 2:TIFF (default: 0)
            jpeg_quality: JPEG quality 1-100 (default: 85)

        Returns:
            Dictionary with output folder and status

        Algorithm ID: native:atlaslayouttoimage
        """
        params = {
            'LAYOUT': layout,
            'DPI': dpi,
            'IMAGE_FORMAT': image_format,
            'JPEG_QUALITY': jpeg_quality,
            'OUTPUT_FOLDER': output_folder
        }

        if layers:
            params['LAYERS'] = layers

        result = executor.run_algorithm('native:atlaslayouttoimage', params)
        return {
            "output_folder": result.get('OUTPUT_FOLDER'),
            "status": "success",
            "algorithm": "native:atlaslayouttoimage"
        }

    @mcp.tool()
    def atlas_layout_to_pdf(
        layout: str,
        output_file: str,
        layers: List[str] = None,
        dpi: int = 300
    ) -> Dict[str, Any]:
        """
        Export atlas layout to PDF

        Args:
            layout: Layout name
            output_file: Output PDF file path
            layers: List of layers to include (optional)
            dpi: DPI (default: 300)

        Returns:
            Dictionary with output file and status

        Algorithm ID: native:atlaslayouttopdf
        """
        params = {
            'LAYOUT': layout,
            'DPI': dpi,
            'OUTPUT': output_file
        }

        if layers:
            params['LAYERS'] = layers

        result = executor.run_algorithm('native:atlaslayouttopdf', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:atlaslayouttopdf"
        }

    @mcp.tool()
    def print_layout_to_image(
        layout: str,
        output: str,
        layers: List[str] = None,
        dpi: int = 300,
        image_format: int = 0,
        jpeg_quality: int = 85
    ) -> Dict[str, Any]:
        """
        Export print layout to image

        Args:
            layout: Layout name
            output: Output image file path
            layers: List of layers to include (optional)
            dpi: DPI (default: 300)
            image_format: Format - 0:PNG, 1:JPEG, 2:TIFF (default: 0)
            jpeg_quality: JPEG quality 1-100 (default: 85)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:printlayouttoimage
        """
        params = {
            'LAYOUT': layout,
            'DPI': dpi,
            'IMAGE_FORMAT': image_format,
            'JPEG_QUALITY': jpeg_quality,
            'OUTPUT': output
        }

        if layers:
            params['LAYERS'] = layers

        result = executor.run_algorithm('native:printlayouttoimage', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:printlayouttoimage"
        }

    @mcp.tool()
    def print_layout_to_pdf(
        layout: str,
        output: str,
        layers: List[str] = None,
        dpi: int = 300
    ) -> Dict[str, Any]:
        """
        Export print layout to PDF

        Args:
            layout: Layout name
            output: Output PDF file path
            layers: List of layers to include (optional)
            dpi: DPI (default: 300)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:printlayouttopdf
        """
        params = {
            'LAYOUT': layout,
            'DPI': dpi,
            'OUTPUT': output
        }

        if layers:
            params['LAYERS'] = layers

        result = executor.run_algorithm('native:printlayouttopdf', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:printlayouttopdf"
        }

    @mcp.tool()
    def print_layout_map_extent_to_layer(
        layout: str,
        map_item: str,
        output: str
    ) -> Dict[str, Any]:
        """
        Create polygon layer from print layout map extent

        Args:
            layout: Layout name
            map_item: Map item ID
            output: Path for output polygon layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:printlayoutmapextenttolayer
        """
        params = {
            'LAYOUT': layout,
            'MAP': map_item,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:printlayoutmapextenttolayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:printlayoutmapextenttolayer"
        }

    @mcp.tool()
    def transfer_annotations_from_main(
        output: str
    ) -> Dict[str, Any]:
        """
        Transfer annotations from main canvas to layer

        Args:
            output: Path for output layer

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:transferannotationsfrommain
        """
        params = {
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:transferannotationsfrommain', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:transferannotationsfrommain"
        }
