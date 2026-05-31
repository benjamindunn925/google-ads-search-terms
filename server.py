"""
server.py — Entry point for the google-ads-mcp MCP server.

When Claude Code connects to this server (via stdio), it runs this file.
It does three things:
  1. Loads credentials from .env into environment variables
  2. Creates the MCP server instance
  3. Registers the Google Ads tools, then starts listening

Usage (from terminal, inside the venv):
    python server.py
"""
import os
import sys

from dotenv import load_dotenv

# Load .env from the same directory as this file
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

from mcp.server.fastmcp import FastMCP

# Create the MCP server
mcp = FastMCP("google-ads-mcp")

# Register Google Ads tools
try:
    from google_ads import register_tools
    register_tools(mcp)
    print("[google-ads-mcp] Google Ads tools registered successfully.", file=sys.stderr)
except Exception as e:
    print(f"[google-ads-mcp] Failed to register Google Ads tools: {e}", file=sys.stderr)

if __name__ == "__main__":
    mcp.run()
