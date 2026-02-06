"""
Advanced Example: Integrate QGIS MCP Service with LLM-powered Agent (HTTP SSE Mode)

This example demonstrates a real AI Agent that uses OpenAI's GPT models
to understand natural language tasks and intelligently use QGIS tools via HTTP SSE.

Requirements:
    pip install openai mcp

Usage:
    export OPENAI_API_KEY="your-api-key"

    # First, start the MCP services using:
    bash services/start.sh

    # Then run the agent (from project root):
    python client_demo/agent.py

Example (Single Service):
    agent = QGISAgent(
        service_urls="http://localhost:32825/sse"
    )

Example (Multiple Services):
    agent = QGISAgent(
        service_urls=[
            "http://localhost:32825/sse",  # qgis-vector-general-creation-mcp
            "http://localhost:32824/sse",  # qgis-vector-analysis-overlay-mcp
            "http://localhost:32821/sse"   # qgis-vector-geometry-buffer-mcp
        ]
    )
"""

import asyncio
import json
import os
import sys
from typing import Dict, Any, List, Optional, AsyncIterator
from contextlib import AsyncExitStack
from openai import AsyncOpenAI
from dotenv import load_dotenv

from mcp import ClientSession
from mcp.client.sse import sse_client



class QGISAgent:
    """LLM-powered Agent that uses QGIS MCP services as tools via HTTP SSE"""

    def __init__(
        self,
        service_urls: Optional[List[str] | str] = None,
        openai_api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "qwen3-max",
        max_retries: int = 3,
        verbose: bool = True
    ):
        """
        Initialize agent with QGIS MCP service(s) and OpenAI LLM

        Args:
            service_urls: Single service URL or list of service URLs.
                Example (single): 'http://localhost:32825/sse'
                Example (multiple): [
                    'http://localhost:32825/sse',  # qgis-vector-general-creation-mcp
                    'http://localhost:32824/sse'   # qgis-vector-analysis-overlay-mcp
                ]
                If not provided, will be read from command line args
            openai_api_key: OpenAI API key (or set OPENAI_API_KEY env var)
            base_url: OpenAI API base URL (or set OPENAI_API_BASE_URL env var)
            model: OpenAI model to use (default: gpt-4-turbo-preview)
            max_retries: Maximum number of retries for failed tool calls
            verbose: Whether to print detailed execution logs
        """
        # Normalize to list
        if service_urls is None:
            self.service_urls = []
        elif isinstance(service_urls, str):
            self.service_urls = [service_urls]
        else:
            self.service_urls = service_urls

        # Store multiple sessions - one per service
        self.exit_stack = AsyncExitStack()
        self.sessions: Dict[str, ClientSession] = {}  # service_name -> session
        self.available_tools: Dict[str, Dict[str, Any]] = {}  # tool_name -> tool_info (including service_name)

        # Initialize OpenAI client
        api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        api_base_url = base_url or os.getenv("OPENAI_API_BASE_URL")
        if not api_key:
            raise ValueError("OpenAI API key must be provided or set in OPENAI_API_KEY env var")
        self.openai_client = AsyncOpenAI(api_key=api_key, base_url=api_base_url)
        self.model = model

        # Configuration
        self.max_retries = max_retries
        self.verbose = verbose

        # Conversation history for context
        self.conversation_history: List[Dict[str, Any]] = []

    async def connect(self):
        """Connect to all QGIS MCP services via HTTP SSE"""
        if not self.service_urls:
            raise ValueError(
                "No service URLs provided. Please provide URLs when creating QGISAgent "
                "or pass them as command line arguments."
            )

        total_tools = 0

        # Connect to each service
        for service_url in self.service_urls:
            try:
                # Extract service identifier from URL (use port as identifier)
                # For example: http://localhost:32825 -> service_32825
                from urllib.parse import urlparse
                parsed = urlparse(service_url)
                service_name = f"service_{parsed.port}" if parsed.port else service_url.replace(':', '_').replace('/', '_')

                if self.verbose:
                    print(f"📡 Connecting to {service_url}...")

                # Create SSE transport
                sse_transport = await self.exit_stack.enter_async_context(sse_client(service_url))
                read, write = sse_transport

                # Create session
                session = await self.exit_stack.enter_async_context(ClientSession(read, write))

                # Initialize session
                await session.initialize()

                # Store session
                self.sessions[service_name] = session

                # Cache available tools from this service
                response = await session.list_tools()
                service_tool_count = 0

                for tool in response.tools:
                    # Check for tool name conflicts
                    if tool.name in self.available_tools:
                        # Tool name collision - add service prefix
                        prefixed_name = f"{service_name}__{tool.name}"
                        if self.verbose:
                            print(f"⚠ Tool name conflict: '{tool.name}' exists in multiple services, using '{prefixed_name}'")
                        tool_name = prefixed_name
                    else:
                        tool_name = tool.name

                    self.available_tools[tool_name] = {
                        "description": tool.description,
                        "schema": tool.inputSchema,
                        "mcp_tool": tool,
                        "service_name": service_name,
                        "original_name": tool.name  # Store original name for execution
                    }
                    service_tool_count += 1

                total_tools += service_tool_count

                if self.verbose:
                    print(f"✓ Connected to {service_name} ({service_url})")
                    print(f"  Loaded {service_tool_count} tools from this service")

            except Exception as e:
                print(f"✗ Failed to connect to {service_url}: {str(e)}")
                continue

        if not self.sessions:
            raise RuntimeError("Failed to connect to any services")

        if self.verbose:
            print(f"\n✓ Total: {len(self.sessions)} services connected")
            print(f"✓ Total: {total_tools} tools available")

    async def disconnect(self):
        """Disconnect from all services"""
        await self.exit_stack.aclose()
        self.sessions.clear()
        self.available_tools.clear()

    def list_tools(self) -> List[str]:
        """Get list of available tool names"""
        return list(self.available_tools.keys())

    def list_services(self) -> List[str]:
        """Get list of connected service names"""
        return list(self.sessions.keys())

    def list_tools_by_service(self) -> Dict[str, List[str]]:
        """Get tools grouped by service"""
        services_tools = {}
        for tool_name, tool_info in self.available_tools.items():
            service_name = tool_info["service_name"]
            if service_name not in services_tools:
                services_tools[service_name] = []
            services_tools[service_name].append(tool_name)
        return services_tools

    def get_tool_info(self, tool_name: str) -> Dict[str, Any]:
        """Get information about a specific tool"""
        return self.available_tools.get(tool_name, {})

    def _convert_tools_to_openai_format(self) -> List[Dict[str, Any]]:
        """Convert MCP tools to OpenAI function calling format"""
        openai_tools = []
        for tool_name, tool_info in self.available_tools.items():
            openai_tools.append({
                "type": "function",
                "function": {
                    "name": tool_name,
                    "description": tool_info["description"],
                    "parameters": tool_info["schema"]
                }
            })
        return openai_tools

    async def execute_tool(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
        retry_count: int = 0
    ) -> Dict[str, Any]:
        """
        Execute a QGIS tool with retry logic

        Args:
            tool_name: Name of the tool to execute
            parameters: Tool parameters
            retry_count: Current retry attempt

        Returns:
            Tool execution result with status
        """
        if tool_name not in self.available_tools:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not available",
                "result": None
            }

        try:
            tool_info = self.available_tools[tool_name]
            service_name = tool_info["service_name"]
            original_tool_name = tool_info["original_name"]
            session = self.sessions[service_name]

            if self.verbose:
                print(f"\n🔧 Executing: {tool_name}")
                if tool_name != original_tool_name:
                    print(f"   Service: {service_name}")
                print(f"   Parameters: {json.dumps(parameters, indent=2)}")

            # Call the tool using the original name (without prefix)
            result = await session.call_tool(original_tool_name, parameters)

            if self.verbose:
                print(f"✓ Success!")

            return {
                "success": True,
                "error": None,
                "result": result
            }

        except Exception as e:
            error_msg = str(e)

            if self.verbose:
                print(f"✗ Error: {error_msg}")

            # Retry logic
            if retry_count < self.max_retries:
                if self.verbose:
                    print(f"↻ Retrying ({retry_count + 1}/{self.max_retries})...")
                return await self.execute_tool(tool_name, parameters, retry_count + 1)

            return {
                "success": False,
                "error": error_msg,
                "result": None
            }

    async def process_task(self, task_description: str) -> AsyncIterator[str]:
        """
        Process a high-level task using LLM reasoning and available tools

        This method streams the agent's thinking process and actions in real-time.

        Args:
            task_description: Natural language task description

        Yields:
            Status updates as the agent processes the task
        """
        if self.verbose:
            yield f"\n🤖 Agent received task: {task_description}\n"

        # Initialize conversation with system prompt
        system_prompt = f"""You are an intelligent QGIS automation agent. You have access to {len(self.available_tools)} QGIS tools through function calling.

Your job is to:
1. Understand the user's task description
2. Determine which QGIS tools are needed
3. Call the appropriate tools with correct parameters
4. Handle any errors and retry if needed
5. Provide clear feedback about what you're doing

Available tools: {', '.join(self.list_tools())}

When you need to use a tool, call it using function calling. Always explain your reasoning before calling tools."""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": task_description}
        ]

        tools = self._convert_tools_to_openai_format()

        if self.verbose:
            yield f"\n[DEBUG] Converted {len(tools)} tools to OpenAI format\n"
            if tools:
                yield f"[DEBUG] First tool example: {tools[0]['function']['name']}\n"

        max_iterations = 10  # Prevent infinite loops
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            try:
                # Call OpenAI with function calling
                response = await self.openai_client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=tools,
                    tool_choice="auto",
                    stream=False  # We'll handle streaming at a higher level
                )

                assistant_message = response.choices[0].message

                # Debug: Check if tool_calls exist
                if self.verbose:
                    has_tool_calls = hasattr(assistant_message, 'tool_calls') and assistant_message.tool_calls
                    yield f"\n[DEBUG] Has tool_calls: {has_tool_calls}\n"
                    if has_tool_calls:
                        yield f"[DEBUG] Number of tool_calls: {len(assistant_message.tool_calls)}\n"

                # Stream assistant's thinking
                if assistant_message.content:
                    yield f"\n💭 Agent thinking: {assistant_message.content}\n"

                # Check if agent wants to use tools
                if assistant_message.tool_calls:
                    # Add assistant message to conversation
                    messages.append({
                        "role": "assistant",
                        "content": assistant_message.content,
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments
                                }
                            }
                            for tc in assistant_message.tool_calls
                        ]
                    })

                    # Execute each tool call
                    for tool_call in assistant_message.tool_calls:
                        function_name = tool_call.function.name
                        function_args = json.loads(tool_call.function.arguments)

                        # Execute tool
                        result = await self.execute_tool(function_name, function_args)

                        # Add tool result to conversation
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(result)
                        })

                        # Stream result to user
                        if result["success"]:
                            yield f"✓ Tool executed successfully\n"
                        else:
                            yield f"✗ Tool failed: {result['error']}\n"

                    # Continue conversation loop to let agent process results
                    continue

                # No more tool calls, agent is done
                if assistant_message.content:
                    yield f"\n✓ Task completed!\n"
                break

            except Exception as e:
                yield f"\n✗ Error in agent loop: {str(e)}\n"
                break

        if iteration >= max_iterations:
            yield f"\n⚠ Agent reached maximum iterations ({max_iterations})\n"


