# Shared QGIS Execution Code

This directory contains code shared across all QGIS MCP services to provide a consistent interface for executing QGIS processing algorithms.

## Overview

The shared code architecture allows all 14 services to:
- Execute QGIS algorithms in isolated subprocess
- Handle QGIS environment initialization
- Provide consistent error handling
- Minimize code duplication
- Maintain separation from QGIS Python environment

## Files

### executor.py

The main executor class that provides a clean interface for running QGIS algorithms from FastMCP services.

**Key Features:**
- Subprocess-based execution for isolation
- JSON serialization of parameters and results
- Automatic QGIS environment setup
- Error handling and logging
- Support for all QGIS algorithm types (native, gdal, etc.)

**Usage in Services:**

```python
from executor import QGISExecutor

# Create executor instance
executor = QGISExecutor()

# Run a QGIS algorithm
result = executor.run_algorithm(
    'native:buffer',
    {
        'INPUT': '/path/to/input.shp',
        'DISTANCE': 1000,
        'OUTPUT': '/path/to/output.shp'
    }
)

# Result contains output paths and any other algorithm outputs
print(result['OUTPUT'])  # '/path/to/output.shp'
```

### qgis_runner.py

The script that runs inside the QGIS Python environment to actually execute algorithms.

**Key Features:**
- Initializes QGIS application
- Loads processing framework
- Executes algorithm with given parameters
- Returns results as JSON
- Proper cleanup and shutdown

**Note:** This file is not imported directly by services. It's executed as a subprocess by `executor.py`.

## Architecture

```
Service (FastMCP)
    ↓
executor.py (QGISExecutor)
    ↓ subprocess.run()
qgis_runner.py (QGIS Python)
    ↓
QGIS Processing Framework
    ↓
QGIS Core / GDAL / Other backends
```

## QGISExecutor Class Reference

### Constructor

```python
QGISExecutor(
    qgis_python_path: Optional[str] = None,
    qgis_prefix_path: Optional[str] = None
)
```

**Parameters:**
- `qgis_python_path` - Path to QGIS Python interpreter (defaults to system python3)
- `qgis_prefix_path` - QGIS installation prefix path (defaults to `/usr`)

The constructor reads from environment variables if parameters not provided:
- `QGIS_PYTHON_PATH` - Path to QGIS Python
- `QGIS_PREFIX_PATH` - QGIS installation prefix

### Methods

#### `run_algorithm(algorithm_id: str, parameters: Dict[str, Any]) -> Dict[str, Any]`

Execute a QGIS processing algorithm.

**Parameters:**
- `algorithm_id` - QGIS algorithm ID (e.g., `'native:buffer'`, `'gdal:cliprasterbyextent'`)
- `parameters` - Dictionary of algorithm parameters

**Returns:**
- Dictionary containing algorithm outputs

**Raises:**
- `RuntimeError` - If algorithm execution fails

**Example:**

```python
result = executor.run_algorithm('native:buffer', {
    'INPUT': 'input.shp',
    'DISTANCE': 500,
    'SEGMENTS': 5,
    'END_CAP_STYLE': 0,
    'JOIN_STYLE': 0,
    'MITER_LIMIT': 2,
    'DISSOLVE': False,
    'OUTPUT': 'output.shp'
})
```

## Usage Patterns

### Pattern 1: Simple Tool Execution

```python
@mcp.tool()
def buffer(input_layer: str, distance: float, output: str) -> dict:
    """Create buffer around features"""
    result = executor.run_algorithm('native:buffer', {
        'INPUT': input_layer,
        'DISTANCE': distance,
        'OUTPUT': output
    })
    return {
        "output": result.get('OUTPUT'),
        "status": "success"
    }
```

### Pattern 2: Tool with Optional Parameters

