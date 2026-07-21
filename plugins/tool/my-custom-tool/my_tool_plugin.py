# -*- coding: utf-8 -*-
"""My Custom Tool Plugin Entry Point.

Registers count_words and get_file_info tools into the agent's toolkit.
"""

import importlib.util
import logging
import os

from qwenpaw.plugins.api import PluginApi

logger = logging.getLogger(__name__)

_PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_tool_module():
    """Load my_tools.py from this plugin's directory via importlib."""
    tool_path = os.path.join(_PLUGIN_DIR, "my_tools.py")
    spec = importlib.util.spec_from_file_location(
        "my_tools",
        tool_path,
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MyCustomToolPlugin:
    """My Custom Tool Plugin.

    Registers count_words and get_file_info tools.
    """

    def register(self, api: PluginApi):
        """Register custom tools.

        Args:
            api: PluginApi instance.
        """
        tool = _load_tool_module()

        api.register_tool(
            tool_name="count_words",
            tool_func=tool.count_words,
            description=(
                "Count the number of words, characters, and lines "
                "in a text string"
            ),
            icon="📊",
        )

        api.register_tool(
            tool_name="get_file_info",
            tool_func=tool.get_file_info,
            description=(
                "Get detailed information about a local file "
                "(size, line count, modification time)"
            ),
            icon="📄",
        )

        # Register the bundled skill provider
        skills_dir = os.path.join(_PLUGIN_DIR, "skills")
        if os.path.isdir(skills_dir):
            api.register_skill_provider(
                skills_dir=skills_dir,
                enabled_by_default=True,
            )
            logger.info("My Custom Tool: registered skill provider from %s", skills_dir)

        logger.info("My Custom Tool plugin registered")


# Export plugin instance
plugin = MyCustomToolPlugin()
