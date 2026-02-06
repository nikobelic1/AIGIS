# QGIS Agent Client Demo

LLM-powered agent framework for interacting with QGIS MCP services using natural language.

## Overview

This directory contains a complete demonstration of how to build an intelligent agent that:
- Connects to multiple QGIS MCP services via HTTP SSE
- Understands natural language task descriptions
- Automatically selects and calls the appropriate QGIS tools
- Handles errors and retries failed operations
- Streams real-time progress updates

## Files

- `agent.py` - Main QGISAgent class with full implementation
- `test_agent.py` - Test script demonstrating intelligent tool selection
- `test_direct_call.py` - Example of direct tool calling without LLM
- `data/` - Sample data for testing

## Prerequisites

### 1. Running Services

Before using the agent, start the QGIS MCP services:

```bash
cd services
./run.sh
```

Verify services are running:
```bash
cd services
./status.sh
```

### 2. API Key

Set your OpenAI API key (or compatible API):

```bash
export OPENAI_API_KEY="your-api-key-here"
export OPENAI_API_BASE_URL="https://api.openai.com/v1"  # Optional
```

Or create a `.env` file in the project root:
```bash
OPENAI_API_KEY=your-api-key-here
OPENAI_API_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4-turbo-preview
```

### 3. Install Dependencies

```bash
pip install openai mcp python-dotenv
```

## Quick Start

### Example 1: Interactive Mode

Run the agent with one or more service URLs:

```bash
python client_demo/agent.py http://localhost:32821/sse
```

Or connect to multiple services:

```bash
python client_demo/agent.py \
    http://localhost:32821/sse \
    http://localhost:32822/sse \
    http://localhost:32824/sse
```

Then type natural language commands:
```
📝 Enter your task: Create a 500 meter buffer around the features in my_layer.shp

🤖 Agent received task: Create a 500 meter buffer around the features in my_layer.shp

💭 Agent thinking: I'll use the buffer tool to create a 500 meter buffer...

🔧 Executing: buffer
   Parameters: {
     "INPUT": "my_layer.shp",
     "DISTANCE": 500,
     "OUTPUT": "my_layer_buffered.shp"
   }

✓ Success!
✓ Task completed!
```

### Example 2: Run Test Script

The test script demonstrates intelligent tool selection:

```bash
# Edit test_agent.py to set your input file paths
python client_demo/test_agent.py
```

This will:
1. Connect to specified services
2. Show available tools
3. Execute a test task using natural language
4. Verify the output

### Example 3: Programmatic Usage

```python
import asyncio
from client_demo.agent import QGISAgent

async def main():
    # Create agent
    agent = QGISAgent(
        service_urls=[
            "http://localhost:32821/sse",  # buffer service
            "http://localhost:32822/sse",  # hull-bounds service
        ],
        model="gpt-4-turbo-preview",
        verbose=True
    )

    # Connect to services
    await agent.connect()

    # List available tools
    print(f"Available tools: {len(agent.list_tools())}")

    # Process natural language task
    task = "Create a 1km buffer around points.shp and save to buffered.shp"
    async for update in agent.process_task(task):
        print(update, end='', flush=True)

    # Direct tool execution
    result = await agent.execute_tool('buffer', {
        'INPUT': 'points.shp',
        'DISTANCE': 1000,
        'OUTPUT': 'buffered.shp'
    })
    print(f"Direct call result: {result}")

    # Disconnect
    await agent.disconnect()

asyncio.run(main())
```

## QGISAgent API Reference

### Constructor

```python
QGISAgent(
    service_urls: List[str] | str,
    openai_api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: str = "gpt-4-turbo-preview",
    max_retries: int = 3,
    verbose: bool = True
)
```

**Parameters:**
- `service_urls` - Single URL or list of SSE service URLs to connect to
  - Example: `"http://localhost:32821/sse"`
  - Example: `["http://localhost:32821/sse", "http://localhost:32822/sse"]`
- `openai_api_key` - OpenAI API key (or set `OPENAI_API_KEY` env var)
- `base_url` - API base URL (or set `OPENAI_API_BASE_URL` env var)
- `model` - LLM model to use for task understanding
- `max_retries` - Maximum retry attempts for failed tool calls
- `verbose` - Enable detailed logging output

### Methods

#### `await connect()`
Connect to all specified services.

```python
await agent.connect()
```

