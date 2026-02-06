"""
GDAL Raster Analysis Tools
Implements 17 GDAL terrain and grid analysis tools
"""

from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor


def register_gdal_raster_analysis_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    """Register GDAL raster analysis tools"""

    @mcp.tool()
    def gdal_aspect(
        input_layer: str,
        output: str,
        band: int = 1,
        trig_angle: bool = False,
        zero_flat: bool = False,
        compute_edges: bool = False,
        zevenbergen: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Calculate aspect from DEM using GDAL

        Args:
            input_layer: Path to input DEM raster
            output: Path for output raster
            band: Band number (default: 1)
            trig_angle: Use trigonometric angle instead of azimuth (default: False)
            zero_flat: Set flat areas to 0 instead of -9999 (default: False)
            compute_edges: Compute values at edge cells (default: False)
            zevenbergen: Use Zevenbergen & Thorne formula (default: False)
            options: Additional GDAL command line options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:aspect
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'TRIG_ANGLE': trig_angle,
            'ZERO_FOR_FLAT': zero_flat,
            'COMPUTE_EDGES': compute_edges,
            'ZEVENBERGEN': zevenbergen,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:aspect', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:aspect"
        }

    @mcp.tool()
    def gdal_hillshade(
        input_layer: str,
        output: str,
        band: int = 1,
        z_factor: float = 1.0,
        scale: float = 1.0,
        azimuth: float = 315.0,
        altitude: float = 45.0,
        compute_edges: bool = False,
        zevenbergen: bool = False,
        combined: bool = False,
        multidirectional: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Calculate hillshade from DEM using GDAL

        Args:
            input_layer: Path to input DEM raster
            output: Path for output raster
            band: Band number (default: 1)
            z_factor: Vertical exaggeration (default: 1.0)
            scale: Ratio of vertical to horizontal units (default: 1.0)
            azimuth: Light azimuth angle in degrees (default: 315.0)
            altitude: Light altitude angle in degrees (default: 45.0)
            compute_edges: Compute values at edge cells (default: False)
            zevenbergen: Use Zevenbergen & Thorne formula (default: False)
            combined: Use combined shading (default: False)
            multidirectional: Use multidirectional shading (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:hillshade
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'Z_FACTOR': z_factor,
            'SCALE': scale,
            'AZIMUTH': azimuth,
            'ALTITUDE': altitude,
            'COMPUTE_EDGES': compute_edges,
            'ZEVENBERGEN': zevenbergen,
            'COMBINED': combined,
            'MULTIDIRECTIONAL': multidirectional,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:hillshade', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:hillshade"
        }

    @mcp.tool()
    def gdal_slope(
        input_layer: str,
        output: str,
        band: int = 1,
        scale: float = 1.0,
        as_percent: bool = False,
        compute_edges: bool = False,
        zevenbergen: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Calculate slope from DEM using GDAL

        Args:
            input_layer: Path to input DEM raster
            output: Path for output raster
            band: Band number (default: 1)
            scale: Ratio of vertical to horizontal units (default: 1.0)
            as_percent: Express slope as percentage instead of degrees (default: False)
            compute_edges: Compute values at edge cells (default: False)
            zevenbergen: Use Zevenbergen & Thorne formula (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:slope
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'SCALE': scale,
            'AS_PERCENT': as_percent,
            'COMPUTE_EDGES': compute_edges,
            'ZEVENBERGEN': zevenbergen,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:slope', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:slope"
        }

    @mcp.tool()
    def gdal_roughness(
        input_layer: str,
        output: str,
        band: int = 1,
        compute_edges: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Calculate terrain roughness index using GDAL

        Args:
            input_layer: Path to input DEM raster
            output: Path for output raster
            band: Band number (default: 1)
            compute_edges: Compute values at edge cells (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:roughness
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'COMPUTE_EDGES': compute_edges,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:roughness', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:roughness"
        }

    @mcp.tool()
    def gdal_tri(
        input_layer: str,
        output: str,
        band: int = 1,
        compute_edges: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Calculate terrain ruggedness index (TRI) using GDAL

        Args:
            input_layer: Path to input DEM raster
            output: Path for output raster
            band: Band number (default: 1)
            compute_edges: Compute values at edge cells (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:triterrainruggednessindex
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'COMPUTE_EDGES': compute_edges,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:triterrainruggednessindex', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:triterrainruggednessindex"
        }

    @mcp.tool()
    def gdal_tpi(
        input_layer: str,
        output: str,
        band: int = 1,
        compute_edges: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Calculate topographic position index (TPI) using GDAL

        Args:
            input_layer: Path to input DEM raster
            output: Path for output raster
            band: Band number (default: 1)
            compute_edges: Compute values at edge cells (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:tpitopographicpositionindex
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'COMPUTE_EDGES': compute_edges,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:tpitopographicpositionindex', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:tpitopographicpositionindex"
        }

    @mcp.tool()
    def gdal_color_relief(
        input_layer: str,
        color_table: str,
        output: str,
        band: int = 1,
        match_mode: int = 0,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Generate color relief map from DEM

        Args:
            input_layer: Path to input DEM raster
            color_table: Path to color configuration file
            output: Path for output raster
            band: Band number (default: 1)
            match_mode: Color matching mode - 0:Use strict color matching, 1:Use closest RGBA, 2:Use blend (default: 0)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:colorrelief
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'COLOR_TABLE': color_table,
            'MATCH_MODE': match_mode,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:colorrelief', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:colorrelief"
        }

    @mcp.tool()
    def gdal_fillnodata(
        input_layer: str,
        output: str,
        band: int = 1,
        distance: int = 10,
        iterations: int = 0,
        no_mask: bool = False,
        mask_layer: str = None,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Fill raster NoData regions by interpolation

        Args:
            input_layer: Path to input raster
            output: Path for output raster
            band: Band to process (default: 1)
            distance: Maximum distance (pixels) to search for values (default: 10)
            iterations: Number of smoothing iterations (0=auto) (default: 0)
            no_mask: Don't use default validity mask (default: False)
            mask_layer: Optional mask layer path
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:fillnodata
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'DISTANCE': distance,
            'ITERATIONS': iterations,
            'NO_MASK': no_mask,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if mask_layer:
            params['MASK'] = mask_layer

        result = executor.run_algorithm('gdal:fillnodata', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:fillnodata"
        }

    @mcp.tool()
    def gdal_grid_average(
        input_layer: str,
        output: str,
        z_field: str,
        radius_1: float = 0.0,
        radius_2: float = 0.0,
        angle: float = 0.0,
        min_points: int = 0,
        nodata: float = 0.0,
        data_type: int = 5,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create raster from scattered points using moving average

        Args:
            input_layer: Path to input point layer
            output: Path for output raster
            z_field: Field name for Z values
            radius_1: First radius of search ellipse (default: 0.0)
            radius_2: Second radius of search ellipse (default: 0.0)
            angle: Angle of search ellipse rotation (default: 0.0)
            min_points: Minimum number of data points (default: 0)
            nodata: NoData value (default: 0.0)
            data_type: Output data type (default: 5)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:gridaverage
        """
        params = {
            'INPUT': input_layer,
            'Z_FIELD': z_field,
            'RADIUS_1': radius_1,
            'RADIUS_2': radius_2,
            'ANGLE': angle,
            'MIN_POINTS': min_points,
            'NODATA': nodata,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:gridaverage', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:gridaverage"
        }

    @mcp.tool()
    def gdal_grid_datametrics(
        input_layer: str,
        output: str,
        z_field: str,
        metric: int = 0,
        radius_1: float = 0.0,
        radius_2: float = 0.0,
        angle: float = 0.0,
        min_points: int = 0,
        nodata: float = 0.0,
        data_type: int = 5,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create raster from scattered points using data metrics

        Args:
            input_layer: Path to input point layer
            output: Path for output raster
            z_field: Field name for Z values
            metric: Metric type - 0:Minimum, 1:Maximum, 2:Range, 3:Count, 4:AverageDistance, 5:AverageDistancePts (default: 0)
            radius_1: First radius of search ellipse (default: 0.0)
            radius_2: Second radius of search ellipse (default: 0.0)
            angle: Angle of search ellipse rotation (default: 0.0)
            min_points: Minimum number of data points (default: 0)
            nodata: NoData value (default: 0.0)
            data_type: Output data type (default: 5)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:griddatametrics
        """
        params = {
            'INPUT': input_layer,
            'Z_FIELD': z_field,
            'METRIC': metric,
            'RADIUS_1': radius_1,
            'RADIUS_2': radius_2,
            'ANGLE': angle,
            'MIN_POINTS': min_points,
            'NODATA': nodata,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:griddatametrics', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:griddatametrics"
        }

    @mcp.tool()
    def gdal_grid_invdist(
        input_layer: str,
        output: str,
        z_field: str,
        power: float = 2.0,
        smoothing: float = 0.0,
        radius_1: float = 0.0,
        radius_2: float = 0.0,
        angle: float = 0.0,
        max_points: int = 0,
        min_points: int = 0,
        nodata: float = 0.0,
        data_type: int = 5,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create raster from scattered points using inverse distance to a power

        Args:
            input_layer: Path to input point layer
            output: Path for output raster
            z_field: Field name for Z values
            power: Weighting power (default: 2.0)
            smoothing: Smoothing parameter (default: 0.0)
            radius_1: First radius of search ellipse (default: 0.0)
            radius_2: Second radius of search ellipse (default: 0.0)
            angle: Angle of search ellipse rotation (default: 0.0)
            max_points: Maximum number of data points (default: 0)
            min_points: Minimum number of data points (default: 0)
            nodata: NoData value (default: 0.0)
            data_type: Output data type (default: 5)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:gridinversedistance
        """
        params = {
            'INPUT': input_layer,
            'Z_FIELD': z_field,
            'POWER': power,
            'SMOOTHING': smoothing,
            'RADIUS_1': radius_1,
            'RADIUS_2': radius_2,
            'ANGLE': angle,
            'MAX_POINTS': max_points,
            'MIN_POINTS': min_points,
            'NODATA': nodata,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:gridinversedistance', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:gridinversedistance"
        }

    @mcp.tool()
    def gdal_grid_invdistnn(
        input_layer: str,
        output: str,
        z_field: str,
        power: float = 2.0,
        radius: float = 1.0,
        max_points: int = 12,
        min_points: int = 0,
        nodata: float = 0.0,
        data_type: int = 5,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create raster from scattered points using inverse distance to a power with nearest neighbor search

        Args:
            input_layer: Path to input point layer
            output: Path for output raster
            z_field: Field name for Z values
            power: Weighting power (default: 2.0)
            radius: Search radius (default: 1.0)
            max_points: Maximum number of data points (default: 12)
            min_points: Minimum number of data points (default: 0)
            nodata: NoData value (default: 0.0)
            data_type: Output data type (default: 5)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:gridinversedistancenearestneighbor
        """
        params = {
            'INPUT': input_layer,
            'Z_FIELD': z_field,
            'POWER': power,
            'RADIUS': radius,
            'MAX_POINTS': max_points,
            'MIN_POINTS': min_points,
            'NODATA': nodata,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:gridinversedistancenearestneighbor', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:gridinversedistancenearestneighbor"
        }

    @mcp.tool()
    def gdal_grid_linear(
        input_layer: str,
        output: str,
        z_field: str,
        radius: float = -1.0,
        nodata: float = 0.0,
        data_type: int = 5,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create raster from scattered points using linear interpolation

        Args:
            input_layer: Path to input point layer
            output: Path for output raster
            z_field: Field name for Z values
            radius: Search radius (-1 for automatic) (default: -1.0)
            nodata: NoData value (default: 0.0)
            data_type: Output data type (default: 5)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:gridlinear
        """
        params = {
            'INPUT': input_layer,
            'Z_FIELD': z_field,
            'RADIUS': radius,
            'NODATA': nodata,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:gridlinear', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:gridlinear"
        }

    @mcp.tool()
    def gdal_grid_nearestneighbor(
        input_layer: str,
        output: str,
        z_field: str,
        radius_1: float = 0.0,
        radius_2: float = 0.0,
        angle: float = 0.0,
        nodata: float = 0.0,
        data_type: int = 5,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Create raster from scattered points using nearest neighbor

        Args:
            input_layer: Path to input point layer
            output: Path for output raster
            z_field: Field name for Z values
            radius_1: First radius of search ellipse (default: 0.0)
            radius_2: Second radius of search ellipse (default: 0.0)
            angle: Angle of search ellipse rotation (default: 0.0)
            nodata: NoData value (default: 0.0)
            data_type: Output data type (default: 5)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:gridnearestneighbor
        """
        params = {
            'INPUT': input_layer,
            'Z_FIELD': z_field,
            'RADIUS_1': radius_1,
            'RADIUS_2': radius_2,
            'ANGLE': angle,
            'NODATA': nodata,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:gridnearestneighbor', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:gridnearestneighbor"
        }

    @mcp.tool()
    def gdal_nearblack(
        input_layer: str,
        output: str,
        near: int = 15,
        white: bool = False,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Convert nearly black/white border pixels to exact values

        Args:
            input_layer: Path to input raster
            output: Path for output raster
            near: Proximity threshold to black/white (default: 15)
            white: Process white pixels instead of black (default: False)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:nearblack
        """
        params = {
            'INPUT': input_layer,
            'NEAR': near,
            'WHITE': white,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:nearblack', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:nearblack"
        }

    @mcp.tool()
    def gdal_proximity(
        input_layer: str,
        output: str,
        band: int = 1,
        values: str = "",
        units: int = 0,
        max_distance: float = 0.0,
        replace: float = 0.0,
        nodata: float = 0.0,
        data_type: int = 5,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Calculate proximity (distance to nearest pixel with target value)

        Args:
            input_layer: Path to input raster
            output: Path for output raster
            band: Band number (default: 1)
            values: Comma-separated list of pixel values to calculate proximity to (default: "")
            units: Distance units - 0:Georeferenced, 1:Pixels (default: 0)
            max_distance: Maximum distance to search (0=unlimited) (default: 0.0)
            replace: Value to replace with distance (default: 0.0)
            nodata: NoData value for output (default: 0.0)
            data_type: Output data type (default: 5)
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:proximity
        """
        params = {
            'INPUT': input_layer,
            'BAND': band,
            'VALUES': values,
            'UNITS': units,
            'MAXDIST': max_distance,
            'REPLACE': replace,
            'NODATA': nodata,
            'DATA_TYPE': data_type,
            'OPTIONS': options,
            'OUTPUT': output
        }

        result = executor.run_algorithm('gdal:proximity', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:proximity"
        }

    @mcp.tool()
    def gdal_sieve(
        input_layer: str,
        output: str,
        threshold: int = 10,
        eight_connectedness: bool = False,
        no_mask: bool = False,
        mask_layer: str = None,
        options: str = ""
    ) -> Dict[str, Any]:
        """
        Remove small raster polygons (sieve filter)

        Args:
            input_layer: Path to input raster
            output: Path for output raster
            threshold: Only polygons with pixel count < threshold will be removed (default: 10)
            eight_connectedness: Use 8-connectedness (default: False uses 4-connectedness)
            no_mask: Don't use default validity mask (default: False)
            mask_layer: Optional mask layer path
            options: Additional GDAL options (default: "")

        Returns:
            Dictionary with output path and status

        Algorithm ID: gdal:sieve
        """
        params = {
            'INPUT': input_layer,
            'THRESHOLD': threshold,
            'EIGHT_CONNECTEDNESS': eight_connectedness,
            'NO_MASK': no_mask,
            'OPTIONS': options,
            'OUTPUT': output
        }

        if mask_layer:
            params['MASK'] = mask_layer

        result = executor.run_algorithm('gdal:sieve', params)
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "algorithm": "gdal:sieve"
        }
