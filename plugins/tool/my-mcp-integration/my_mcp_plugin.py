# -*- coding: utf-8 -*-
"""My MCP Integration Plugin Entry Point.

Demonstrates custom MCP server integration patterns:
  1. Register a custom LLM provider (provider pattern for MCP-like services)
  2. Register a startup hook for programmatic MCP configuration
  3. Register a tool that wraps external API communication
"""

import importlib.util
import logging
import os

from qwenpaw.plugins.api import PluginApi

logger = logging.getLogger(__name__)

_PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_tool_module():
    """Load my_mcp_tools.py from this plugin's directory via importlib."""
    tool_path = os.path.join(_PLUGIN_DIR, "my_mcp_tools.py")
    spec = importlib.util.spec_from_file_location(
        "my_mcp_tools",
        tool_path,
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MyMcpIntegrationPlugin:
    """My MCP Integration Plugin.

    Demonstrates three MCP integration approaches:
      - register_provider: Register a custom LLM provider
      - register_startup_hook: Configure MCP at application startup
      - register_tool: Expose MCP-like tools to agents
    """

    def register(self, api: PluginApi):
        """Register MCP integration components.

        Args:
            api: PluginApi instance.
        """
        tool = _load_tool_module()

        # --- Approach 1: Register custom LLM provider ---
        # This demonstrates how to register a provider that complies
        # with the OpenAI-compatible API interface (common for MCP
        # servers that expose LLM capabilities).
        try:
            api.register_provider(
                provider_id="my-custom-provider",
                provider_class=tool.MyCustomProvider,
                label="My Custom MCP Provider",
                base_url="http://localhost:8080/v1",
                description="Custom LLM provider registered via MCP integration plugin",
            )
            logger.info(
                "My MCP Integration: registered custom provider 'my-custom-provider'"
            )
        except Exception as exc:
            logger.warning(
                "My MCP Integration: could not register custom provider (%s)", exc
            )

        # --- Approach 2: Register startup hook for MCP configuration ---
        # Startup hooks run when the application starts and can be used
        # to programmatically register MCP drivers, set up connections,
        # or validate MCP server availability.
        api.register_startup_hook(
            hook_name="my-mcp-integration-startup",
            callback=tool.mcp_startup_config,
            priority=50,
        )
        logger.info(
            "My MCP Integration: registered startup hook 'my-mcp-integration-startup'"
        )

        # --- Approach 3: Register tool for external API communication ---
        # Register a tool that wraps MCP-like external service calls.
        # Tools are the most common way for agents to interact with
        # external services (MCP tools, REST APIs, etc.).
        api.register_tool(
            tool_name="fetch_external_data",
            tool_func=tool.fetch_external_data,
            description=(
                "Fetch data from an external API endpoint and return the "
                "response. Supports GET and POST requests with optional "
                "headers and JSON body."
            ),
            icon="🌐",
        )
        logger.info(
            "My MCP Integration: registered tool 'fetch_external_data'"
        )

        logger.info("My MCP Integration plugin registered successfully")


# Export plugin instance
plugin = MyMcpIntegrationPlugin()