Raises `ValueError` if no service URLs provided or `RuntimeError` if all connections fail.

#### `await disconnect()`
Disconnect from all services and clean up resources.

```python
await agent.disconnect()
```

#### `list_tools() -> List[str]`
Get list of all available tool names across all connected services.

```python
tools = agent.list_tools()
print(f"Available tools: {tools}")
```

#### `list_services() -> List[str]`
Get list of connected service identifiers.

```python
services = agent.list_services()
print(f"Connected services: {services}")
```

#### `list_tools_by_service() -> Dict[str, List[str]]`
Get tools grouped by their service.

```python
tools_by_service = agent.list_tools_by_service()
for service, tools in tools_by_service.items():
    print(f"{service}: {len(tools)} tools")
```

#### `get_tool_info(tool_name: str) -> Dict[str, Any]`
Get detailed information about a specific tool.

```python
info = agent.get_tool_info('buffer')
print(f"Description: {info['description']}")
print(f"Service: {info['service_name']}")
print(f"Schema: {info['schema']}")
```

#### `await execute_tool(tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]`
Execute a specific tool directly (without LLM).

```python
result = await agent.execute_tool('buffer', {
    'INPUT': 'input.shp',
    'DISTANCE': 500,
    'OUTPUT': 'output.shp'
})

if result['success']:
    print(f"Output: {result['result']}")
else:
    print(f"Error: {result['error']}")
```

#### `async for update in process_task(task_description: str)`
Process a natural language task using LLM reasoning.

```python
task = "Buffer the features in input.shp by 1000 meters"
async for update in agent.process_task(task):
    print(update, end='', flush=True)
```

This method:
1. Sends the task to the LLM
2. LLM selects appropriate tools
3. Executes selected tools
4. Streams progress updates
5. Returns final results

## Service URLs

Default service ports (when using `services/run.sh`):

```python
service_urls = [
    "http://localhost:32821/sse",  # qgis-vector-geometry-buffer-mcp
    "http://localhost:32822/sse",  # qgis-vector-geometry-hull-bounds-mcp
    "http://localhost:32823/sse",  # qgis-vector-geometry-vertex-mcp
    "http://localhost:32824/sse",  # qgis-vector-analysis-overlay-mcp
    "http://localhost:32825/sse",  # qgis-vector-general-creation-mcp
    "http://localhost:32826/sse",  # qgis-vector-geometry-transform-mcp
    "http://localhost:32827/sse",  # qgis-vector-polygon-line-mcp
    "http://localhost:32828/sse",  # qgis-vector-table-selection-mcp
    "http://localhost:32829/sse",  # qgis-raster-analysis-mcp
    "http://localhost:32830/sse",  # qgis-raster-tools-creation-mcp
    "http://localhost:32831/sse",  # qgis-gdal-raster-mcp
    "http://localhost:32832/sse",  # qgis-gdal-vector-mcp
    "http://localhost:32833/sse",  # qgis-cartography-plots-mcp
    "http://localhost:32834/sse",  # qgis-database-network-mcp
]
```

## Usage Patterns

### Pattern 1: Single Service (Lightweight)

Use when you only need tools from one category:

```python
agent = QGISAgent(
    service_urls="http://localhost:32821/sse"  # Only buffer service
)
```

### Pattern 2: Multiple Services (Comprehensive)

Use when you need diverse capabilities:

```python
agent = QGISAgent(
    service_urls=[
        "http://localhost:32821/sse",  # Buffers
        "http://localhost:32824/sse",  # Analysis
        "http://localhost:32826/sse",  # Transforms
    ]
)
```

### Pattern 3: All Services (Maximum Capability)

Load all 14 services for complete QGIS functionality:

```python
agent = QGISAgent(
    service_urls=[f"http://localhost:{port}/sse" for port in range(32821, 32835)]
)
```

## Tool Name Conflicts

When multiple services provide tools with the same name, the agent automatically handles conflicts by prefixing:

```python
# Original: 'buffer' exists in multiple services
# Becomes:
# - 'buffer' (from first service loaded)
# - 'service_32826__buffer' (from other services)
```

You can still use either name when calling tools directly.

## Error Handling

The agent includes automatic retry logic:

```python
agent = QGISAgent(
    service_urls=[...],
    max_retries=3  # Retry up to 3 times on failure
)
```

Failed operations will be retried with exponential backoff.

## Debugging

