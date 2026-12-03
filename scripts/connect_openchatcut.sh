#!/usr/bin/env bash
# Write OpenChatCut's MCP token into THIS project's .mcp.json (never user-scope). Run once after the
# first `scripts/openchatcut.sh` start, then restart Claude Code so it picks the server up.
set -e
VEC="$(cd "$(dirname "$0")/.." && pwd)"
TOK=$(ls -t ~/.openchatcut/dev-profiles/*/mcp-token 2>/dev/null | head -1)
[ -n "$TOK" ] || { echo "no token yet: start OpenChatCut first (scripts/openchatcut.sh)"; exit 1; }
python3 - "$VEC/.mcp.json" "$(cat "$TOK")" <<'PY'
import json, sys
p, tok = sys.argv[1], sys.argv[2]
cfg = json.load(open(p))
cfg["mcpServers"]["openchatcut"]["headers"]["Authorization"] = f"Bearer {tok}"
json.dump(cfg, open(p, "w"), indent=2); open(p, "a").write("\n")
print("openchatcut MCP token written to", p, "(project only, gitignored)")
PY
