# -*- coding: utf-8 -*-
"""Custom tool implementations for My Custom Tool plugin.

Provides:
  - count_words: Word/character counting for text strings.
  - get_file_info: File metadata (size, lines, mtime) for local files.
"""

import os
import time
from datetime import datetime, timezone
from pathlib import Path

from agentscope.message import TextBlock
from agentscope.message import ToolResultState
from agentscope.tool import ToolChunk


def count_words(text: str) -> ToolChunk:
    """Count the number of words and characters in a text string.

    Args:
        text: The input text string to analyze.

    Returns:
        ToolChunk containing word count, character count (with and
        without spaces), and line count.
    """
    if not text:
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text="Error: No text provided for analysis.",
                ),
            ],
        )

    try:
        lines = text.splitlines()
        words = text.split()
        char_count_total = len(text)
        char_count_no_spaces = len(text.replace(" ", "").replace("\n", "").replace("\t", ""))

        summary = (
            f"Text Analysis Results:\n"
            f"  - Lines: {len(lines)}\n"
            f"  - Words: {len(words)}\n"
            f"  - Characters (total): {char_count_total}\n"
            f"  - Characters (no spaces): {char_count_no_spaces}"
        )

        return ToolChunk(
            state=ToolResultState.SUCCESS,
            content=[TextBlock(type="text", text=summary)],
        )
    except Exception as e:
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text=f"Error analyzing text: {str(e)}",
                ),
            ],
        )


def get_file_info(file_path: str) -> ToolChunk:
    """Get detailed information about a local file.

    Args:
        file_path: Path to the file to inspect (absolute or relative).

    Returns:
        ToolChunk containing file size, line count, modification time,
        and other metadata.
    """
    if not file_path:
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text="Error: No file path provided.",
                ),
            ],
        )

    try:
        path = Path(file_path).resolve()

        if not path.exists():
            return ToolChunk(
                state=ToolResultState.ERROR,
                content=[
                    TextBlock(
                        type="text",
                        text=f"Error: File not found: {path}",
                    ),
                ],
            )

        if not path.is_file():
            return ToolChunk(
                state=ToolResultState.ERROR,
                content=[
                    TextBlock(
                        type="text",
                        text=f"Error: Not a regular file: {path}",
                    ),
                ],
            )

        stat = path.stat()
        size_bytes = stat.st_size
        mtime = datetime.fromtimestamp(
            stat.st_mtime, tz=timezone.utc
        ).strftime("%Y-%m-%d %H:%M:%S UTC")

        # Human-readable size
        if size_bytes < 1024:
            size_str = f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            size_str = f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            size_str = f"{size_bytes / (1024 * 1024):.2f} MB"
        else:
            size_str = f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

        # Count lines (safe for text files)
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                line_count = sum(1 for _ in f)
        except Exception:
            line_count = "N/A (binary file)"

        # File extension
        ext = path.suffix or "(none)"

        summary = (
            f"File Info: {path.name}\n"
            f"  - Path: {path}\n"
            f"  - Size: {size_str} ({size_bytes:,} bytes)\n"
            f"  - Lines: {line_count}\n"
            f"  - Extension: {ext}\n"
            f"  - Modified: {mtime}\n"
            f"  - Readable: {'Yes' if os.access(path, os.R_OK) else 'No'}\n"
            f"  - Writable: {'Yes' if os.access(path, os.W_OK) else 'No'}"
        )

        return ToolChunk(
            state=ToolResultState.SUCCESS,
            content=[TextBlock(type="text", text=summary)],
        )
    except Exception as e:
        return ToolChunk(
            state=ToolResultState.ERROR,
            content=[
                TextBlock(
                    type="text",
                    text=f"Error getting file info: {str(e)}",
                ),
            ],
        )
