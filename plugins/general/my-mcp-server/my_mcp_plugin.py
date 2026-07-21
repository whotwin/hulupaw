# -*- coding: utf-8 -*-
"""My MCP Server Plugin.

Demonstrates how to programmatically register an MCP driver via a
startup hook. This pattern is useful when you want to bundle an MCP
server configuration within a plugin instead of configuring it
manually through the Console UI.

The startup hook:
  1. Builds a DriverCard using build_mcp_driver_card()
  2. Registers it with DriverManager.register_driver()
  3. The driver will then be available as an agent tool source
"""

import logging
import os
from typing import Any

from qwenpaw.plugins.api import PluginApi

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuration for the MCP server this plugin registers.
# Adjust these values to point at your actual MCP server.
# ---------------------------------------------------------------------------
_MCP_SERVER_CONFIG = {
    "client_key": "my-custom-mcp-server",
    "display_name": "My Custom MCP Server",
    "description": "Custom MCP server registered by my-mcp-server plugin",
    # --- stdio transport example ---
    "transport": "stdio",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
    "env": {},
    # --- HTTP/SSE transport example (comment out stdio above to use) ---
    # "transport": "sse",
    # "url": "http://localhost:8080/sse",
    # "headers": {},
    "cwd": "",
    "enabled": True,
}


# ---------------------------------------------------------------------------
# Startup hook: registers the MCP driver when the application starts.
# ---------------------------------------------------------------------------

async def _register_mcp_server(app: Any) -> None:
    """Register the custom MCP server as a Driver on app startup.

    This function is called as a startup hook.  It builds a DriverCard
    from the configuration above and registers it with the DriverManager.

    Args:
        app: The FastAPI / Starlette application instance.  The
            DriverManager is typically available as an attribute on the
            app state.
    """
    try:
        # Locate the DriverManager from app state.
        # The exact attribute name depends on the QwenPaw version;
        # common names: app.state.driver_manager, app.driver_manager
        driver_manager = _find_driver_manager(app)
        if driver_manager is None:
            logger.warning(
                "my-mcp-server: Could not locate DriverManager on app; "
                "skipping MCP driver registration. "
                "Please add the MCP server manually via Console UI.",
            )
            return

        # Build the DriverCard using the MCP card builder.
        from qwenpaw.drivers.adapters.mcp_card_builder import (
            build_mcp_driver_card,
            mcp_credential_ref,
        )

        client_key = _MCP_SERVER_CONFIG["client_key"]

        # Check if a driver with this key already exists (idempotent).
        existing_runtime = await driver_manager.list_drivers(protocol="mcp")
        existing_names = {r.name for r in existing_runtime}
        if client_key in existing_names:
            logger.info(
                "my-mcp-server: MCP driver '%s' already registered; "
                "skipping duplicate registration.",
                client_key,
            )
            return

        credential_ref = mcp_credential_ref(client_key)
        card = build_mcp_driver_card(
            client_key=client_key,
            client=_MCP_SERVER_CONFIG,
            credential_ref=credential_ref,
        )

        logger.info(
            "my-mcp-server: Registering MCP driver '%s' "
            "(transport=%s, command=%s)",
            client_key,
            _MCP_SERVER_CONFIG.get("transport", "stdio"),
            _MCP_SERVER_CONFIG.get("command", ""),
        )

        await driver_manager.register_driver(card)

        logger.info(
            "my-mcp-server: MCP driver '%s' registered successfully.",
            client_key,
        )

    except Exception as exc:
        logger.error(
            "my-mcp-server: Failed to register MCP driver: %s",
            exc,
            exc_info=True,
        )


def _find_driver_manager(app: Any) -> Any:
    """Best-effort lookup of the DriverManager instance from the app.

    Args:
        app: The application instance.

    Returns:
        DriverManager or None if not found.
    """
    # Try common locations for the DriverManager
    for attr in (
        "driver_manager",
        "state.driver_manager",
    ):
        parts = attr.split(".")
        obj = app
        try:
            for part in parts:
                obj = getattr(obj, part, None)
                if obj is None:
                    break
            if obj is not None:
                return obj
        except Exception:
            continue
    return None


# ---------------------------------------------------------------------------
# Plugin entry point
# ---------------------------------------------------------------------------

class MyMcpPlugin:
    """My MCP Server Plugin.

    Registers a startup hook that creates an MCP driver configuration.
    """

    def register(self, api: PluginApi) -> None:
        """Register startup hook for MCP server.

        Args:
            api: PluginApi instance.
        """
        api.register_startup_hook(
            name="my-mcp-server-registration",
            callback=_register_mcp_server,
        )

        logger.info("My MCP Server plugin registered")


plugin = MyMcpPlugin()