Enable verbose mode for detailed logging:

```python
agent = QGISAgent(
    service_urls=[...],
    verbose=True  # Show all operations
)
```

This will show:
- Service connection status
- Available tools
- LLM reasoning process
- Tool execution details
- Results and errors

## Examples by Use Case

### Spatial Analysis

```python
task = """
Analyze the spatial relationship between two layers:
1. Load points.shp and polygons.shp
2. Count how many points fall within each polygon
3. Save the result with counts to output.shp
"""
async for update in agent.process_task(task):
    print(update, end='')
```

### Buffer and Clip

```python
task = """
Create a 1km buffer around roads.shp,
then clip it with boundary.shp,
and save to protected_zone.shp
"""
async for update in agent.process_task(task):
    print(update, end='')
```

### Raster Processing

```python
task = """
Load elevation.tif and calculate slope,
then reproject to EPSG:4326
and save to slope_wgs84.tif
"""
async for update in agent.process_task(task):
    print(update, end='')
```

## Testing

### Unit Testing

Test individual methods:

```python
async def test_connection():
    agent = QGISAgent(service_urls="http://localhost:32821/sse")
    await agent.connect()
    assert len(agent.list_tools()) > 0
    await agent.disconnect()
```

### Integration Testing

Test complete workflows:

```python
async def test_workflow():
    agent = QGISAgent(service_urls=[...])
    await agent.connect()

    # Create buffer
    result1 = await agent.execute_tool('buffer', {...})
    assert result1['success']

    # Use buffer output as input for next operation
    result2 = await agent.execute_tool('clip', {
        'INPUT': result1['result']['OUTPUT'],
        ...
    })
    assert result2['success']

    await agent.disconnect()
```

## Performance Considerations

### Service Selection

- Connect only to services you need
- More services = more tools to choose from = slower LLM response
- Typical: 2-4 services is optimal for most use cases

### Model Selection

```python
# Fast but less capable
agent = QGISAgent(model="gpt-3.5-turbo", ...)

# Slower but more capable
agent = QGISAgent(model="gpt-4-turbo-preview", ...)

# Alternative providers
agent = QGISAgent(
    model="deepseek-v3",
    base_url="https://api.deepseek.com/v1",
    ...
)
```

## Troubleshooting

### Can't Connect to Services

```python
# Check if services are running
# cd services && ./status.sh

# Try connecting with explicit error handling
try:
    await agent.connect()
except ValueError as e:
    print(f"Connection error: {e}")
    # Check service URLs and ensure services are running
```

### Tool Not Found

```python
# List available tools
print(agent.list_tools())

# Check if tool exists in connected services
tools_by_service = agent.list_tools_by_service()
for service, tools in tools_by_service.items():
    if 'desired_tool' in tools:
        print(f"Found in {service}")
```

### LLM Not Calling Tools

Enable verbose mode to see what the LLM is thinking:

```python
agent = QGISAgent(verbose=True, ...)

# The verbose output will show:
# - LLM's reasoning
# - Whether it identified available tools
# - Why it chose (or didn't choose) specific tools
```

## Advanced Usage

### Custom System Prompt

Modify the agent's behavior by customizing the system prompt in `agent.py`:

```python
system_prompt = """You are a GIS expert specializing in transportation analysis.
Focus on road network operations and routing algorithms..."""
```

### Streaming Progress

Process updates in real-time:

```python
async for update in agent.process_task(task):
    if "Error" in update:
        # Handle errors specially
        log_error(update)
    elif "Success" in update:
        # Update progress bar
        update_progress()
    print(update, end='', flush=True)
```

### Context Preservation

The agent maintains conversation history for multi-turn interactions:

```python
await agent.process_task("Create a buffer of 1km around points.shp")
# Later, you can refer to previous operations:
await agent.process_task("Now clip that buffer with boundary.shp")
```

## Contributing

Improvements to the client demo are welcome:

1. Add new example scripts
2. Improve error handling
3. Add progress visualization
4. Create domain-specific agent subclasses
5. Add caching for repeated operations

## License

MIT License - See LICENSE file for details

## Related Documentation

- [Main README](../README.md) - Project overview
- [Service Management](../services/README.md) - Managing services
- [Development Guide](../documentation/DEVELOPMENT.md) - Extending the framework
- [Project Architecture](../documentation/PROJECT_TRANSFORMATION.md) - Design decisions
