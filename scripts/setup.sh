#!/usr/bin/env bash
# VEC: turn a fresh clone into a working studio. Everything lands inside this folder (tools/, .secrets/):
# nothing global, no brew, no sudo. Safe to re-run: each step skips what is already there.
#
#   scripts/setup.sh                    core: ffmpeg, Node 24, uv, Python venvs, Remotion, ghost-editor media, keys file
#   scripts/setup.sh --openchatcut      also the optional OpenChatCut timeline editor (large npm install)
#   scripts/setup.sh --no-venvs         skip the Python venvs (they download ~2 GB: torch, whisper, mlx)
#
# Built for macOS on Apple silicon (arm64). Needs: curl, git, unzip, tar (all ship with macOS).
set -euo pipefail
VEC="$(cd "$(dirname "$0")/.." && pwd)"
cd "$VEC"
WITH_OCC=0; WITH_VENVS=1
for a in "$@"; do case "$a" in
  --openchatcut) WITH_OCC=1 ;; --no-venvs) WITH_VENVS=0 ;;
  -h|--help) sed -n '2,10p' "$0"; exit 0 ;; *) echo "unknown option: $a" >&2; exit 2 ;; esac; done

T="$VEC/tools"; DL="$T/cache/downloads"
mkdir -p "$T/bin" "$T/venvs" "$DL" videos .secrets
step() { printf '\n== %s\n' "$1"; }
fetch() { curl -fL --retry 3 --progress-bar "$1" -o "$2"; }
unquarantine() { xattr -dr com.apple.quarantine "$1" 2>/dev/null || true; }
[ "$(uname -s)/$(uname -m)" = "Darwin/arm64" ] || echo "WARNING: built for macOS on Apple silicon; on $(uname -s)/$(uname -m) get ffmpeg/node/uv builds for your system into tools/ by hand."

step "ffmpeg + ffprobe (static arm64 builds from ffmpeg.martin-riedl.de) -> tools/bin"
for b in ffmpeg ffprobe; do
  if [ -x "$T/bin/$b" ]; then echo "  have $b"; continue; fi
  fetch "https://ffmpeg.martin-riedl.de/redirect/latest/macos/arm64/release/$b.zip" "$DL/$b.zip"
  unzip -o -q "$DL/$b.zip" -d "$T/bin"; chmod +x "$T/bin/$b"; unquarantine "$T/bin/$b"
done

step "Node 24 (nodejs.org) -> tools/node"
if [ -x "$T/node/bin/node" ]; then echo "  have node $("$T/node/bin/node" -v)"; else
  NODE_TGZ=$(curl -fsSL https://nodejs.org/dist/latest-v24.x/SHASUMS256.txt | awk '/darwin-arm64\.tar\.gz$/{print $2; exit}')
  [ -n "$NODE_TGZ" ] || { echo "could not find the Node 24 download" >&2; exit 1; }
  fetch "https://nodejs.org/dist/latest-v24.x/$NODE_TGZ" "$DL/$NODE_TGZ"
  rm -rf "$T/node"; mkdir -p "$T/node"; tar -xzf "$DL/$NODE_TGZ" -C "$T/node" --strip-components 1
  unquarantine "$T/node"
fi

step "uv (Python package manager, astral.sh) -> tools/bin"
if [ -x "$T/bin/uv" ]; then echo "  have $("$T/bin/uv" --version)"; else
  fetch https://github.com/astral-sh/uv/releases/latest/download/uv-aarch64-apple-darwin.tar.gz "$DL/uv.tar.gz"
  tar -xzf "$DL/uv.tar.gz" -C "$T/bin" --strip-components 1; unquarantine "$T/bin/uv"
fi

# From here on use the project environment (PATH -> tools/, caches -> tools/cache, uv's Pythons -> tools/python).
# shellcheck source=../env.sh
source "$VEC/env.sh"
UV="$T/bin/uv"

if [ "$WITH_VENVS" = 1 ]; then
  for v in media mlxw; do
    step "Python venv '$v' (Python 3.12, exact versions in scripts/requirements/$v.txt) -> tools/venvs/$v"
    [ -x "$T/venvs/$v/bin/python" ] || "$UV" venv --python 3.12 "$T/venvs/$v"
    "$UV" pip sync --python "$T/venvs/$v/bin/python" "scripts/requirements/$v.txt"
  done
else
  step "Python venvs skipped (--no-venvs)"
fi

step "Remotion (motion graphics engine) -> tools/remotion"
if [ ! -f "$T/remotion/package.json" ]; then mkdir -p "$T/remotion"; cp -R templates/remotion/. "$T/remotion/"; fi
if [ -d "$T/remotion/node_modules" ]; then echo "  have node_modules"; else (cd "$T/remotion" && npm ci --no-audit --no-fund); fi

if [ "$WITH_VENVS" = 1 ]; then
  step "ghost-editor media library (licensed music beds, SFX, emoji; no meme rips)"
  "$MEDIA_PY" "$GHOST_EDITOR/scripts/library_restore.py" --licensed-only || echo "  (some media failed to download; re-run setup later)"
fi

step "API keys file -> .secrets/keys.env"
if [ -f .secrets/keys.env ]; then echo "  have .secrets/keys.env (not touched)"; else
  cp .secrets/keys.env.example .secrets/keys.env; echo "  created: paste your GEMINI_API_KEY into .secrets/keys.env"; fi
chmod 700 .secrets; chmod 600 .secrets/keys.env
[ -e "$GHOST_EDITOR/.env" ] || ln -s ../../../.secrets/keys.env "$GHOST_EDITOR/.env"

step "Claude Code MCP config -> .mcp.json"
[ -f .mcp.json ] && echo "  have .mcp.json" || cp .mcp.json.example .mcp.json

if [ "$WITH_OCC" = 1 ]; then
  step "OpenChatCut (optional timeline editor, AGPL) -> tools/OpenChatCut"
  if [ ! -d "$T/OpenChatCut/.git" ]; then
    git clone https://github.com/0xsline/OpenChatCut.git "$T/OpenChatCut"
    git -C "$T/OpenChatCut" checkout -q f96502a 2>/dev/null || echo "  (pinned commit f96502a not found; using the latest)"
  fi
  if [ ! -f "$T/OpenChatCut/.env.local" ]; then
    sed "s|^AGENT_IMPORT_ROOTS=.*|AGENT_IMPORT_ROOTS=$VEC/videos|" "$T/OpenChatCut/.env.example" > "$T/OpenChatCut/.env.local"
  fi
  (cd "$T/OpenChatCut" && npm install --no-audit --no-fund)
  echo "  start it with scripts/openchatcut.sh, open http://localhost:5199 once, then scripts/connect_openchatcut.sh"
fi

step "Health check"
bash scripts/doctor.sh || true
cat <<EOF

Done. Next:
  1. Paste your GEMINI_API_KEY into .secrets/keys.env (the other keys are optional).
  2. Open this folder in Claude Code and say: "new video: <title>".
Optional extras (ask Claude, it runs ghost-editor's setup_*.sh): person cut-out matte, audio QA, noise removal, film LUTs.
EOF
