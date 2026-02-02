# QGIS Vector Table & Selection

Table operations and selection tools

## Overview

- **Tool Count**: 27
- **Priority**: ⭐⭐⭐ High
- **Categories**: vectortable, vectorselection, vectortiles

## Installation

```bash
cd qgis-vector-table-selection-mcp
uv pip install -e .
```

## Usage

```bash
qgis-vector-table-selection-mcp
```

Or with Python:

```python
from qgis_vector_table_selection_mcp.server import main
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

See documentation for full list of tools in categories:
- vectortable
- vectorselection
- vectortiles

## Development

### Project Structure

```
qgis-vector-table-selection-mcp/
├── src/
│   └── qgis_vector_table_selection_mcp/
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