```python
@mcp.tool()
def buffer_advanced(
    input_layer: str,
    distance: float,
    output: str,
    segments: int = 5,
    dissolve: bool = False
) -> dict:
    """Create buffer with advanced options"""
    params = {
        'INPUT': input_layer,
        'DISTANCE': distance,
        'OUTPUT': output
    }

    # Add optional parameters
    if segments != 5:
        params['SEGMENTS'] = segments
    if dissolve:
        params['DISSOLVE'] = True

    result = executor.run_algorithm('native:buffer', params)
    return {
        "output": result.get('OUTPUT'),
        "status": "success"
    }
```

### Pattern 3: Error Handling

```python
@mcp.tool()
def safe_buffer(input_layer: str, distance: float, output: str) -> dict:
    """Create buffer with error handling"""
    try:
        result = executor.run_algorithm('native:buffer', {
            'INPUT': input_layer,
            'DISTANCE': distance,
            'OUTPUT': output
        })
        return {
            "output": result.get('OUTPUT'),
            "status": "success",
            "error": None
        }
    except RuntimeError as e:
        return {
            "output": None,
            "status": "failed",
            "error": str(e)
        }
```

### Pattern 4: Multiple Outputs

Some algorithms produce multiple outputs:

```python
@mcp.tool()
def split_features(input_layer: str, output_dir: str) -> dict:
    """Split features into separate files"""
    result = executor.run_algorithm('native:splitfeatures', {
        'INPUT': input_layer,
        'OUTPUT': output_dir
    })

    return {
        "output_directory": result.get('OUTPUT'),
        "feature_count": result.get('FEATURE_COUNT', 0),
        "status": "success"
    }
```

## Configuration

### Environment Variables

Set these in `.env` file at project root or service level:

```bash
# Path to QGIS Python interpreter
QGIS_PYTHON_PATH=/usr/bin/python3

# QGIS installation prefix
QGIS_PREFIX_PATH=/usr

# Optional: Custom paths
# QGIS_PYTHON_PATH=/Applications/QGIS.app/Contents/MacOS/bin/python3
# QGIS_PREFIX_PATH=/Applications/QGIS.app/Contents/MacOS
```

### Service Integration

All services import and use the executor:

```python
# In service's server.py
import sys
from pathlib import Path

# Add shared directory to path
shared_dir = Path(__file__).parent.parent.parent.parent.parent / "shared"
sys.path.insert(0, str(shared_dir))

from executor import QGISExecutor
from fastmcp import FastMCP

# Create instances
mcp = FastMCP("Service Name")
executor = QGISExecutor()

# Use in tool registration
from .tools import register_tools
register_tools(mcp, executor)
```

## Algorithm Parameter Types

### Common Parameter Types

QGIS algorithms use various parameter types:

| Type | Python Type | Example |
|------|-------------|---------|
| INPUT | str | `'/path/to/input.shp'` |
| OUTPUT | str | `'/path/to/output.shp'` |
| DISTANCE | float | `1000.0` |
| FIELD | str | `'population'` |
| FIELD_TYPE | int | `0` (Integer), `1` (Float), `2` (String) |
| CRS | str | `'EPSG:4326'` |
| EXTENT | str | `'xmin,xmax,ymin,ymax'` |
| ENUM | int | `0`, `1`, `2` (for dropdown selections) |

### Vector Layer Inputs

```python
# File path
'INPUT': '/path/to/layer.shp'

# Or memory layer
'INPUT': 'memory:layer'

# Or layer URI
'INPUT': 'postgresql://dbname=gis table="public"."roads"'
```

### Raster Layer Inputs

```python
# File path
'INPUT': '/path/to/raster.tif'

# Or virtual raster
'INPUT': '/path/to/vrt.vrt'
```

### Output Parameters

```python
# File output
'OUTPUT': '/path/to/output.shp'

# Memory output (temporary)
'OUTPUT': 'memory:'

# Algorithm creates temp file
'OUTPUT': 'TEMPORARY_OUTPUT'
```

## Error Handling

### Common Errors

1. **Algorithm Not Found**
```python
RuntimeError: Algorithm 'native:notexist' not found
```
- Check algorithm ID spelling
- Verify algorithm is available in your QGIS version

