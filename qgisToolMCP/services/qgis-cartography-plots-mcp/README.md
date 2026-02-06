# QGIS Cartography & Plots

Cartography and plotting tools

## Overview

- **Tool Count**: 20
- **Priority**: ⭐ Low
- **Categories**: cartography, plots

## Installation

```bash
cd qgis-cartography-plots-mcp
uv pip install -e .
```

## Usage

```bash
qgis-cartography-plots-mcp
```

Or with Python:

```python
from qgis_cartography_plots_mcp.server import main
main()
```

## Configuration

Set these environment variables:

- `QGIS_PYTHON_PATH`: Path to QGIS Python interpreter (default: `/usr/bin/python3`)
- `QGIS_PREFIX_PATH`: QGIS installation prefix (default: `/usr`)

Example `.env`:

```
QGIS_PYTHON_PATH=/usr/bin/python3
QGIS_PREFIX_PATH=/usr
```

## Available Tools

Total: 20 tools

### Cartography (12 tools)
- `combine_styles` - Combine style databases
- `categorize_using_style` - Categorize using style
- `set_layer_style` - Set style for layer
- `topological_coloring` - Topological coloring
- `atlas_layout_to_image` - Export atlas layout to image
- `atlas_layout_to_pdf` - Export atlas layout to PDF
- `print_layout_to_image` - Export print layout to image
- `print_layout_to_pdf` - Export print layout to PDF
- `print_layout_map_extent_to_layer` - Export map extent to layer
- `angle_to_nearest` - Calculate angle to nearest hub
- `random_points_inside_polygons` - Random points inside polygons
- `transfer_annotations_from_main` - Transfer annotations

### Plots (8 tools)
- `bar_plot` - Create bar plot
- `box_plot` - Create box plot
- `mean_and_std_dev_plot` - Mean and standard deviation plot
- `polar_plot` - Create polar plot
- `raster_layer_histogram` - Raster histogram
- `vector_layer_histogram` - Vector histogram
- `vector_layer_scatterplot` - Create scatter plot
- `scatter_3d_plot` - Create 3D scatter plot

## Development

### Project Structure

```
qgis-cartography-plots-mcp/
├── src/
│   └── qgis_cartography_plots_mcp/
│       ├── server.py       # Main entry point
│       └── tools/          # Tool implementations
│           └── __init__.py # Tool registration
├── pyproject.toml          # Project configuration
└── README.md               # This file
```

### Adding New Tools

1. Create a new file in `tools/` directory (e.g., `buffer_tools.py`)
2. Implement tool functions using the executor
3. Register tools in `tools/__init__.py`

Example tool implementation:

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastmcp import FastMCP
    from executor import QGISExecutor

def register_buffer_tools(mcp: "FastMCP", executor: "QGISExecutor"):
    @mcp.tool()
    async def buffer(
        input_layer: str,
        distance: float,
        output_path: str
    ) -> dict:
        """Create buffer around features"""

        parameters = {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'OUTPUT': output_path
        }

        result = executor.run_algorithm('native:buffer', parameters)
        return result
```

## License

MIT
