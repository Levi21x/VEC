#!/usr/bin/env bash
# Start the OpenChatCut editor for this project: http://localhost:5199
# Data (projects, media, settings) -> tools/openchatcut-data. MCP token (Settings -> MCP) -> tools/OpenChatCut/.mcp-token
set -e
VEC="$(cd "$(dirname "$0")/.." && pwd)"
source "$VEC/env.sh"
[ -f "$VEC/tools/OpenChatCut/.mcp-token" ] && export OPENCHATCUT_MCP_TOKEN="$(cat "$VEC/tools/OpenChatCut/.mcp-token")"
cd "$VEC/tools/OpenChatCut"
exec npm run dev   # isolated profile; OPENCHATCUT_DATA_DIR pins it to tools/openchatcut-data
