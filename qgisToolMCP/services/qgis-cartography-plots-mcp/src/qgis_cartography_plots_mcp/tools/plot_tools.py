"""
Plot Tools for QGIS Cartography & Plots MCP
Implements 8 plot generation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_plot_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register plot generation tools"""

    @mcp.tool()
    def bar_plot(
        input_layer: str,
        output: str,
        name_field: str,
        value_field: str
    ) -> Dict[str, Any]:
        """
        Create bar plot from vector layer

        Args:
            input_layer: Path to input layer
            output: Path for output HTML file
            name_field: Field for category names
            value_field: Field for values

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:barplot
        """
        params = {
            'INPUT': input_layer,
            'NAME_FIELD': name_field,
            'VALUE_FIELD': value_field,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:barplot', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:barplot"
        }

    @mcp.tool()
    def box_plot(
        input_layer: str,
        output: str,
        name_field: str,
        value_field: str,
        msd: int = 0
    ) -> Dict[str, Any]:
        """
        Create box plot from vector layer

        Args:
            input_layer: Path to input layer
            output: Path for output HTML file
            name_field: Field for category names
            value_field: Field for values
            msd: Additional statistics - 0:None, 1:Show Mean, 2:Show St.Dev., 3:Show Mean and St.Dev. (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:boxplot
        """
        params = {
            'INPUT': input_layer,
            'NAME_FIELD': name_field,
            'VALUE_FIELD': value_field,
            'MSD': msd,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:boxplot', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:boxplot"
        }

    @mcp.tool()
    def mean_and_std_dev_plot(
        input_layer: str,
        output: str,
        name_field: str,
        value_field: str
    ) -> Dict[str, Any]:
        """
        Create mean and standard deviation plot

        Args:
            input_layer: Path to input layer
            output: Path for output HTML file
            name_field: Field for category names
            value_field: Field for values

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:meanandstandarddeviationplot
        """
        params = {
            'INPUT': input_layer,
            'NAME_FIELD': name_field,
            'VALUE_FIELD': value_field,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:meanandstandarddeviationplot', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:meanandstandarddeviationplot"
        }

    @mcp.tool()
    def polar_plot(
        input_layer: str,
        output: str,
        name_field: str,
        value_field: str
    ) -> Dict[str, Any]:
        """
        Create polar plot from vector layer

        Args:
            input_layer: Path to input layer
            output: Path for output HTML file
            name_field: Field for angle names
            value_field: Field for values

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:polarplot
        """
        params = {
            'INPUT': input_layer,
            'NAME_FIELD': name_field,
            'VALUE_FIELD': value_field,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:polarplot', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:polarplot"
        }

    @mcp.tool()
    def raster_layer_histogram(
        input_layer: str,
        output: str,
        band: int = 1,
        bins: int = 10
    ) -> Dict[str, Any]:
        """
        Create histogram from raster layer

        Args:
            input_layer: Path to input raster layer
            output: Path for output HTML file
            band: Band number (default: 1)
            bins: Number of bins (default: 10)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:rasterlayerhistogram
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'BINS': bins,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:rasterlayerhistogram', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:rasterlayerhistogram"
        }

    @mcp.tool()
    def vector_layer_histogram(
        input_layer: str,
        output: str,
        field: str,
        bins: int = 10
    ) -> Dict[str, Any]:
        """
        Create histogram from vector layer field

        Args:
            input_layer: Path to input vector layer
            output: Path for output HTML file
            field: Field name for values
            bins: Number of bins (default: 10)

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:vectorlayerhistogram
        """
        params = {
            'INPUT': input_layer,
            'FIELD': field,
            'BINS': bins,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:vectorlayerhistogram', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:vectorlayerhistogram"
        }

    @mcp.tool()
    def vector_layer_scatterplot(
        input_layer: str,
        output: str,
        xfield: str,
        yfield: str
    ) -> Dict[str, Any]:
        """
        Create scatter plot from vector layer

        Args:
            input_layer: Path to input vector layer
            output: Path for output HTML file
            xfield: Field for X axis
            yfield: Field for Y axis

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:vectorlayerscatterplot
        """
        params = {
            'INPUT': input_layer,
            'XFIELD': xfield,
            'YFIELD': yfield,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:vectorlayerscatterplot', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:vectorlayerscatterplot"
        }

    @mcp.tool()
    def scatter_3d_plot(
        input_layer: str,
        output: str,
        xfield: str,
        yfield: str,
        zfield: str
    ) -> Dict[str, Any]:
        """
        Create 3D scatter plot from vector layer

        Args:
            input_layer: Path to input vector layer
            output: Path for output HTML file
            xfield: Field for X axis
            yfield: Field for Y axis
            zfield: Field for Z axis

        Returns:
            Dictionary with output path and status

        Algorithm ID: qgis:scatter3dplot
        """
        params = {
            'INPUT': input_layer,
            'XFIELD': xfield,
            'YFIELD': yfield,
            'ZFIELD': zfield,
            'OUTPUT': output
        }

        result = executor.run_algorithm('qgis:scatter3dplot', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "qgis:scatter3dplot"
        }
