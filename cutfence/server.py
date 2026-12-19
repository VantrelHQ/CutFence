"""Stdio MCP server for trusted local media under one selected directory."""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def inside(root, name):
    if not name or Path(name).anchor or ".." in Path(name).parts or ":" in name:
        raise ValueError("Expected project-relative file")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError("Missing or out-of-scope input")
    return path


def main():
    from mcp.server.mcpserver import MCPServer

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    root = parser.parse_args().root.resolve(strict=True)
    if not root.is_dir():
        parser.error("Select a directory")
    app = MCPServer("CutFence")

    def run(*args):
        p = subprocess.run(
            [sys.executable, "-I", "-m", "cutfence", *args],
            cwd=root,
            check=False,
            capture_output=True,
            timeout=240,
            stdin=subprocess.DEVNULL,
        )
        if p.returncode not in (0, 1) or not p.stdout:
            raise ValueError(
                "Comparison rejected. Check local files, timing, plans and FFmpeg."
            )
        return json.loads(p.stdout)

    def media(name):
        path = inside(root, name)
        if path.suffix.lower() not in {".mp4", ".mkv", ".mov", ".webm", ".avi"}:
            raise ValueError("Unsupported media extension")
        return str(path)

    def sidecar(flag, name):
        if name is None:
            return []
        path = inside(root, name)
        if path.suffix.lower() != ".json":
            raise ValueError("Expected JSON sidecar")
        return [flag, str(path)]

    @app.tool()
    def compare_renders(
        reference: str, candidate: str, plan: str | None = None
    ) -> dict:
        """Compare two project-relative renders with an optional JSON edit plan. No files written."""
        return run(media(reference), media(candidate), *sidecar("--plan", plan))

    @app.tool()
    def scan_render(video: str, captions: str | None = None) -> dict:
        """Check black or repeated frames and optional timed caption boxes."""
        return run("scan", media(video), *sidecar("--captions", captions))

    app.run(transport="stdio")


if __name__ == "__main__":
    main()
