# -*- coding: utf-8 -*-
"""MCP integration tool implementations and provider classes.

Provides:
  - MyCustomProvider: Example custom LLM provider class for
    MCP-like service integration.
  - mcp_startup_config: Startup hook for programmatic MCP setup.
  - fetch_external_data: Tool for communicating with external APIs.
"""

import json
import logging
import os
from typing import Any, Dict, Optional

import httpx
from agentscope.message import TextBlock
from agentscope.message import ToolResultState
from agentscope.tool import ToolChunk

from qwenpaw.plugins import get_tool_config

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Custom Provider class
# ---------------------------------------------------------------------------


class MyCustomProvider:
    """Example custom LLM provider class.

    In a real integration, this class would implement the OpenAI-compatible
    chat completion interface, connecting to a local or remote LLM service.

    This is a skeleton showing the expected interface pattern for a provider
    registered via api.register_provider().
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the custom provider.

        Args:
            config: Provider configuration dictionary with keys like
                    api_key, base_url, model, etc.
        """
        self.config = config or {}
        self.base_url = self.config.get("base_url", "http://localhost:8080/v1")
        self.api_key = self.config.get("api_key", "")
        self.model = self.config.get("model", "default")

    def chat_completions(self, messages: list, **kwargs) -> Any:
        """OpenAI-compatible chat completions endpoint.

        Args:
            messages: List of message dicts.
            **kwargs: Additional parameters (temperature, max_tokens, etc.).

        Returns:
            Chat completion response.

        Raises:
            NotImplementedError: This is a skeleton implementation.
        """
        raise NotImplementedError(
            "MyCustomProvider.chat_completions is a skeleton. "
            "Implement with actual LLM API calls for your use case."
        )


# ---------------------------------------------------------------------------
# Startup hook
# ---------------------------------------------------------------------------


def mcp_startup_config() -> None:
    """Startup hook for MCP configuration.

    This hook runs when the application starts and can be used to:
      - Validate MCP server availability
      - Register MCP drivers programmatically
      - Set up connections to external MCP services
      - Initialize shared resources

    In a full integration, this would interact with DriverManager to
    configure MCP server connections. The DriverManager is available
    through the application's dependency injection container.
    """
    logger.info("My MCP Integration: running startup configuration")

    # Example: Validate that a local MCP server is reachable
    mcp_server_url = os.environ.get("MY_MCP_SERVER_URL")
    if mcp_server_url:
        logger.info(
            "My MCP Integration: configured MCP server URL — %s",
            mcp_server_url,
        )
    else:
        logger.info(
            "My MCP Integration: no MCP server URL set. "
            "Set MY_MCP_SERVER_URL environment variable to connect."
        )

    # Example: Log available MCP-related environment variables
    mcp_vars = {k: v for k, v in os.environ.items() if k.startswith("MCP_")}
    if mcp_vars:
        logger.info(
            "My MCP Integration: found %d MCP-related env vars", len(mcp_vars)
        )
        for key in mcp_vars:
            # Mask values for security
            value = mcp_vars[key]
            masked = value[:4] + "****" if len(value) > 4 else "****"
            logger.debug("  %s = %s", key, masked)

    logger.info("My MCP Integration: startup configuration complete")


# ---------------------------------------------------------------------------
# Tool: fetch_external_data
# ---------------------------------------------------------------------------


async def fetch_external_data(
    endpoint: str,
    method: str = "GET",
    body: Optional[str] = None,
    headers_json: Optional[str] = None,
) -> ToolChunk:
    """Fetch data from an external API endpoint.

    This tool demonstrates MCP-like external service integration.
    Agents can use it to call external APIs, which is a common
    MCP use case.

    Args:
        endpoint: API endpoint path (e.g., "/api/v1/data").
        method: HTTP method ("GET" or "POST").
        body: Optional JSON body string for POST requests.
        headers_json: Optional JSON string of additional headers.

    Returns:
        ToolChunk with the API response or error information.
    """
    tool_config = get_tool_config("fetch_external_data")
    if not tool_config:
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text="Error: fetch_external_data tool is not configured. "
                    "Please set api_base_url in plugin settings.",
                ),
            ],
        )

    api_base_url = tool_config.get("api_base_url", "").rstrip("/")
    api_key = tool_config.get("api_key", "")

    if not api_base_url:
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text="Error: api_base_url must be configured.",
                ),
            ],
        )

    method = method.upper().strip()
    if method not in ("GET", "POST"):
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text=f"Error: Unsupported HTTP method '{method}'. "
                    "Use GET or POST.",
                ),
            ],
        )

    try:
        url = f"{api_base_url}/{endpoint.lstrip('/')}"
        headers: Dict[str, str] = {}

        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        if headers_json:
            try:
                extra_headers = json.loads(headers_json)
                if isinstance(extra_headers, dict):
                    headers.update(extra_headers)
            except json.JSONDecodeError:
                return ToolChunk(
                    state=ToolResultState.ERROR,
                    content=[
                        TextBlock(
                            type="text",
                            text="Error: headers_json is not valid JSON.",
                        ),
                    ],
                )

        parsed_body: Optional[Dict[str, Any]] = None
        if body and method == "POST":
            try:
                parsed_body = json.loads(body)
            except json.JSONDecodeError:
                return ToolChunk(
                    state=ToolResultState.ERROR,
                    content=[
                        TextBlock(
                            type="text",
                            text="Error: body is not valid JSON.",
                        ),
                    ],
                )

        async with httpx.AsyncClient(timeout=30.0) as client:
            if method == "GET":
                response = await client.get(url, headers=headers)
            else:
                response = await client.post(
                    url,
                    headers={**headers, "Content-Type": "application/json"},
                    json=parsed_body,
                )

        # Format response for the agent
        result_parts = [
            f"HTTP {response.status_code}",
            f"URL: {url}",
            f"Method: {method}",
        ]

        try:
            response_json = response.json()
            result_parts.append(
                f"Body:\n{json.dumps(response_json, indent=2, ensure_ascii=False)}"
            )
        except Exception:
            result_text = response.text[:2000]
            result_parts.append(f"Body (text):\n{result_text}")

        return ToolChunk(
            state=ToolResultState.SUCCESS,
            content=[TextBlock(type="text", text="\n".join(result_parts))],
        )

    except httpx.ConnectError:
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text=f"Error: Could not connect to {api_base_url}. "
                    "Check that the API server is running.",
                ),
            ],
        )
    except httpx.TimeoutException:
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text=f"Error: Request to {api_base_url} timed out after 30 seconds.",
                ),
            ],
        )
    except Exception as e:
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text=f"Error fetching data: {str(e)}",
                ),
            ],
        )