async def main():
    """Example usage of LLM-powered QGISAgent with HTTP SSE"""
    load_dotenv()

    # Check if API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        print("\nPlease set it using:")
        print("  export OPENAI_API_KEY='your-api-key-here'")
        return

    # Parse command line arguments for service URLs
    service_urls = []
    if len(sys.argv) > 1:
        service_urls = sys.argv[1:]
    else:
        # Default to some common ports if no args provided
        print("ℹ No service URLs provided via command line.")
        print("Usage: python agent.py <url1> <url2> ...")
        print("\nExample:")
        print("  python client_demo/agent.py http://localhost:32825/sse http://localhost:32824/sse")
        print("\nAttempting to connect to default ports (32821-32834)...")

        # Try to connect to default ports (SSE endpoint is at /sse path)
        for port in range(32821, 32822):
            service_urls.append(f"http://localhost:{port}/sse")

    # Create agent instance with multiple services
    print("=" * 70)
    print("🤖 QGIS LLM-powered Agent Demo (HTTP SSE Mode)")
    print("=" * 70)

    agent = QGISAgent(
        service_urls=service_urls,
        model=os.getenv("OPENAI_MODEL", "qwen3-max"),
        max_retries=3,
        verbose=True
    )

    try:
        # Connect to all services
        print("\n📡 Connecting to services...")
        await agent.connect()

        # List connected services
        print("\n" + "=" * 70)
        print("📦 Connected Services:")
        print("=" * 70)
        services_tools = agent.list_tools_by_service()
        for service_name, tools in services_tools.items():
            print(f"\n{service_name}:")
            print(f"  {len(tools)} tools available")

        # List available tools
        print("\n" + "=" * 70)
        print("📋 All Available QGIS Tools:")
        print("=" * 70)
        print(f"Total: {len(agent.list_tools())} tools from {len(agent.list_services())} services\n")

        # Show first 10 tools as sample
        for i, tool_name in enumerate(agent.list_tools()[:10], 1):
            tool_info = agent.get_tool_info(tool_name)
            service_name = tool_info.get('service_name', 'unknown')
            print(f"{i:2d}. {tool_name} [{service_name}]")
            print(f"    {tool_info.get('description', 'No description')[:70]}...")

        if len(agent.list_tools()) > 10:
            print(f"\n... and {len(agent.list_tools()) - 10} more tools")

        # Example 1: Simple task with natural language
        print("\n" + "=" * 70)
        print("🎯 Example 1: Natural Language Task")
        print("=" * 70)

        task1 = "List all the tools you have available for working with vector layers"

        async for update in agent.process_task(task1):
            print(update, end='', flush=True)

        # Interactive mode
        print("\n" + "=" * 70)
        print("💬 Interactive Mode (type 'quit' to exit)")
        print("=" * 70)

        while True:
            try:
                task = input("\n📝 Enter your task: ").strip()
                if task.lower() in ['quit', 'exit', 'q']:
                    break

                if not task:
                    continue

                print()  # Add newline before streaming
                async for update in agent.process_task(task):
                    print(update, end='', flush=True)

            except KeyboardInterrupt:
                print("\n\n👋 Interrupted by user")
                break
            except EOFError:
                break

    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        # Disconnect
        print("\n" + "=" * 70)
        print("🔌 Disconnecting from services...")
        await agent.disconnect()
        print("✓ Disconnected successfully")
        print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
