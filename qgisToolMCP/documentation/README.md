# QGIS MCP Services - Documentation

Welcome to the QGIS MCP Services documentation hub. This directory contains comprehensive guides for users, developers, and contributors.

## Documentation Index

### For Users

- **[Main README](../README.md)** - Start here! Project overview, quick start, and usage examples
- **[Client Demo Guide](../client_demo/README.md)** - How to use the LLM-powered agent for natural language QGIS operations
- **[Service Management](../services/README.md)** - Starting, stopping, and managing the 14 MCP services

### For Developers

- **[Development Guide](DEVELOPMENT.md)** - Complete guide for implementing new tools and services
- **[Project Architecture](PROJECT_TRANSFORMATION.md)** - System design, architecture decisions, and transformation history
- **[Shared Code Documentation](../shared/README.md)** - Understanding the shared executor framework

### Planning Documents

- **[MCP Splitting Plan v2](MCP_SPLITTING_PLAN_v2.md)** - Original plan for splitting services (reference)

## Quick Navigation

### I want to...

#### Use the System

- **Run the agent** → [Quick Start Guide](../README.md#quick-start)
- **Connect to services** → [Client Demo](../client_demo/README.md)
- **Manage services** → [Service Management](../services/README.md)
- **Troubleshoot issues** → [Main README - Troubleshooting](../README.md#troubleshooting)

#### Develop

- **Add a new tool** → [Development Guide - Adding Tools](DEVELOPMENT.md#implementing-new-tools)
- **Create a service** → [Development Guide - New Services](DEVELOPMENT.md#implementing-new-services)
- **Understand architecture** → [Project Architecture](PROJECT_TRANSFORMATION.md)
- **Use shared code** → [Shared Code Guide](../shared/README.md)

#### Learn

- **System architecture** → [Project Architecture](PROJECT_TRANSFORMATION.md#architecture-overview)
- **Service structure** → [Project Architecture - Service Structure](PROJECT_TRANSFORMATION.md#service-structure)
- **Tool patterns** → [Development Guide - Tool Templates](DEVELOPMENT.md#tool-implementation-templates)
- **Best practices** → [Development Guide](DEVELOPMENT.md)

## Project Overview

### What is QGIS MCP Services?

A modular framework for building LLM-powered geospatial processing agents using QGIS:

- **14 independent MCP services** - Each with 9-47 specialized QGIS tools
- **333 tools total** - Complete QGIS processing toolkit
- **HTTP SSE communication** - Web-standard protocol for all services
- **LLM-powered agent** - Natural language to QGIS operations
- **Production-ready** - Background services with management scripts

### Architecture

```
┌─────────────────────────────────────────────────┐
│          LLM-Powered QGIS Agent                 │
│      (Natural Language → Tool Selection)        │
│              (client_demo/agent.py)             │
└─────────────────┬───────────────────────────────┘
                  │ HTTP SSE
    ┌─────────────┴──────────────┐
    │   14 Independent Services   │
    │  (services/qgis-*-mcp/)     │
    ├─────────────────────────────┤
    │ Each service runs on its    │
    │ own port (32821-32834)      │
    └─────────────┬───────────────┘
                  │
         QGIS Processing Engine
          (via shared executor)
```

## Service Catalog

### Vector Geometry Services (81 tools)

1. **qgis-vector-geometry-buffer-mcp** (Port 32821) - 10 tools
   - Buffer, offset, and wedge operations
   - [Service README](../services/qgis-vector-geometry-buffer-mcp/README.md)

2. **qgis-vector-geometry-hull-bounds-mcp** (Port 32822) - 18 tools
   - Convex hulls, bounding boxes, envelopes
   - [Service README](../services/qgis-vector-geometry-hull-bounds-mcp/README.md)

3. **qgis-vector-geometry-vertex-mcp** (Port 32823) - 19 tools
   - Vertex manipulation, extraction, densification
   - [Service README](../services/qgis-vector-geometry-vertex-mcp/README.md)

4. **qgis-vector-geometry-transform-mcp** (Port 32826) - 34 tools
   - Transformations, simplification, smoothing
   - [Service README](../services/qgis-vector-geometry-transform-mcp/README.md)

### Vector Operations Services (142 tools)

5. **qgis-vector-analysis-overlay-mcp** (Port 32824) - 24 tools
   - Spatial analysis, clustering, distance operations
   - [Service README](../services/qgis-vector-analysis-overlay-mcp/README.md)

6. **qgis-vector-general-creation-mcp** (Port 32825) - 47 tools
   - Feature creation, grids, points, polygons
   - [Service README](../services/qgis-vector-general-creation-mcp/README.md)

7. **qgis-vector-polygon-line-mcp** (Port 32827) - 27 tools
   - Polygon and line operations
   - [Service README](../services/qgis-vector-polygon-line-mcp/README.md)

8. **qgis-vector-table-selection-mcp** (Port 32828) - 44 tools
   - Attribute operations, selection, queries
   - [Service README](../services/qgis-vector-table-selection-mcp/README.md)

### Raster Services (38 tools)

9. **qgis-raster-analysis-mcp** (Port 32829) - 20 tools
   - Raster analysis, statistics, terrain
   - [Service README](../services/qgis-raster-analysis-mcp/README.md)

10. **qgis-raster-tools-creation-mcp** (Port 32830) - 18 tools
    - Raster creation, conversion, resampling
    - [Service README](../services/qgis-raster-tools-creation-mcp/README.md)

### GDAL Services (49 tools)

11. **qgis-gdal-raster-mcp** (Port 32831) - 28 tools
    - GDAL raster processing, warping, conversion
    - [Service README](../services/qgis-gdal-raster-mcp/README.md)

12. **qgis-gdal-vector-mcp** (Port 32832) - 21 tools
    - GDAL vector operations, format conversion
    - [Service README](../services/qgis-gdal-vector-mcp/README.md)

### Specialized Services (23 tools)

13. **qgis-cartography-plots-mcp** (Port 32833) - 9 tools
    - Cartography, map production, plotting
    - [Service README](../services/qgis-cartography-plots-mcp/README.md)

14. **qgis-database-network-mcp** (Port 32834) - 14 tools
    - Database operations, network analysis
    - [Service README](../services/qgis-database-network-mcp/README.md)

## Documentation by Role

### End Users

If you want to use QGIS MCP services for geospatial processing:

1. **Setup** - [Quick Start Guide](../README.md#quick-start)
2. **Usage** - [Client Demo Examples](../client_demo/README.md#usage-examples)
3. **Services** - [Service Management](../services/README.md)
4. **Troubleshooting** - [Common Issues](../README.md#troubleshooting)

### Developers

If you want to extend or customize the framework:

1. **Environment Setup** - [Development Guide - Setup](DEVELOPMENT.md#environment-setup)
2. **Adding Tools** - [Development Guide - New Tools](DEVELOPMENT.md#implementing-new-tools)
3. **Architecture** - [Project Architecture](PROJECT_TRANSFORMATION.md)
4. **Shared Code** - [Shared Code Guide](../shared/README.md)

### Contributors

If you want to contribute to the project:

1. **Architecture Overview** - [Project Architecture](PROJECT_TRANSFORMATION.md)
2. **Development Workflow** - [Development Guide - Workflow](DEVELOPMENT.md#development-workflow)
3. **Code Patterns** - [Development Guide - Templates](DEVELOPMENT.md#tool-implementation-templates)
4. **Testing** - [Development Guide - Testing](DEVELOPMENT.md#testing-services)

## Key Concepts

### Services

Independent MCP servers that expose QGIS tools:
- Each service runs on its own port
- Services can be started/stopped independently
- Use HTTP SSE for communication
- Share common executor code

### Tools

Individual QGIS processing operations exposed via MCP:
- Each tool wraps a QGIS algorithm
- Tools accept parameters and return results
- Tools are registered via FastMCP decorators
- 333 tools total across all services

### Agent

LLM-powered client that uses services:
- Connects to one or more services
- Understands natural language tasks
- Automatically selects appropriate tools
- Streams progress updates

### Executor

Shared code for running QGIS algorithms:
- Subprocess-based execution
- Handles QGIS environment setup
- JSON serialization of parameters
- Used by all services

## Common Workflows

### Workflow 1: Using Existing Tools

```
1. Start services (services/run.sh)
2. Create agent (client_demo/agent.py)
3. Connect to services
4. Execute tools or process natural language tasks
```

See: [Client Demo Guide](../client_demo/README.md)

### Workflow 2: Adding Tools to Service

```
1. Choose service to extend
2. Create tool implementation
3. Register tool
4. Test
5. Restart service
```

See: [Development Guide - Adding Tools](DEVELOPMENT.md#implementing-new-tools)

### Workflow 3: Creating New Service

```
1. Generate service structure
2. Implement tools following patterns
3. Add to service management scripts
4. Test standalone
5. Integrate with agent
```

See: [Development Guide - New Services](DEVELOPMENT.md#implementing-new-services)

## Documentation Standards

When contributing documentation:

1. **Keep it current** - Update docs with code changes
2. **Be specific** - Provide concrete examples
3. **Link related docs** - Help readers navigate
4. **Use consistent format** - Follow existing patterns
5. **Include code samples** - Show, don't just tell

## Getting Help

### Resources

- **Documentation** - You're in it!
- **Examples** - [client_demo/](../client_demo/)
- **Service Code** - [services/](../services/)
- **Issue Tracker** - (Link to your repo's issues)

### Common Questions

**Q: How do I start the services?**
A: See [Service Management - Starting Services](../services/README.md#start-all-services)

**Q: How do I add a new tool?**
A: See [Development Guide - Implementing Tools](DEVELOPMENT.md#implementing-new-tools)

**Q: How does the executor work?**
A: See [Shared Code Documentation](../shared/README.md)

**Q: Can I use a different LLM?**
A: Yes! See [Client Demo - Model Selection](../client_demo/README.md#qgisagent-api-reference)

**Q: How do I deploy to production?**
A: See [Project Architecture - Deployment](PROJECT_TRANSFORMATION.md#deployment-considerations)

## Version History

### Current Version (January 2026)

- ✅ All 14 services implemented
- ✅ 333 tools operational
- ✅ HTTP SSE communication
- ✅ LLM-powered agent
- ✅ Service management scripts
- ✅ Complete documentation

### Previous Versions

- Initial monolithic service (deprecated)
- See [Project Architecture](PROJECT_TRANSFORMATION.md) for full history

## Contributing to Documentation

To improve documentation:

1. **Identify gap** - What's missing or unclear?
2. **Write content** - Follow existing patterns
3. **Add examples** - Code samples help
4. **Update index** - Link from this page
5. **Test links** - Ensure all links work

## License

MIT License - See [LICENSE](../LICENSE) for details

## Acknowledgments

- Built on [FastMCP](https://github.com/jlowin/fastmcp)
- Uses [QGIS](https://qgis.org) processing framework
- Powered by [Model Context Protocol (MCP)](https://modelcontextprotocol.io)

---

**Last Updated: January 2026**

**Status: Complete and Production Ready**

For questions or issues, please refer to the relevant documentation section above or consult the specific guide for your use case.