2. **Missing Required Parameter**
```python
RuntimeError: Missing required parameter: INPUT
```
- Add all required parameters to the dictionary

3. **Invalid Parameter Value**
```python
RuntimeError: Invalid value for parameter DISTANCE
```
- Check parameter type and range
- Verify file paths exist

4. **QGIS Not Found**
```python
RuntimeError: QGIS Python not found at /usr/bin/python3
```
- Check QGIS_PYTHON_PATH is correct
- Verify QGIS is properly installed

### Debugging

Enable verbose logging in qgis_runner.py:

```python
# In qgis_runner.py, uncomment debug statements
print(f"Running algorithm: {algorithm_id}", file=sys.stderr)
print(f"Parameters: {parameters}", file=sys.stderr)
```

Check service logs:
```bash
tail -f services/logs/<service-name>.log
```

## Performance Considerations

### Subprocess Overhead

Each algorithm execution spawns a new QGIS process:
- Startup time: ~1-3 seconds per execution
- Memory usage: ~100-300 MB per process
- Good isolation but slower for batch operations

### Optimization Strategies

1. **Batch Operations**
   - Group multiple operations when possible
   - Use algorithms that support batch input

2. **Memory Layers**
   - Use `memory:` outputs for intermediate results
   - Reduces disk I/O

3. **Persistent Process** (Future Enhancement)
   - Keep QGIS process alive between requests
   - Requires more complex IPC

## Testing

### Unit Testing Executor

```python
import unittest
from executor import QGISExecutor

class TestExecutor(unittest.TestCase):
    def setUp(self):
        self.executor = QGISExecutor()

    def test_buffer(self):
        result = self.executor.run_algorithm('native:buffer', {
            'INPUT': 'test_data/input.shp',
            'DISTANCE': 100,
            'OUTPUT': 'memory:'
        })
        self.assertIn('OUTPUT', result)

    def test_invalid_algorithm(self):
        with self.assertRaises(RuntimeError):
            self.executor.run_algorithm('invalid:algorithm', {})
```

### Integration Testing

Test executor with actual QGIS algorithms:

```bash
# Run from project root
python -c "
from shared.executor import QGISExecutor
executor = QGISExecutor()
result = executor.run_algorithm('native:buffer', {
    'INPUT': 'test.shp',
    'DISTANCE': 1000,
    'OUTPUT': 'memory:'
})
print('Success:', result)
"
```

## Maintenance

### Updating for New QGIS Versions

The executor should work with QGIS 3.22+. For new versions:

1. Test with new QGIS version
2. Check for algorithm ID changes
3. Update parameter handling if needed
4. Test all services

### Adding Features

To add new executor features:

1. Modify `executor.py` with new functionality
2. Test with multiple services
3. Update this documentation
4. Update DEVELOPMENT.md

## Troubleshooting

### QGIS Won't Initialize

**Problem:** `QgsApplication` fails to initialize

**Solutions:**
- Verify QGIS_PREFIX_PATH is correct
- Check QGIS installation integrity
- Try absolute path to QGIS Python

### Algorithm Execution Hangs

**Problem:** Subprocess never returns

**Solutions:**
- Check input file permissions
- Verify sufficient disk space
- Look for infinite loops in algorithm
- Add timeout to subprocess.run()

### Unicode/Path Issues

**Problem:** Errors with non-ASCII paths

**Solutions:**
- Use UTF-8 encoding
- Avoid special characters in paths
- Use absolute paths

## Contributing

Improvements to shared code are welcome:

1. Maintain backward compatibility
2. Test with all 14 services
3. Document all changes
4. Update type hints
5. Add unit tests

## Related Documentation

- [Main README](../README.md) - Project overview
- [DEVELOPMENT.md](../documentation/DEVELOPMENT.md) - Development guide
- [Service READMEs](../services/) - Individual service docs

## License

MIT License - See LICENSE file for details
