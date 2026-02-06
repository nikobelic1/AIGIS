"""
Raster Creation Tools for QGIS Raster Tools & Creation MCP
Implements 9 raster creation tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_raster_creation_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register raster creation tools"""

    @mcp.tool()
    def create_constant_raster_layer(
        extent: str,
        target_crs: str,
        pixel_size: float,
        output: str,
        number: float = 1.0,
        output_type: int = 5
    ) -> Dict[str, Any]:
        """
        Create constant value raster layer

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            target_crs: CRS authority ID (e.g., "EPSG:4326")
            pixel_size: Pixel size in CRS units
            output: Path for output raster
            number: Constant value to fill raster (default: 1.0)
            output_type: Data type - 0:Byte, 1:Int16, 2:UInt16, 3:UInt32, 4:Int32, 5:Float32, 6:Float64 (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createconstantrasterlayer
        """
        params = {
            'EXTENT': extent,
            'TARGET_CRS': target_crs,
            'PIXEL_SIZE': pixel_size,
            'NUMBER': number,
            'OUTPUT_TYPE': output_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:createconstantrasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createconstantrasterlayer"
        }

    @mcp.tool()
    def create_random_binomial_raster(
        extent: str,
        target_crs: str,
        pixel_size: float,
        output: str,
        n: int = 10,
        probability: float = 0.5,
        output_type: int = 0
    ) -> Dict[str, Any]:
        """
        Create raster with random values from binomial distribution

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            target_crs: CRS authority ID
            pixel_size: Pixel size in CRS units
            output: Path for output raster
            n: Number of trials (default: 10)
            probability: Probability of success (default: 0.5)
            output_type: Data type (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createrandombinomialrasterlayer
        """
        params = {
            'EXTENT': extent,
            'TARGET_CRS': target_crs,
            'PIXEL_SIZE': pixel_size,
            'N': n,
            'PROBABILITY': probability,
            'OUTPUT_TYPE': output_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:createrandombinomialrasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createrandombinomialrasterlayer"
        }

    @mcp.tool()
    def create_random_exponential_raster(
        extent: str,
        target_crs: str,
        pixel_size: float,
        output: str,
        lambda_value: float = 1.0,
        output_type: int = 5
    ) -> Dict[str, Any]:
        """
        Create raster with random values from exponential distribution

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            target_crs: CRS authority ID
            pixel_size: Pixel size in CRS units
            output: Path for output raster
            lambda_value: Lambda parameter (default: 1.0)
            output_type: Data type (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createrandomexponentialrasterlayer
        """
        params = {
            'EXTENT': extent,
            'TARGET_CRS': target_crs,
            'PIXEL_SIZE': pixel_size,
            'LAMBDA': lambda_value,
            'OUTPUT_TYPE': output_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:createrandomexponentialrasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createrandomexponentialrasterlayer"
        }

    @mcp.tool()
    def create_random_gamma_raster(
        extent: str,
        target_crs: str,
        pixel_size: float,
        output: str,
        alpha: float = 1.0,
        beta: float = 2.0,
        output_type: int = 5
    ) -> Dict[str, Any]:
        """
        Create raster with random values from gamma distribution

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            target_crs: CRS authority ID
            pixel_size: Pixel size in CRS units
            output: Path for output raster
            alpha: Alpha parameter (default: 1.0)
            beta: Beta parameter (default: 2.0)
            output_type: Data type (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createrandomgammarasterlayer
        """
        params = {
            'EXTENT': extent,
            'TARGET_CRS': target_crs,
            'PIXEL_SIZE': pixel_size,
            'ALPHA': alpha,
            'BETA': beta,
            'OUTPUT_TYPE': output_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:createrandomgammarasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createrandomgammarasterlayer"
        }

    @mcp.tool()
    def create_random_geometric_raster(
        extent: str,
        target_crs: str,
        pixel_size: float,
        output: str,
        probability: float = 0.5,
        output_type: int = 0
    ) -> Dict[str, Any]:
        """
        Create raster with random values from geometric distribution

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            target_crs: CRS authority ID
            pixel_size: Pixel size in CRS units
            output: Path for output raster
            probability: Probability parameter (default: 0.5)
            output_type: Data type (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createrandomgeometricrasterlayer
        """
        params = {
            'EXTENT': extent,
            'TARGET_CRS': target_crs,
            'PIXEL_SIZE': pixel_size,
            'PROBABILITY': probability,
            'OUTPUT_TYPE': output_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:createrandomgeometricrasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createrandomgeometricrasterlayer"
        }

    @mcp.tool()
    def create_random_negative_binomial_raster(
        extent: str,
        target_crs: str,
        pixel_size: float,
        output: str,
        k_parameter: int = 10,
        probability: float = 0.5,
        output_type: int = 0
    ) -> Dict[str, Any]:
        """
        Create raster with random values from negative binomial distribution

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            target_crs: CRS authority ID
            pixel_size: Pixel size in CRS units
            output: Path for output raster
            k_parameter: K parameter (default: 10)
            probability: Probability parameter (default: 0.5)
            output_type: Data type (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createrandomnegativebinomialrasterlayer
        """
        params = {
            'EXTENT': extent,
            'TARGET_CRS': target_crs,
            'PIXEL_SIZE': pixel_size,
            'K_PARAMETER': k_parameter,
            'PROBABILITY': probability,
            'OUTPUT_TYPE': output_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:createrandomnegativebinomialrasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createrandomnegativebinomialrasterlayer"
        }

    @mcp.tool()
    def create_random_normal_raster(
        extent: str,
        target_crs: str,
        pixel_size: float,
        output: str,
        mean: float = 0.0,
        stddev: float = 1.0,
        output_type: int = 5
    ) -> Dict[str, Any]:
        """
        Create raster with random values from normal distribution

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            target_crs: CRS authority ID
            pixel_size: Pixel size in CRS units
            output: Path for output raster
            mean: Mean value (default: 0.0)
            stddev: Standard deviation (default: 1.0)
            output_type: Data type (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createrandomnormalrasterlayer
        """
        params = {
            'EXTENT': extent,
            'TARGET_CRS': target_crs,
            'PIXEL_SIZE': pixel_size,
            'MEAN': mean,
            'STDDEV': stddev,
            'OUTPUT_TYPE': output_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:createrandomnormalrasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createrandomnormalrasterlayer"
        }

    @mcp.tool()
    def create_random_poisson_raster(
        extent: str,
        target_crs: str,
        pixel_size: float,
        output: str,
        lambda_value: float = 1.0,
        output_type: int = 0
    ) -> Dict[str, Any]:
        """
        Create raster with random values from Poisson distribution

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            target_crs: CRS authority ID
            pixel_size: Pixel size in CRS units
            output: Path for output raster
            lambda_value: Lambda parameter (default: 1.0)
            output_type: Data type (default: 0)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createrandompoissonrasterlayer
        """
        params = {
            'EXTENT': extent,
            'TARGET_CRS': target_crs,
            'PIXEL_SIZE': pixel_size,
            'LAMBDA': lambda_value,
            'OUTPUT_TYPE': output_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:createrandompoissonrasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createrandompoissonrasterlayer"
        }

    @mcp.tool()
    def create_random_uniform_raster(
        extent: str,
        target_crs: str,
        pixel_size: float,
        output: str,
        lower_bound: float = 0.0,
        upper_bound: float = 1.0,
        output_type: int = 5
    ) -> Dict[str, Any]:
        """
        Create raster with random values from uniform distribution

        Args:
            extent: Extent in format "xmin,xmax,ymin,ymax[,crs]"
            target_crs: CRS authority ID
            pixel_size: Pixel size in CRS units
            output: Path for output raster
            lower_bound: Minimum value (default: 0.0)
            upper_bound: Maximum value (default: 1.0)
            output_type: Data type (default: 5)

        Returns:
            Dictionary with output path and status

        Algorithm ID: native:createrandomuniformrasterlayer
        """
        params = {
            'EXTENT': extent,
            'TARGET_CRS': target_crs,
            'PIXEL_SIZE': pixel_size,
            'LOWER_BOUND': lower_bound,
            'UPPER_BOUND': upper_bound,
            'OUTPUT_TYPE': output_type,
            'OUTPUT': output
        }

        result = executor.run_algorithm('native:createrandomuniformrasterlayer', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "native:createrandomuniformrasterlayer"
        }
